"""Google SERP search automation"""
import asyncio
import random
from typing import Optional, List, Dict
from playwright.async_api import Page
from loguru import logger

from ..browser.human_behavior import HumanBehavior


class SERPSearcher:
    """Automate Google searches with human-like behavior"""
    
    def __init__(self, config, human_behavior: HumanBehavior):
        """
        Initialize SERP searcher
        
        Args:
            config: Settings object
            human_behavior: HumanBehavior instance
        """
        self.config = config
        self.human_behavior = human_behavior
    
    async def search(self, page: Page, query: str) -> bool:
        """
        Perform Google search for query
        
        Args:
            page: Playwright Page instance
            query: Search query
            
        Returns:
            True if search successful, False otherwise
        """
        try:
            logger.info(f"Searching Google for: {query}")
            
            # Navigate to Google
            await page.goto(self.config.search_engine_url, wait_until='domcontentloaded')
            
            # Random delay after page load
            await asyncio.sleep(random.uniform(2, 4))
            
            # Find search input
            search_input = await page.wait_for_selector(
                'textarea[name="q"], input[name="q"]',
                timeout=10000
            )
            
            if not search_input:
                logger.error("Could not find Google search input")
                return False
            
            # Click search box
            await search_input.click()
            await asyncio.sleep(random.uniform(0.3, 0.8))
            
            # Type query with human-like delays
            await self.human_behavior.random_typing(page, query)
            
            # Random delay before pressing Enter
            await asyncio.sleep(random.uniform(0.5, 1.5))
            
            # Press Enter
            await page.keyboard.press('Enter')
            
            # Wait for results to load
            await page.wait_for_load_state('domcontentloaded')
            await asyncio.sleep(random.uniform(2, 4))
            
            logger.info("Search completed")
            return True
        
        except Exception as e:
            logger.error(f"Error performing search: {e}")
            return False
    
    async def go_to_page(self, page: Page, page_number: int) -> bool:
        """
        Navigate to specific SERP page
        
        Args:
            page: Playwright Page instance
            page_number: Page number (2, 3, etc.)
            
        Returns:
            True if navigation successful
        """
        try:
            if page_number < 2:
                return True  # Already on page 1
            
            logger.info(f"Navigating to SERP page {page_number}")
            
            # Look for pagination links
            # Google uses various selectors for pagination
            selectors = [
                f'a[aria-label="Page {page_number}"]',
                f'td:has-text("{page_number}") a',
                'a#pnnext',  # Next button
            ]
            
            clicked = False
            for selector in selectors:
                try:
                    element = await page.wait_for_selector(selector, timeout=3000)
                    if element:
                        await element.click()
                        clicked = True
                        break
                except:
                    continue
            
            if not clicked:
                logger.warning(f"Could not navigate to page {page_number}")
                return False
            
            # Wait for page load
            await page.wait_for_load_state('domcontentloaded')
            await asyncio.sleep(random.uniform(2, 4))
            
            return True
        
        except Exception as e:
            logger.error(f"Error navigating to page {page_number}: {e}")
            return False
    
    async def extract_results(self, page: Page) -> List[Dict]:
        """
        Extract search results from current SERP page
        
        Args:
            page: Playwright Page instance
            
        Returns:
            List of result dictionaries
        """
        results = []
        
        try:
            # Wait for search results container
            await page.wait_for_selector('#search', timeout=5000)
            
            # Extract organic results
            # Google's structure: div with data-sokoban-container or similar
            result_elements = await page.query_selector_all('div.g')
            
            position = 1
            for element in result_elements:
                try:
                    # Extract link
                    link_element = await element.query_selector('a[href]')
                    if not link_element:
                        continue
                    
                    url = await link_element.get_attribute('href')
                    
                    # Skip non-http links (images, etc.)
                    if not url or not url.startswith('http'):
                        continue
                    
                    # Extract title
                    title_element = await element.query_selector('h3')
                    title = await title_element.inner_text() if title_element else ""
                    
                    # Extract snippet
                    snippet_selectors = [
                        'div[data-sncf="1"]',
                        'div.VwiC3b',
                        'span.aCOpRe',
                    ]
                    
                    snippet = ""
                    for selector in snippet_selectors:
                        snippet_element = await element.query_selector(selector)
                        if snippet_element:
                            snippet = await snippet_element.inner_text()
                            break
                    
                    results.append({
                        'position': position,
                        'url': url,
                        'title': title,
                        'snippet': snippet,
                        'element': element,
                    })
                    
                    position += 1
                
                except Exception as e:
                    logger.debug(f"Error extracting result: {e}")
                    continue
            
            logger.info(f"Extracted {len(results)} search results")
            return results
        
        except Exception as e:
            logger.error(f"Error extracting results: {e}")
            return []
    
    async def click_result(self, page: Page, result: Dict) -> bool:
        """
        Click on a search result
        
        Args:
            page: Playwright Page instance
            result: Result dictionary with 'element' key
            
        Returns:
            True if click successful
        """
        try:
            element = result.get('element')
            if not element:
                return False
            
            # Get the link element
            link = await element.query_selector('a[href]')
            if not link:
                return False
            
            # Get bounding box
            box = await link.bounding_box()
            if not box:
                return False
            
            # Move mouse to link
            click_x = box['x'] + box['width'] / 2
            click_y = box['y'] + box['height'] / 2
            
            await self.human_behavior.random_mouse_movement(page, int(click_x), int(click_y))
            
            # Random delay before click
            await asyncio.sleep(random.uniform(0.5, 1.5))
            
            # Click
            await link.click()
            
            logger.info(f"Clicked result: {result['title'][:50]}...")
            
            # Wait for navigation
            await page.wait_for_load_state('domcontentloaded')
            await asyncio.sleep(random.uniform(2, 4))
            
            return True
        
        except Exception as e:
            logger.error(f"Error clicking result: {e}")
            return False
