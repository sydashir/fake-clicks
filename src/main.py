"""Main application entry point"""
import asyncio
import sys
import json
from pathlib import Path
from loguru import logger

from .config import Settings
from .proxy import ProxyManager
from .browser import StealthBrowser, HumanBehavior
from .serp import SERPSearcher, ListingDetector
from .queue import KeywordQueue, KeywordStatus
from .logging import setup_logging, log_session_start, log_session_end


class TrafficBot:
    """Main traffic bot orchestrator"""
    
    def __init__(self, config_path: str = "config.yaml", keywords_csv: str = "data/keywords.csv"):
        """
        Initialize traffic bot
        
        Args:
            config_path: Path to configuration file
            keywords_csv: Path to keywords CSV file
        """
        # Load configuration
        self.config = Settings(config_path)
        
        # Setup logging
        setup_logging(self.config)
        
        logger.info("=" * 60)
        logger.info("Traffic Bot Starting")
        logger.info("=" * 60)
        
        # Initialize components
        self.proxy_manager = ProxyManager(self.config)
        self.keyword_queue = KeywordQueue(keywords_csv)
        self.human_behavior = HumanBehavior(self.config)
        self.serp_searcher = SERPSearcher(self.config, self.human_behavior)
        self.listing_detector = ListingDetector(self.config)
        
        # Load keywords
        self.keyword_queue.load_from_csv()
    
    async def process_keyword(self, keyword):
        """
        Process a single keyword
        
        Args:
            keyword: Keyword object from queue
        """
        browser = None
        proxy = None
        
        try:
            # Get proxy
            proxy = self.proxy_manager.get_next_proxy()
            if not proxy:
                logger.error("No proxies available")
                self.keyword_queue.mark_failed(keyword, "No proxies available")
                return
            
            log_session_start(keyword.keyword, proxy['ip'])
            
            # Start browser with proxy
            browser = StealthBrowser(self.config, proxy)
            page = await browser.start()
            
            # Check if CAPTCHA on initial page
            if await browser.check_captcha():
                logger.warning("CAPTCHA detected on browser start")
                self.keyword_queue.mark_captcha(keyword)
                return
            
            # Perform search
            search_success = await self.serp_searcher.search(page, keyword.keyword)
            
            if not search_success:
                self.keyword_queue.mark_failed(keyword, "Search failed")
                return
            
            # Check for CAPTCHA after search
            if await browser.check_captcha():
                logger.warning("CAPTCHA detected after search")
                self.keyword_queue.mark_captcha(keyword)
                self.proxy_manager.tracker.log_session(
                    keyword=keyword.keyword,
                    ip_address=proxy['ip'],
                    status="captcha"
                )
                return
            
            # Extract results from page 1
            results = await self.serp_searcher.extract_results(page)
            
            # Look for target listing
            target_listing = self.listing_detector.find_target_listing(results)
            
            # If not found on page 1, try page 2
            if not target_listing and self.config.max_serp_pages >= 2:
                logger.info("Target not found on page 1, checking page 2")
                
                if await self.serp_searcher.go_to_page(page, 2):
                    results_page_2 = await self.serp_searcher.extract_results(page)
                    
                    # Adjust positions for page 2 (add 10)
                    for result in results_page_2:
                        result['position'] += 10
                    
                    target_listing = self.listing_detector.find_target_listing(results_page_2)
            
            if not target_listing:
                logger.info(f"Target not found in top {self.config.max_serp_pages * 10} for: {keyword.keyword}")
                self.keyword_queue.mark_not_found(keyword)
                
                self.proxy_manager.tracker.log_session(
                    keyword=keyword.keyword,
                    ip_address=proxy['ip'],
                    status="not_found"
                )
                return
            
            # Click on target listing
            click_success = await self.serp_searcher.click_result(page, target_listing)
            
            if not click_success:
                self.keyword_queue.mark_failed(keyword, "Failed to click result")
                return
            
            # Wait a moment for page to load
            await asyncio.sleep(2)
            
            # Check for CAPTCHA on target site
            if await browser.check_captcha():
                logger.warning("CAPTCHA on target site")
                # Still count as success since we got to the site
            
            # Perform human-like interactions on target page
            interactions = {
                'scrolled': True,
                'clicks': [],
                'dwell_time': 0,
            }
            
            try:
                await self.human_behavior.interact_with_page(
                    page,
                    click_targets=self.config.click_targets
                )
                interactions['clicks'] = self.config.click_targets
            except Exception as e:
                logger.warning(f"Error during page interaction: {e}")
            
            # Mark as completed
            self.keyword_queue.mark_completed(keyword)
            
            # Log session to database
            self.proxy_manager.tracker.log_session(
                keyword=keyword.keyword,
                ip_address=proxy['ip'],
                target_url=target_listing['url'],
                serp_position=target_listing['position'],
                clicked=True,
                interactions=json.dumps(interactions),
                status="success"
            )
            
            log_session_end(keyword.keyword, "success", target_listing['position'])
        
        except Exception as e:
            logger.error(f"Error processing keyword '{keyword.keyword}': {e}")
            self.keyword_queue.mark_failed(keyword, str(e))
            
            if proxy:
                self.proxy_manager.tracker.log_session(
                    keyword=keyword.keyword,
                    ip_address=proxy['ip'],
                    status="error",
                    error_message=str(e)
                )
        
        finally:
            # Always close browser
            if browser:
                try:
                    await browser.close()
                except:
                    pass
    
    async def run(self, max_keywords: int = None):
        """
        Run the traffic bot
        
        Args:
            max_keywords: Maximum number of keywords to process (None for all)
        """
        logger.info(f"Starting bot run with {len(self.keyword_queue.keywords)} keywords")
        
        processed = 0
        
        while True:
            # Get next keyword
            keyword = self.keyword_queue.get_next()
            
            if not keyword:
                logger.info("No more keywords to process")
                break
            
            # Process keyword
            await self.process_keyword(keyword)
            
            processed += 1
            
            # Check limit
            if max_keywords and processed >= max_keywords:
                logger.info(f"Reached maximum keyword limit: {max_keywords}")
                break
            
            # Add delay between keywords
            delay = 30  # 30 seconds between searches
            logger.info(f"Waiting {delay}s before next keyword...")
            await asyncio.sleep(delay)
        
        # Print final statistics
        stats = self.keyword_queue.get_stats()
        logger.info("=" * 60)
        logger.info("Bot Run Complete")
        logger.info("=" * 60)
        logger.info(f"Total Keywords: {stats['total']}")
        logger.info(f"Completed: {stats['completed']}")
        logger.info(f"Not Found: {stats['not_found']}")
        logger.info(f"Failed: {stats['failed']}")
        logger.info(f"CAPTCHA: {stats['captcha']}")
        logger.info(f"Progress: {self.keyword_queue.get_progress_percentage():.1f}%")
        logger.info("=" * 60)


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Traffic Bot - Human-like SERP interaction")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to configuration file"
    )
    parser.add_argument(
        "--keywords",
        default="data/keywords.csv",
        help="Path to keywords CSV file"
    )
    parser.add_argument(
        "--max",
        type=int,
        default=None,
        help="Maximum number of keywords to process"
    )
    
    args = parser.parse_args()
    
    # Create and run bot
    bot = TrafficBot(config_path=args.config, keywords_csv=args.keywords)
    await bot.run(max_keywords=args.max)


if __name__ == "__main__":
    asyncio.run(main())
