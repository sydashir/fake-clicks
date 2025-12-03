"""Database models and IP tracking functionality"""
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict
from loguru import logger


class IPTracker:
    """Track IP usage and enforce monthly limits"""
    
    def __init__(self, db_path: str = "data/traffic_bot.db"):
        self.db_path = db_path
        self._ensure_database()
    
    def _ensure_database(self):
        """Create database and tables if they don't exist"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create ip_usage table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ip_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address VARCHAR(45) NOT NULL UNIQUE,
                last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                monthly_count INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_ip_address 
            ON ip_usage(ip_address)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_monthly_count 
            ON ip_usage(monthly_count)
        """)
        
        # Create keyword_sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS keyword_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword VARCHAR(500) NOT NULL,
                target_url VARCHAR(1000),
                ip_address VARCHAR(45),
                serp_position INTEGER,
                clicked BOOLEAN DEFAULT FALSE,
                interactions TEXT,
                status VARCHAR(50),
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_keyword 
            ON keyword_sessions(keyword)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_created_at 
            ON keyword_sessions(created_at)
        """)
        
        conn.commit()
        conn.close()
        
        logger.info(f"Database initialized at {self.db_path}")
    
    def can_use_ip(self, ip_address: str, monthly_limit: int = 2) -> bool:
        """Check if IP can be used (under monthly limit)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Reset monthly counts if it's a new month
        self._reset_monthly_counts_if_needed(cursor)
        
        cursor.execute(
            "SELECT monthly_count FROM ip_usage WHERE ip_address = ?",
            (ip_address,)
        )
        
        result = cursor.fetchone()
        conn.close()
        
        if result is None:
            return True  # Never used before
        
        monthly_count = result[0]
        return monthly_count < monthly_limit
    
    def record_usage(self, ip_address: str):
        """Record IP usage, increment monthly count"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if IP exists
        cursor.execute(
            "SELECT id, monthly_count FROM ip_usage WHERE ip_address = ?",
            (ip_address,)
        )
        
        result = cursor.fetchone()
        
        if result:
            # Update existing record
            cursor.execute("""
                UPDATE ip_usage 
                SET last_used = CURRENT_TIMESTAMP,
                    monthly_count = monthly_count + 1
                WHERE ip_address = ?
            """, (ip_address,))
            
            logger.debug(f"Updated IP usage for {ip_address}")
        else:
            # Insert new record
            cursor.execute("""
                INSERT INTO ip_usage (ip_address, monthly_count)
                VALUES (?, 1)
            """, (ip_address,))
            
            logger.debug(f"Recorded new IP usage for {ip_address}")
        
        conn.commit()
        conn.close()
    
    def _reset_monthly_counts_if_needed(self, cursor):
        """Reset monthly counts if it's a new month"""
        # Get the oldest last_used timestamp
        cursor.execute("SELECT MIN(last_used) FROM ip_usage")
        result = cursor.fetchone()
        
        if result and result[0]:
            oldest_used = datetime.strptime(result[0], "%Y-%m-%d %H:%M:%S")
            current_time = datetime.now()
            
            # If oldest usage is from a previous month, reset all counts
            if oldest_used.month != current_time.month or oldest_used.year != current_time.year:
                cursor.execute("UPDATE ip_usage SET monthly_count = 0")
                logger.info("Reset monthly IP usage counts for new month")
    
    def get_usage_stats(self) -> List[Dict]:
        """Get IP usage statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT ip_address, monthly_count, last_used
            FROM ip_usage
            ORDER BY monthly_count DESC, last_used DESC
        """)
        
        results = cursor.fetchall()
        conn.close()
        
        return [
            {
                "ip": row[0],
                "count": row[1],
                "last_used": row[2]
            }
            for row in results
        ]
    
    def log_session(self, keyword: str, ip_address: str, target_url: str = None,
                    serp_position: int = None, clicked: bool = False,
                    interactions: str = None, status: str = "success",
                    error_message: str = None):
        """Log a keyword search session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO keyword_sessions 
            (keyword, target_url, ip_address, serp_position, clicked, 
             interactions, status, error_message)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (keyword, target_url, ip_address, serp_position, clicked,
              interactions, status, error_message))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Logged session: {keyword} | IP: {ip_address} | Status: {status}")
    
    def get_session_history(self, limit: int = 100) -> List[Dict]:
        """Get recent session history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT keyword, ip_address, serp_position, clicked, status, created_at
            FROM keyword_sessions
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        
        results = cursor.fetchall()
        conn.close()
        
        return [
            {
                "keyword": row[0],
                "ip": row[1],
                "position": row[2],
                "clicked": bool(row[3]),
                "status": row[4],
                "timestamp": row[5]
            }
            for row in results
        ]
