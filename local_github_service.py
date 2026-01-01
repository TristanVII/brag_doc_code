import json
import os
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class LocalGitHubService:
    """Debug service that saves brag document entries locally instead of to GitHub."""
    
    def __init__(self, base_path: str = "fake_github"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(exist_ok=True)
        logger.info(f"LocalGitHubService initialized with base path: {self.base_path}")
    
    def save_daily_entry(self, date: datetime, content: str, question: str, ai_summary: str = None) -> bool:
        """
        Save a daily brag document entry locally.
        
        Args:
            date: The date of the entry
            content: The user's original response
            question: The question that was asked
            ai_summary: The AI-formatted version of the response
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create file path: fake_github/daily/2026/2026-01-15.json
            year = date.strftime('%Y')
            date_str = date.strftime('%Y-%m-%d')
            
            dir_path = self.base_path / "daily" / year
            dir_path.mkdir(parents=True, exist_ok=True)
            
            file_path = dir_path / f"{date_str}.json"
            
            # Prepare entry data
            entry_data = {
                "date": date_str,
                "timestamp": date.isoformat(),
                "question": question,
                "response": content,
                "type": "daily"
            }
            
            # Add AI summary if provided
            if ai_summary:
                entry_data["ai_response_summary"] = ai_summary
            
            # Save to file
            with open(file_path, 'w') as f:
                json.dump(entry_data, f, indent=2)
            
            logger.info(f"[DEBUG] Saved daily entry locally: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save daily entry locally: {e}")
            return False
    
    def save_monthly_entry(self, date: datetime, content: str, ai_summary: str = None) -> bool:
        """
        Save a monthly reflection entry locally.
        
        Args:
            date: The date of the entry
            content: The user's original monthly reflection response
            ai_summary: The AI-formatted version of the response
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create file path: fake_github/monthly/2026/01-january-reflection.json
            year = date.strftime('%Y')
            month_num = date.strftime('%m')
            month_name = date.strftime('%B').lower()
            
            dir_path = self.base_path / "monthly" / year
            dir_path.mkdir(parents=True, exist_ok=True)
            
            file_path = dir_path / f"{month_num}-{month_name}-reflection.json"
            
            # Prepare entry data
            entry_data = {
                "date": date.strftime('%Y-%m-%d'),
                "timestamp": date.isoformat(),
                "month": month_name,
                "year": year,
                "response": content,
                "type": "monthly_reflection"
            }
            
            # Add AI summary if provided
            if ai_summary:
                entry_data["ai_response_summary"] = ai_summary
            
            # Save to file
            with open(file_path, 'w') as f:
                json.dump(entry_data, f, indent=2)
            
            logger.info(f"[DEBUG] Saved monthly reflection locally: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save monthly entry locally: {e}")
            return False
    
    def save_monthly_summary(self, year: int, month: int, summary: str) -> bool:
        """
        Save an AI-generated monthly summary locally.
        
        Args:
            year: The year
            month: The month number (1-12)
            summary: The AI-generated summary markdown
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            month_name = datetime(year, month, 1).strftime('%B').lower()
            
            dir_path = self.base_path / "summaries" / str(year)
            dir_path.mkdir(parents=True, exist_ok=True)
            
            file_path = dir_path / f"{month:02d}-{month_name}.md"
            
            # Save to file
            with open(file_path, 'w') as f:
                f.write(summary)
            
            logger.info(f"[DEBUG] Saved monthly summary locally: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save monthly summary locally: {e}")
            return False
    
    def get_daily_entries_for_month(self, year: int, month: int) -> list:
        """
        Retrieve all daily entries for a specific month from local storage.
        
        Args:
            year: The year
            month: The month number (1-12)
            
        Returns:
            list: List of entry dictionaries
        """
        try:
            entries = []
            dir_path = self.base_path / "daily" / str(year)
            
            if not dir_path.exists():
                logger.warning(f"[DEBUG] No entries found for {year}")
                return entries
            
            # Find all files for the requested month
            for file_path in dir_path.glob(f"{year}-{month:02d}-*.json"):
                try:
                    with open(file_path, 'r') as f:
                        entry_data = json.load(f)
                        entries.append(entry_data)
                except Exception as e:
                    logger.error(f"Failed to parse entry {file_path}: {e}")
            
            # Sort entries by date
            entries.sort(key=lambda x: x.get('date', ''))
            logger.info(f"[DEBUG] Retrieved {len(entries)} daily entries for {year}-{month:02d}")
            return entries
            
        except Exception as e:
            logger.error(f"Failed to retrieve daily entries: {e}")
            return []
    
    def get_monthly_reflection(self, year: int, month: int) -> dict:
        """
        Retrieve the monthly reflection for a specific month from local storage.
        
        Args:
            year: The year
            month: The month number (1-12)
            
        Returns:
            dict: The monthly reflection data, or None if not found
        """
        try:
            month_name = datetime(year, month, 1).strftime('%B').lower()
            file_path = self.base_path / "monthly" / str(year) / f"{month:02d}-{month_name}-reflection.json"
            
            if not file_path.exists():
                logger.warning(f"[DEBUG] No monthly reflection found at {file_path}")
                return None
            
            with open(file_path, 'r') as f:
                return json.load(f)
                
        except Exception as e:
            logger.error(f"Failed to retrieve monthly reflection: {e}")
            return None
