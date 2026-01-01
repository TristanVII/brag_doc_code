import json
from datetime import datetime
from github import Github, GithubException
import logging
import config

logger = logging.getLogger(__name__)


class GitHubService:
    """Service for storing brag document entries in GitHub repository."""
    
    def __init__(self):
        self.github = Github(config.GITHUB_TOKEN)
        self.repo = self.github.get_repo(config.GITHUB_REPO)
    
    def save_daily_entry(self, date: datetime, content: str, question: str, ai_summary: str = None) -> bool:
        """
        Save a daily brag document entry to GitHub.
        
        Args:
            date: The date of the entry
            content: The user's original response
            question: The question that was asked
            ai_summary: The AI-formatted version of the response
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create file path: daily/2026/2026-01-15.json
            year = date.strftime('%Y')
            date_str = date.strftime('%Y-%m-%d')
            file_path = f"daily/{year}/{date_str}.json"
            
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
            
            entry_json = json.dumps(entry_data, indent=2)
            
            # Try to update existing file or create new one
            try:
                # Check if file exists
                existing_file = self.repo.get_contents(file_path)
                # Update existing file
                self.repo.update_file(
                    path=file_path,
                    message=f"Update daily entry: {date_str}",
                    content=entry_json,
                    sha=existing_file.sha
                )
                logger.info(f"Updated existing daily entry: {file_path}")
            except GithubException:
                # File doesn't exist, create it
                self.repo.create_file(
                    path=file_path,
                    message=f"Add daily entry: {date_str}",
                    content=entry_json
                )
                logger.info(f"Created new daily entry: {file_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save daily entry: {e}")
            return False
    
    def save_monthly_entry(self, date: datetime, content: str, ai_summary: str = None) -> bool:
        """
        Save a monthly reflection entry to GitHub.
        
        Args:
            date: The date of the entry
            content: The user's original monthly reflection response
            ai_summary: The AI-formatted version of the response
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create file path: monthly/2026/01-january-reflection.json
            year = date.strftime('%Y')
            month_num = date.strftime('%m')
            month_name = date.strftime('%B').lower()
            file_path = f"monthly/{year}/{month_num}-{month_name}-reflection.json"
            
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
            
            entry_json = json.dumps(entry_data, indent=2)
            
            # Try to update existing file or create new one
            try:
                existing_file = self.repo.get_contents(file_path)
                self.repo.update_file(
                    path=file_path,
                    message=f"Update monthly reflection: {month_name} {year}",
                    content=entry_json,
                    sha=existing_file.sha
                )
                logger.info(f"Updated existing monthly reflection: {file_path}")
            except GithubException:
                self.repo.create_file(
                    path=file_path,
                    message=f"Add monthly reflection: {month_name} {year}",
                    content=entry_json
                )
                logger.info(f"Created new monthly reflection: {file_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save monthly entry: {e}")
            return False
    
    def save_monthly_summary(self, year: int, month: int, summary: str) -> bool:
        """
        Save an AI-generated monthly summary to GitHub.
        
        Args:
            year: The year
            month: The month number (1-12)
            summary: The AI-generated summary markdown
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            month_name = datetime(year, month, 1).strftime('%B').lower()
            file_path = f"summaries/{year}/{month:02d}-{month_name}.md"
            
            # Try to update existing file or create new one
            try:
                existing_file = self.repo.get_contents(file_path)
                self.repo.update_file(
                    path=file_path,
                    message=f"Update monthly summary: {month_name} {year}",
                    content=summary,
                    sha=existing_file.sha
                )
                logger.info(f"Updated existing monthly summary: {file_path}")
            except GithubException:
                self.repo.create_file(
                    path=file_path,
                    message=f"Add monthly summary: {month_name} {year}",
                    content=summary
                )
                logger.info(f"Created new monthly summary: {file_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save monthly summary: {e}")
            return False
    
    def get_daily_entries_for_month(self, year: int, month: int) -> list:
        """
        Retrieve all daily entries for a specific month.
        
        Args:
            year: The year
            month: The month number (1-12)
            
        Returns:
            list: List of entry dictionaries
        """
        try:
            entries = []
            dir_path = f"daily/{year}"
            
            try:
                contents = self.repo.get_contents(dir_path)
            except GithubException:
                logger.warning(f"No entries found for {year}")
                return entries
            
            for content_file in contents:
                # Check if file belongs to the requested month
                if content_file.name.startswith(f"{year}-{month:02d}"):
                    try:
                        file_content = content_file.decoded_content.decode('utf-8')
                        entry_data = json.loads(file_content)
                        entries.append(entry_data)
                    except Exception as e:
                        logger.error(f"Failed to parse entry {content_file.name}: {e}")
            
            # Sort entries by date
            entries.sort(key=lambda x: x.get('date', ''))
            return entries
            
        except Exception as e:
            logger.error(f"Failed to retrieve daily entries: {e}")
            return []
    
    def get_monthly_reflection(self, year: int, month: int) -> dict:
        """
        Retrieve the monthly reflection for a specific month.
        
        Args:
            year: The year
            month: The month number (1-12)
            
        Returns:
            dict: The monthly reflection data, or None if not found
        """
        try:
            month_name = datetime(year, month, 1).strftime('%B').lower()
            file_path = f"monthly/{year}/{month:02d}-{month_name}-reflection.json"
            
            try:
                content_file = self.repo.get_contents(file_path)
                file_content = content_file.decoded_content.decode('utf-8')
                return json.loads(file_content)
            except GithubException:
                logger.warning(f"No monthly reflection found at {file_path}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to retrieve monthly reflection: {e}")
            return None
    
    def save_questions_log(self, log_content: str) -> bool:
        """
        Save the questions log file to GitHub.
        
        Args:
            log_content: The content of the questions log file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            file_path = "questions_log.txt"
            
            # Try to update existing file or create new one
            try:
                existing_file = self.repo.get_contents(file_path)
                self.repo.update_file(
                    path=file_path,
                    message="Update questions log",
                    content=log_content,
                    sha=existing_file.sha
                )
                logger.info(f"Updated questions log: {file_path}")
            except GithubException:
                self.repo.create_file(
                    path=file_path,
                    message="Add questions log",
                    content=log_content
                )
                logger.info(f"Created questions log: {file_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save questions log: {e}")
            return False
