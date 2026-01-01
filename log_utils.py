"""Shared utility functions for log file operations."""
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


def read_last_month_from_log(log_file: Path, debug: bool = False) -> str:
    """
    Read the log file and return the last month from the most recent entry.
    
    Args:
        log_file: Path to the log file
        debug: Whether this is debug mode (for logging)
        
    Returns:
        str: Last month in format 'YYYY-MM', or None if not found
    """
    prefix = "[DEBUG] " if debug else ""
    
    try:
        if log_file.exists():
            with open(log_file, 'r') as f:
                lines = f.readlines()
                if lines:
                    # Get the last line and extract the month
                    last_entry = lines[-1].strip()
                    if last_entry:
                        # Format is YYYY-MM-DD
                        year_month = last_entry[:7]  # YYYY-MM
                        logger.info(f"{prefix}Loaded last month from log: {year_month}")
                        return year_month
                    else:
                        logger.info(f"{prefix}Log file is empty")
                else:
                    logger.info(f"{prefix}Log file is empty")
        else:
            logger.info(f"{prefix}Log file doesn't exist yet: {log_file}")
        
        return None
        
    except Exception as e:
        logger.error(f"{prefix}Error reading log file: {e}")
        return None


def append_to_log(log_file: Path, date: datetime, debug: bool = False) -> bool:
    """
    Append a date entry to the log file.
    
    Args:
        log_file: Path to the log file
        date: The date to log
        debug: Whether this is debug mode (for logging)
        
    Returns:
        bool: True if successful, False otherwise
    """
    prefix = "[DEBUG] " if debug else ""
    
    try:
        date_str = date.strftime('%Y-%m-%d')
        with open(log_file, 'a') as f:
            f.write(f"{date_str}\n")
        logger.info(f"{prefix}Logged prompt date: {date_str}")
        return True
        
    except Exception as e:
        logger.error(f"{prefix}Error writing to log file: {e}")
        return False
