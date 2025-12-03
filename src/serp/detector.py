"""SERP listing detection for target domain"""
from typing import List, Dict, Optional
from urllib.parse import urlparse
from loguru import logger


class ListingDetector:
    """Detect target domain listings in SERP results"""
    
    def __init__(self, config):
        """
        Initialize listing detector
        
        Args:
            config: Settings object
        """
        self.config = config
        self.target_domain = config.target_domain
    
    def find_target_listing(self, results: List[Dict]) -> Optional[Dict]:
        """
        Find target domain in search results
        
        Args:
            results: List of result dictionaries from SERPSearcher
            
        Returns:
            Result dict if found, None otherwise
        """
        for result in results:
            url = result.get('url', '')
            
            if self._is_target_domain(url):
                logger.info(f"Found target listing at position {result['position']}: {url}")
                return result
        
        logger.warning(f"Target domain {self.target_domain} not found in results")
        return None
    
    def _is_target_domain(self, url: str) -> bool:
        """
        Check if URL belongs to target domain
        
        Args:
            url: URL to check
            
        Returns:
            True if URL matches target domain
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # Remove www. prefix
            if domain.startswith('www.'):
                domain = domain[4:]
            
            target = self.target_domain.lower()
            if target.startswith('www.'):
                target = target[4:]
            
            # Exact match or subdomain match
            return domain == target or domain.endswith('.' + target)
        
        except Exception as e:
            logger.debug(f"Error parsing URL {url}: {e}")
            return False
    
    def get_all_positions(self, results: List[Dict]) -> List[Dict]:
        """
        Get all positions where target domain appears
        
        Args:
            results: List of result dictionaries
            
        Returns:
            List of matching results
        """
        matches = []
        
        for result in results:
            url = result.get('url', '')
            if self._is_target_domain(url):
                matches.append(result)
        
        if matches:
            positions = [r['position'] for r in matches]
            logger.info(f"Target domain found at positions: {positions}")
        
        return matches
    
    def is_in_top_positions(self, results: List[Dict], top_n: int = 20) -> bool:
        """
        Check if target domain appears in top N positions
        
        Args:
            results: List of result dictionaries
            top_n: Number of top positions to check
            
        Returns:
            True if found in top N positions
        """
        for result in results[:top_n]:
            if self._is_target_domain(result.get('url', '')):
                return True
        
        return False
