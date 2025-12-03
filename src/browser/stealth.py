"""Playwright browser with stealth configurations"""
import random
from typing import Dict, Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from loguru import logger


class StealthBrowser:
    """Browser automation with stealth and anti-detection features"""
    
    def __init__(self, config, proxy: Optional[Dict] = None):
        """
        Initialize stealth browser
        
        Args:
            config: Settings object
            proxy: Optional proxy configuration dict
        """
        self.config = config
        self.proxy = proxy
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
    
    async def start(self):
        """Start browser with stealth configurations"""
        self.playwright = await async_playwright().start()
        
        # Randomize viewport
        viewport = random.choice(self.config.viewport_sizes)
        
        # Randomize user agent
        user_agent = random.choice(self.config.user_agents) if self.config.user_agents else None
        
        # Browser launch args for stealth
        launch_args = [
            '--disable-blink-features=AutomationControlled',
            '--disable-dev-shm-usage',
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-web-security',
            '--disable-features=IsolateOrigins,site-per-process',
        ]
        
        # Launch browser
        self.browser = await self.playwright.chromium.launch(
            headless=self.config.browser_headless,
            args=launch_args
        )
        
        # Prepare context options
        context_options = {
            'viewport': {'width': viewport[0], 'height': viewport[1]},
            'user_agent': user_agent,
            'locale': 'en-US',
            'timezone_id': 'America/Los_Angeles',  # Could randomize based on proxy location
            'permissions': [],
            'ignore_https_errors': True,
        }
        
        # Add proxy if provided
        if self.proxy:
            proxy_url = self._format_proxy()
            if proxy_url:
                context_options['proxy'] = {
                    'server': f"{self.proxy['protocol']}://{self.proxy['ip']}:{self.proxy['port']}",
                }
                
                # Add authentication if needed
                if self.proxy.get('username') and self.proxy.get('password'):
                    context_options['proxy']['username'] = self.proxy['username']
                    context_options['proxy']['password'] = self.proxy['password']
                
                logger.info(f"Using proxy: {self.proxy['ip']}:{self.proxy['port']}")
        
        # Create context
        self.context = await self.browser.new_context(**context_options)
        
        # Apply stealth scripts
        await self._apply_stealth_scripts(self.context)
        
        # Create page
        self.page = await self.context.new_page()
        
        # Set timeouts
        self.page.set_default_timeout(self.config.browser_timeout)
        
        logger.info(f"Browser started: {viewport[0]}x{viewport[1]}, Headless: {self.config.browser_headless}")
        
        return self.page
    
    async def _apply_stealth_scripts(self, context: BrowserContext):
        """Apply JavaScript to hide automation indicators"""
        await context.add_init_script("""
            // Overwrite the `plugins` property to use a custom getter.
            Object.defineProperty(navigator, 'webdriver', {
                get: () => false,
            });
            
            // Overwrite the `plugins` property to use a custom getter.
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
            
            // Overwrite the `languages` property to use a custom getter.
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en'],
            });
            
            // Pass the Chrome Test.
            window.chrome = {
                runtime: {},
            };
            
            // Pass the Permissions Test.
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );
        """)
    
    def _format_proxy(self) -> Optional[str]:
        """Format proxy for Playwright"""
        if not self.proxy:
            return None
        
        protocol = self.proxy.get('protocol', 'http')
        return f"{protocol}://{self.proxy['ip']}:{self.proxy['port']}"
    
    async def close(self):
        """Close browser and cleanup"""
        if self.page:
            await self.page.close()
        
        if self.context:
            await self.context.close()
        
        if self.browser:
            await self.browser.close()
        
        if self.playwright:
            await self.playwright.stop()
        
        logger.info("Browser closed")
    
    async def check_captcha(self) -> bool:
        """Check if CAPTCHA is present on the page"""
        if not self.page:
            return False
        
        # Common CAPTCHA indicators
        captcha_selectors = [
            '#recaptcha',
            '.g-recaptcha',
            'iframe[src*="recaptcha"]',
            'iframe[src*="captcha"]',
            '[class*="captcha"]',
            '[id*="captcha"]',
        ]
        
        for selector in captcha_selectors:
            try:
                element = await self.page.query_selector(selector)
                if element:
                    logger.warning("CAPTCHA detected on page")
                    return True
            except:
                pass
        
        # Check for text indicators
        content = await self.page.content()
        captcha_keywords = ['captcha', 'unusual traffic', 'verify you are human']
        
        content_lower = content.lower()
        for keyword in captcha_keywords:
            if keyword in content_lower:
                logger.warning(f"CAPTCHA keyword detected: {keyword}")
                return True
        
        return False
    
    async def get_page(self) -> Page:
        """Get current page instance"""
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        return self.page
