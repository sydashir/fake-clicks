"""Proxy manager for handling residential proxy rotation"""
import random
import requests
from typing import Dict, Optional, List
from loguru import logger

from .tracker import IPTracker


class ProxyManager:
    """Manage residential proxy rotation with usage tracking"""
    
    def __init__(self, config):
        """
        Initialize proxy manager
        
        Args:
            config: Settings object with proxy configuration
        """
        self.config = config
        self.tracker = IPTracker(config.database_path)
        self.proxy_pool: List[Dict] = []
        self.current_index = 0
        
        logger.info(f"Initialized ProxyManager with provider: {config.proxy_provider}")
    
    def get_next_proxy(self) -> Optional[Dict]:
        """
        Get next available proxy that hasn't exceeded usage limits
        
        Returns:
            Dict with proxy information or None if no proxies available
        """
        # Refresh proxy pool if empty
        if not self.proxy_pool:
            self._fetch_proxy_pool()
        
        # Try to find available proxy
        attempts = 0
        max_attempts = len(self.proxy_pool) * 2
        
        while attempts < max_attempts:
            proxy = self._get_next_from_pool()
            
            if proxy and self.tracker.can_use_ip(
                proxy['ip'], 
                self.config.proxy_monthly_limit
            ):
                # Record usage
                self.tracker.record_usage(proxy['ip'])
                logger.info(f"Selected proxy: {proxy['ip']}:{proxy['port']}")
                return proxy
            
            attempts += 1
        
        # All proxies exhausted, fetch new pool
        logger.warning("All proxies in pool exhausted, fetching new proxies")
        self.proxy_pool = []
        self._fetch_proxy_pool()
        
        if self.proxy_pool:
            proxy = self.proxy_pool[0]
            self.tracker.record_usage(proxy['ip'])
            return proxy
        
        logger.error("No proxies available!")
        return None
    
    def _get_next_from_pool(self) -> Optional[Dict]:
        """Get next proxy from pool using rotation strategy"""
        if not self.proxy_pool:
            return None
        
        strategy = self.config.proxy_rotation_strategy
        
        if strategy == "round_robin":
            proxy = self.proxy_pool[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.proxy_pool)
            return proxy
        
        elif strategy == "random":
            return random.choice(self.proxy_pool)
        
        else:
            # Default to round robin
            proxy = self.proxy_pool[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.proxy_pool)
            return proxy
    
    def _fetch_proxy_pool(self):
        """Fetch proxy pool from provider API"""
        provider = self.config.proxy_provider.lower()
        
        if provider == "ipburger":
            self._fetch_ipburger_proxies()
        elif provider == "brightdata":
            self._fetch_brightdata_proxies()
        elif provider == "smartproxy":
            self._fetch_smartproxy_proxies()
        elif provider == "manual":
            self._load_manual_proxies()
        else:
            logger.error(f"Unknown proxy provider: {provider}")
            raise ValueError(f"Unsupported proxy provider: {provider}")
    
    def _fetch_ipburger_proxies(self):
        """Fetch proxies from IPBurger API"""
        try:
            # IPBurger API endpoint (adjust based on actual API)
            api_url = self.config.proxy_api_url
            headers = {
                "Authorization": f"Bearer {self.config.proxy_api_key}"
            }
            
            # Note: This is a placeholder - adjust based on actual IPBurger API
            # For now, we'll use a simpler approach with proxy list endpoint
            response = requests.get(api_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Parse proxy data (format depends on API response)
                # Example format: [{"ip": "1.2.3.4", "port": 8080, "username": "user", "password": "pass"}]
                self.proxy_pool = data.get("proxies", [])
                
                logger.info(f"Fetched {len(self.proxy_pool)} proxies from IPBurger")
            else:
                logger.error(f"Failed to fetch proxies: {response.status_code}")
                self._load_fallback_proxies()
        
        except Exception as e:
            logger.error(f"Error fetching IPBurger proxies: {e}")
            self._load_fallback_proxies()
    
    def _fetch_brightdata_proxies(self):
        """Fetch proxies from BrightData (placeholder)"""
        logger.warning("BrightData integration not yet implemented, using fallback")
        self._load_fallback_proxies()
    
    def _fetch_smartproxy_proxies(self):
        """Fetch proxies from Smartproxy (placeholder)"""
        logger.warning("Smartproxy integration not yet implemented, using fallback")
        self._load_fallback_proxies()
    
    def _load_manual_proxies(self):
        """Load proxies from manual configuration"""
        # For testing, you can add proxies manually in config
        logger.info("Loading manual proxies from configuration")
        # Placeholder for manual proxy list
        self.proxy_pool = []
    
    def _load_fallback_proxies(self):
        """Load fallback proxy configuration for testing"""
        # This is just for development/testing
        # In production, you should have valid proxy credentials
        logger.warning("Using fallback proxy configuration (for testing only)")
        self.proxy_pool = [
            {
                "ip": "127.0.0.1",
                "port": 8080,
                "username": "",
                "password": "",
                "protocol": "http"
            }
        ]
    
    def format_proxy_url(self, proxy: Dict) -> str:
        """
        Format proxy dictionary into Playwright proxy URL
        
        Args:
            proxy: Dict with ip, port, username, password
            
        Returns:
            Proxy URL string
        """
        protocol = proxy.get("protocol", "http")
        
        if proxy.get("username") and proxy.get("password"):
            return f"{protocol}://{proxy['username']}:{proxy['password']}@{proxy['ip']}:{proxy['port']}"
        else:
            return f"{protocol}://{proxy['ip']}:{proxy['port']}"
    
    def get_usage_stats(self) -> List[Dict]:
        """Get IP usage statistics from tracker"""
        return self.tracker.get_usage_stats()
