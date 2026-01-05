import logging
from datetime import datetime
from typing import Optional
import config
from gemini_service import GeminiService

logger = logging.getLogger(__name__)


class MessageHandler:
    """Handles incoming Discord messages and processes brag document entries."""
    
    def __init__(self, github_service):
        self.github_service = github_service
        self.gemini_service = GeminiService()
        self.waiting_for_response = {}  # {user_id: {'type': 'daily'|'monthly', 'question': str, 'timestamp': datetime}}
    
    def set_waiting_for_daily(self, user_id: int, question: str):
        """Mark that we're waiting for a daily response from the user."""
        self.waiting_for_response[user_id] = {
            'type': 'daily',
            'question': question,
            'timestamp': datetime.now(config.TIMEZONE)
        }
        logger.info(f"Waiting for daily response from user {user_id}")
    
    def set_waiting_for_monthly(self, user_id: int):
        """Mark that we're waiting for a monthly response from the user."""
        self.waiting_for_response[user_id] = {
            'type': 'monthly',
            'question': config.MONTHLY_QUESTIONS,
            'timestamp': datetime.now(config.TIMEZONE)
        }
        logger.info(f"Waiting for monthly response from user {user_id}")
    
    def is_waiting_for_response(self, user_id: int) -> bool:
        """Check if we're waiting for a response from this user."""
        return user_id in self.waiting_for_response
    
    def get_waiting_type(self, user_id: int) -> Optional[str]:
        """Get the type of response we're waiting for ('daily' or 'monthly')."""
        if user_id in self.waiting_for_response:
            return self.waiting_for_response[user_id]['type']
        return None
    
    async def handle_response(self, user_id: int, message_content: str) -> tuple[bool, str]:
        """
        Process a user's response to a prompt.
        
        Args:
            user_id: The Discord user ID
            message_content: The message content
            
        Returns:
            tuple: (success: bool, response_message: str)
        """
        if not self.is_waiting_for_response(user_id):
            return False, "I'm not currently waiting for a response. You'll receive your next prompt at the scheduled time!"
        
        waiting_info = self.waiting_for_response[user_id]
        response_type = waiting_info['type']
        question = waiting_info['question']
        prompt_timestamp = waiting_info['timestamp']
        
        try:
            if response_type == 'daily':
                success, msg = await self._process_daily_response(
                    message_content, question, prompt_timestamp
                )
            elif response_type == 'monthly':
                success, msg = await self._process_monthly_response(
                    message_content, prompt_timestamp
                )
            else:
                success, msg = False, "Unknown response type"
            
            # Clear the waiting state after processing first response
            if user_id in self.waiting_for_response:
                del self.waiting_for_response[user_id]
            
            return success, msg
            
        except Exception as e:
            logger.error(f"Error handling response: {e}")
            # Clear waiting state even on error
            if user_id in self.waiting_for_response:
                del self.waiting_for_response[user_id]
            return False, f"Sorry, there was an error processing your response: {str(e)}"
    
    async def _process_daily_response(self, content: str, question: str, timestamp: datetime) -> tuple[bool, str]:
        """Process a daily brag document entry."""
        try:
            # Check if user wants to skip this entry
            if content.strip().upper() == "SKIP":
                date_str = timestamp.strftime('%B %d, %Y')
                logger.info(f"User skipped daily entry for {date_str}")
                return True, f"⏭️ {date_str} was skipped."
            
            # Format the entry with Gemini AI
            logger.info("Formatting daily entry with Gemini...")
            formatted_content = self.gemini_service.format_daily_entry(content)
            
            # Save to GitHub (both original and AI-formatted)
            logger.info("Saving to GitHub...")
            success = self.github_service.save_daily_entry(
                date=timestamp,
                content=content,  # Original response
                question=question,
                ai_summary=formatted_content  # AI-formatted version
            )
            
            if success:
                date_str = timestamp.strftime('%B %d, %Y')
                return True, f"✅ **Entry saved!**\n\nYour accomplishment for {date_str} has been recorded and formatted. Keep up the great work!"
            else:
                return False, "❌ Failed to save entry to GitHub. Please check the logs."
                
        except Exception as e:
            logger.error(f"Error processing daily response: {e}")
            return False, f"❌ Error processing your entry: {str(e)}"
    
    async def _process_monthly_response(self, content: str, timestamp: datetime) -> tuple[bool, str]:
        """Process a monthly reflection entry."""
        try:
            # Format the reflection with Gemini AI
            logger.info("Formatting monthly reflection with Gemini...")
            formatted_content = self.gemini_service.format_monthly_reflection(content)
            
            # Save to GitHub (both original and AI-formatted)
            logger.info("Saving monthly reflection to GitHub...")
            success = self.github_service.save_monthly_entry(
                date=timestamp,
                content=content,  # Original response
                ai_summary=formatted_content  # AI-formatted version
            )
            
            if not success:
                return False, "❌ Failed to save monthly reflection to GitHub."
            
            # Now generate the monthly summary
            logger.info("Generating monthly summary...")
            year = timestamp.year
            month = timestamp.month
            
            # Get all daily entries for the month
            daily_entries = self.github_service.get_daily_entries_for_month(year, month)
            monthly_reflection = self.github_service.get_monthly_reflection(year, month)
            
            # Generate summary with Gemini
            summary = self.gemini_service.generate_monthly_summary(
                daily_entries=daily_entries,
                monthly_reflection=monthly_reflection
            )
            
            # Save summary to GitHub
            summary_success = self.github_service.save_monthly_summary(year, month, summary)
            
            if summary_success:
                month_name = timestamp.strftime('%B %Y')
                return True, f"""✅ **Monthly reflection and summary complete!**

Your reflection for {month_name} has been saved and I've generated a comprehensive summary based on:
- {len(daily_entries)} daily entries
- Your monthly reflection

Check your GitHub repository for the full summary! 🎉"""
            else:
                return True, f"""✅ **Monthly reflection saved!**

Your reflection has been recorded, but there was an issue saving the AI-generated summary. Your reflection is still safely stored."""
                
        except Exception as e:
            logger.error(f"Error processing monthly response: {e}")
            return False, f"❌ Error processing your monthly reflection: {str(e)}"
