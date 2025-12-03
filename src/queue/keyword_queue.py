"""Keyword queue management"""
import csv
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum
from loguru import logger


class KeywordStatus(Enum):
    """Status of keyword in queue"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CAPTCHA = "captcha"
    NOT_FOUND = "not_found"


@dataclass
class Keyword:
    """Keyword data structure"""
    keyword: str
    brand_name: str
    target_url: str
    status: KeywordStatus = KeywordStatus.PENDING
    retry_count: int = 0
    error_message: Optional[str] = None


class KeywordQueue:
    """Manage keyword processing queue"""
    
    def __init__(self, csv_path: str):
        """
        Initialize keyword queue
        
        Args:
            csv_path: Path to CSV file with keywords
        """
        self.csv_path = csv_path
        self.keywords: List[Keyword] = []
        self.current_index = 0
    
    def load_from_csv(self) -> int:
        """
        Load keywords from CSV file
        
        Returns:
            Number of keywords loaded
        """
        csv_file = Path(self.csv_path)
        
        if not csv_file.exists():
            logger.error(f"Keyword CSV not found: {self.csv_path}")
            raise FileNotFoundError(f"CSV file not found: {self.csv_path}")
        
        self.keywords = []
        
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                keyword = Keyword(
                    keyword=row.get('keyword', '').strip(),
                    brand_name=row.get('brand_name', '').strip(),
                    target_url=row.get('target_url', '').strip(),
                )
                
                # Validate
                if keyword.keyword and keyword.target_url:
                    self.keywords.append(keyword)
                else:
                    logger.warning(f"Skipping invalid row: {row}")
        
        logger.info(f"Loaded {len(self.keywords)} keywords from CSV")
        return len(self.keywords)
    
    def get_next(self) -> Optional[Keyword]:
        """
        Get next keyword to process
        
        Returns:
            Keyword object or None if queue empty
        """
        # Find next pending keyword
        for i in range(len(self.keywords)):
            index = (self.current_index + i) % len(self.keywords)
            kw = self.keywords[index]
            
            if kw.status == KeywordStatus.PENDING:
                self.current_index = (index + 1) % len(self.keywords)
                kw.status = KeywordStatus.PROCESSING
                return kw
        
        # Check for failed keywords that can be retried
        for i in range(len(self.keywords)):
            index = (self.current_index + i) % len(self.keywords)
            kw = self.keywords[index]
            
            if kw.status == KeywordStatus.FAILED and kw.retry_count < 3:
                self.current_index = (index + 1) % len(self.keywords)
                kw.status = KeywordStatus.PROCESSING
                kw.retry_count += 1
                logger.info(f"Retrying keyword: {kw.keyword} (attempt {kw.retry_count})")
                return kw
        
        logger.info("No more keywords to process")
        return None
    
    def mark_completed(self, keyword: Keyword):
        """Mark keyword as completed"""
        keyword.status = KeywordStatus.COMPLETED
        logger.info(f"Marked as completed: {keyword.keyword}")
    
    def mark_failed(self, keyword: Keyword, error: str = None):
        """Mark keyword as failed"""
        keyword.status = KeywordStatus.FAILED
        keyword.error_message = error
        logger.warning(f"Marked as failed: {keyword.keyword} - {error}")
    
    def mark_captcha(self, keyword: Keyword):
        """Mark keyword as captcha encountered"""
        keyword.status = KeywordStatus.CAPTCHA
        logger.warning(f"CAPTCHA encountered for: {keyword.keyword}")
    
    def mark_not_found(self, keyword: Keyword):
        """Mark keyword as not found in SERP"""
        keyword.status = KeywordStatus.NOT_FOUND
        logger.info(f"Not found in top 20: {keyword.keyword}")
    
    def get_stats(self) -> Dict:
        """Get queue statistics"""
        stats = {
            'total': len(self.keywords),
            'pending': 0,
            'processing': 0,
            'completed': 0,
            'failed': 0,
            'captcha': 0,
            'not_found': 0,
        }
        
        for kw in self.keywords:
            stats[kw.status.value] += 1
        
        return stats
    
    def get_progress_percentage(self) -> float:
        """Get completion percentage"""
        if not self.keywords:
            return 0.0
        
        completed = sum(
            1 for kw in self.keywords 
            if kw.status in [KeywordStatus.COMPLETED, KeywordStatus.NOT_FOUND]
        )
        
        return (completed / len(self.keywords)) * 100
    
    def reset(self):
        """Reset all keywords to pending"""
        for kw in self.keywords:
            kw.status = KeywordStatus.PENDING
            kw.retry_count = 0
            kw.error_message = None
        
        self.current_index = 0
        logger.info("Queue reset")
