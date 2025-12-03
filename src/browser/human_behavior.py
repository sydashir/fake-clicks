"""Human-like behavior simulation for browser interactions"""
import random
import asyncio
import math
from typing import List, Tuple
from playwright.async_api import Page
from loguru import logger


class HumanBehavior:
    """Simulate realistic human interactions with web pages"""
    
    def __init__(self, config):
        """
        Initialize human behavior simulator
        
        Args:
            config: Settings object with behavior configuration
        """
        self.config = config
    
    async def random_scroll(self, page: Page):
        """
        Scroll page with human-like patterns
        
        Args:
            page: Playwright Page instance
        """
        scroll_count = random.randint(*self.config.scroll_range)
        
        logger.debug(f"Scrolling {scroll_count} times")
        
        for i in range(scroll_count):
            # Random scroll distance
            scroll_y = random.randint(*self.config.scroll_distance_range)
            
            # Add some randomness to scroll direction (occasionally scroll up)
            if random.random() < 0.1 and i > 0:  # 10% chance to scroll up
                scroll_y = -abs(scroll_y) // 2
            
            # Smooth scroll with JavaScript
            await page.evaluate(f"""
                window.scrollBy({{
                    top: {scroll_y},
                    behavior: 'smooth'
                }});
            """)
            
            # Random pause between scrolls (1.5-4 seconds)
            pause = random.uniform(1.5, 4.0)
            await asyncio.sleep(pause)
        
        logger.debug("Scrolling completed")
    
    async def random_mouse_movement(self, page: Page, target_x: int = None, target_y: int = None):
        """
        Move mouse in human-like path using Bezier curves
        
        Args:
            page: Playwright Page instance
            target_x: Target X coordinate (random if None)
            target_y: Target Y coordinate (random if None)
        """
        # Get viewport size
        viewport = page.viewport_size
        
        # Random target if not specified
        if target_x is None:
            target_x = random.randint(100, viewport['width'] - 100)
        if target_y is None:
            target_y = random.randint(100, viewport['height'] - 100)
        
        # Get current mouse position (start from random position)
        start_x = random.randint(0, viewport['width'])
        start_y = random.randint(0, viewport['height'])
        
        # Generate bezier curve path
        path = self._generate_bezier_path(
            start_x, start_y,
            target_x, target_y,
            steps=random.randint(15, 30)
        )
        
        # Move mouse along path
        for x, y in path:
            await page.mouse.move(x, y)
            await asyncio.sleep(random.uniform(0.001, 0.005))
        
        logger.debug(f"Mouse moved to ({target_x}, {target_y})")
    
    def _generate_bezier_path(self, x0: int, y0: int, x3: int, y3: int, steps: int = 20) -> List[Tuple[int, int]]:
        """
        Generate cubic Bezier curve path for natural mouse movement
        
        Args:
            x0, y0: Start coordinates
            x3, y3: End coordinates
            steps: Number of points in path
            
        Returns:
            List of (x, y) tuples
        """
        # Control points for cubic Bezier curve
        x1 = x0 + random.randint(-100, 100)
        y1 = y0 + random.randint(-100, 100)
        x2 = x3 + random.randint(-100, 100)
        y2 = y3 + random.randint(-100, 100)
        
        path = []
        for i in range(steps + 1):
            t = i / steps
            
            # Cubic Bezier formula
            x = (1-t)**3 * x0 + 3*(1-t)**2*t * x1 + 3*(1-t)*t**2 * x2 + t**3 * x3
            y = (1-t)**3 * y0 + 3*(1-t)**2*t * y1 + 3*(1-t)*t**2 * y2 + t**3 * y3
            
            path.append((int(x), int(y)))
        
        return path
    
    async def random_click(self, page: Page, selector: str = None):
        """
        Perform human-like click on element
        
        Args:
            page: Playwright Page instance
            selector: CSS selector of element to click (random if None)
        """
        if selector:
            # Wait for element and get its position
            try:
                element = await page.wait_for_selector(selector, timeout=5000, state='visible')
                
                if element:
                    # Get bounding box
                    box = await element.bounding_box()
                    
                    if box:
                        # Click at random position within element
                        click_x = box['x'] + random.uniform(5, box['width'] - 5)
                        click_y = box['y'] + random.uniform(5, box['height'] - 5)
                        
                        # Move mouse to element first
                        await self.random_mouse_movement(page, int(click_x), int(click_y))
                        
                        # Small delay before click
                        await asyncio.sleep(random.uniform(0.1, 0.3))
                        
                        # Click
                        await page.mouse.click(click_x, click_y)
                        
                        logger.info(f"Clicked element: {selector}")
                        return True
            
            except Exception as e:
                logger.warning(f"Could not click {selector}: {e}")
                return False
        
        return False
    
    async def random_typing(self, page: Page, text: str, selector: str = None):
        """
        Type text with human-like delays
        
        Args:
            page: Playwright Page instance
            text: Text to type
            selector: Input selector (if None, types at current focus)
        """
        if selector:
            await page.click(selector)
            await asyncio.sleep(random.uniform(0.2, 0.5))
        
        # Type each character with random delays
        for char in text:
            await page.keyboard.type(char)
            
            # Random typing speed
            delay = random.uniform(*self.config.typing_speed_range)
            await asyncio.sleep(delay)
        
        logger.debug(f"Typed text: {text[:20]}...")
    
    async def random_dwell_time(self):
        """Wait on page for random human-like duration"""
        dwell = random.uniform(*self.config.dwell_time_range)
        logger.debug(f"Dwelling for {dwell:.1f} seconds")
        await asyncio.sleep(dwell)
    
    async def interact_with_page(self, page: Page, click_targets: List[str] = None):
        """
        Perform complete human-like interaction sequence
        
        Args:
            page: Playwright Page instance
            click_targets: List of CSS selectors or text to look for and click
        """
        logger.info("Starting page interaction sequence")
        
        # Initial delay
        await asyncio.sleep(random.uniform(1, 3))
        
        # Scroll the page
        await self.random_scroll(page)
        
        # Try to click target elements
        if click_targets:
            clicked = False
            
            for target in click_targets:
                # Try exact match first
                selectors_to_try = [
                    f"a:has-text('{target}')",
                    f"button:has-text('{target}')",
                    f"[aria-label*='{target}' i]",
                    f"a:text-matches('{target}', 'i')",
                ]
                
                for selector in selectors_to_try:
                    try:
                        elements = await page.query_selector_all(selector)
                        if elements:
                            # Click first matching element
                            element = elements[0]
                            
                            box = await element.bounding_box()
                            if box:
                                click_x = box['x'] + box['width'] / 2
                                click_y = box['y'] + box['height'] / 2
                                
                                await self.random_mouse_movement(page, int(click_x), int(click_y))
                                await asyncio.sleep(random.uniform(0.3, 0.8))
                                await element.click()
                                
                                logger.info(f"Clicked target: {target}")
                                clicked = True
                                
                                # Wait after click
                                await asyncio.sleep(random.uniform(2, 5))
                                break
                    
                    except Exception as e:
                        logger.debug(f"Could not find/click {target}: {e}")
                        continue
                
                if clicked:
                    break
        
        # Additional mouse movements
        for _ in range(random.randint(1, 3)):
            await self.random_mouse_movement(page)
            await asyncio.sleep(random.uniform(0.5, 1.5))
        
        # Final dwell time
        await self.random_dwell_time()
        
        logger.info("Page interaction completed")
