"""Logging configuration and utilities"""
import sys
from pathlib import Path
from loguru import logger


def setup_logging(config):
    """
    Configure loguru logger
    
    Args:
        config: Settings object with logging configuration
    """
    # Remove default handler
    logger.remove()
    
    # Add console handler if enabled
    if config.console_output:
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{module}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
            level=config.log_level,
            colorize=True,
        )
    
    # Create log directory
    log_dir = Path(config.log_directory)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Add file handler with rotation
    logger.add(
        log_dir / "traffic_bot_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {module}:{function} - {message}",
        level=config.log_level,
        rotation="00:00",  # Rotate daily at midnight
        retention="30 days",  # Keep logs for 30 days
        compression="zip",  # Compress rotated logs
    )
    
    # Add JSON log for structured data
    logger.add(
        log_dir / "traffic_bot_{time:YYYY-MM-DD}.json",
        format="{message}",
        level="INFO",
        rotation="00:00",
        retention="30 days",
        serialize=True,  # JSON format
    )
    
    logger.info("Logging configured")


def log_session_start(keyword: str, ip: str):
    """Log session start"""
    logger.info(f"=== SESSION START ===")
    logger.info(f"Keyword: {keyword}")
    logger.info(f"IP: {ip}")


def log_session_end(keyword: str, status: str, position: int = None):
    """Log session end"""
    logger.info(f"=== SESSION END ===")
    logger.info(f"Keyword: {keyword}")
    logger.info(f"Status: {status}")
    if position:
        logger.info(f"Position: {position}")
