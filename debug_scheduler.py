import logging
import discord
import config
from datetime import datetime
from pathlib import Path
from log_utils import read_last_month_from_log, append_to_log

logger = logging.getLogger(__name__)


class DebugScheduler:
    """Debug scheduler that sends prompts on any user input instead of on a schedule."""
    
    def __init__(self, bot):
        self.bot = bot
        self.daily_question_index = 0
        self.log_file = Path("questions_debug_log.txt")
        self.last_month = None  # Will be set from log file
        
    async def start(self):
        """Start the debug scheduler (no-op since it's triggered manually)."""
        # Read the log file to determine the last month
        self.last_month = read_last_month_from_log(self.log_file, debug=True)
        logger.info(f"[DEBUG] Debug scheduler started - last month in log: {self.last_month}")
    
    def _read_last_month_from_log(self):
        """Read the log file and set the last month from the most recent entry."""
        try:
            if self.log_file.exists():
                with open(self.log_file, 'r') as f:
                    lines = f.readlines()
                    if lines:
                        # Get the last line and extract the month
                        last_entry = lines[-1].strip()
                        if last_entry:
                            # Format is YYYY-MM-DD
                            year_month = last_entry[:7]  # YYYY-MM
                            self.last_month = year_month
                            logger.info(f"[DEBUG] Loaded last month from log: {self.last_month}")
                        else:
                            logger.info("[DEBUG] Log file is empty")
                    else:
                        logger.info("[DEBUG] Log file is empty")
            else:
                logger.info(f"[DEBUG] Log file doesn't exist yet: {self.log_file}")
        except Exception as e:
            logger.error(f"[DEBUG] Error reading log file: {e}")
    
    def _append_to_log(self, date: datetime):
        """Append a date entry to the log file."""
        try:
            date_str = date.strftime('%Y-%m-%d')
            with open(self.log_file, 'a') as f:
                f.write(f"{date_str}\n")
            logger.info(f"[DEBUG] Logged prompt date: {date_str}")
        except Exception as e:
            logger.error(f"[DEBUG] Error writing to log file: {e}")
    
    def _should_send_monthly(self) -> bool:
        """Check if we should send a monthly prompt (month changed)."""
        current_date = datetime.now(config.TIMEZONE)
        current_month = current_date.strftime('%Y-%m')
        
        # If we have no last month record, don't send monthly yet
        if self.last_month is None:
            return False
        
        # If month changed, send monthly
        if current_month != self.last_month:
            logger.info(f"[DEBUG] Month changed from {self.last_month} to {current_month}, sending monthly prompt")
            return True
        
        return False
    
    async def trigger_next_prompt(self):
        """
        Trigger the next prompt (daily by default, monthly if month changed).
        Called when the bot receives any message from the user.
        """
        try:
            # Check if we should send monthly prompt (month changed)
            if self._should_send_monthly():
                await self.send_monthly_prompt()
            else:
                await self.send_daily_prompt()
                
        except Exception as e:
            logger.error(f"[DEBUG] Error triggering prompt: {e}")
    
    async def send_daily_prompt(self):
        """Send a daily brag document prompt to the user."""
        try:
            # Skip daily prompt on the 1st of the month (monthly prompt takes precedence)
            current_date = datetime.now(config.TIMEZONE)
            if current_date.day == 1:
                logger.info("[DEBUG] Skipping daily prompt on 1st of month - monthly prompt takes precedence")
                return
            
            # Get the target user
            user = await self.bot.fetch_user(config.DISCORD_USER_ID)
            if not user:
                logger.error(f"Could not find user with ID {config.DISCORD_USER_ID}")
                return
            
            # Rotate through questions for variety
            question = config.DAILY_QUESTIONS[self.daily_question_index]
            self.daily_question_index = (self.daily_question_index + 1) % len(config.DAILY_QUESTIONS)
            
            # Send the DM
            try:
                await user.send(f"[DEBUG MODE] {question}")
                logger.info(f"[DEBUG] Sent daily prompt to user {config.DISCORD_USER_ID}")
                
                # Log this prompt and update last month
                current_date = datetime.now(config.TIMEZONE)
                append_to_log(self.log_file, current_date, debug=True)
                self.last_month = current_date.strftime('%Y-%m')
                
                # Mark that we're waiting for a response
                self.bot.message_handler.set_waiting_for_daily(config.DISCORD_USER_ID, question)
                
            except discord.Forbidden:
                logger.error(f"Cannot send DM to user {config.DISCORD_USER_ID} - they may have DMs disabled")
            except Exception as e:
                logger.error(f"[DEBUG] Error sending daily prompt: {e}")
                
        except Exception as e:
            logger.error(f"[DEBUG] Error in send_daily_prompt: {e}")
    
    async def send_monthly_prompt(self):
        """Send a monthly reflection prompt to the user."""
        try:
            # Get the target user
            user = await self.bot.fetch_user(config.DISCORD_USER_ID)
            if not user:
                logger.error(f"Could not find user with ID {config.DISCORD_USER_ID}")
                return
            
            # Send the monthly questions
            try:
                await user.send(f"[DEBUG MODE] {config.MONTHLY_QUESTIONS}")
                logger.info(f"[DEBUG] Sent monthly prompt to user {config.DISCORD_USER_ID}")
                
                # Log this prompt and update last month
                current_date = datetime.now(config.TIMEZONE)
                append_to_log(self.log_file, current_date, debug=True)
                self.last_month = current_date.strftime('%Y-%m')
                
                # Mark that we're waiting for a monthly response
                self.bot.message_handler.set_waiting_for_monthly(config.DISCORD_USER_ID)
                
            except discord.Forbidden:
                logger.error(f"Cannot send DM to user {config.DISCORD_USER_ID} - they may have DMs disabled")
            except Exception as e:
                logger.error(f"[DEBUG] Error sending monthly prompt: {e}")
                
        except Exception as e:
            logger.error(f"[DEBUG] Error in send_monthly_prompt: {e}")
