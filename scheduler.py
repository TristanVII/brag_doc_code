from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import logging
from datetime import datetime
from pathlib import Path
import discord
import config
from log_utils import read_last_month_from_log, append_to_log

logger = logging.getLogger(__name__)


class BragDocScheduler:
    """Handles scheduled prompts for the brag document bot."""
    
    def __init__(self, bot):
        self.bot = bot
        self.scheduler = AsyncIOScheduler(timezone=config.TIMEZONE)
        self.daily_question_index = 0
        self.log_file = Path("questions_log.txt")
        self.last_month = None
    
    async def start(self):
        """Start the scheduler with daily and monthly jobs."""
        try:
            # Read the log file to determine the last month
            self.last_month = read_last_month_from_log(self.log_file, debug=False)
            
            # Daily prompt at 5 PM (or configured time)
            self.scheduler.add_job(
                self.send_daily_prompt,
                CronTrigger(
                    hour=config.DAILY_PROMPT_HOUR,
                    minute=config.DAILY_PROMPT_MINUTE,
                    timezone=config.TIMEZONE
                ),
                id='daily_prompt',
                name='Send daily brag document prompt',
                replace_existing=True
            )
            
            # Monthly prompt on the 1st at 5 PM
            self.scheduler.add_job(
                self.send_monthly_prompt,
                CronTrigger(
                    day=1,
                    hour=config.DAILY_PROMPT_HOUR,
                    minute=config.DAILY_PROMPT_MINUTE,
                    timezone=config.TIMEZONE
                ),
                id='monthly_prompt',
                name='Send monthly reflection prompt',
                replace_existing=True
            )
            
            self.scheduler.start()
            logger.info(f"Scheduler started. Daily prompts at {config.DAILY_PROMPT_HOUR}:{config.DAILY_PROMPT_MINUTE:02d} {config.TIMEZONE}")
            logger.info(f"Monthly prompts on 1st of each month at {config.DAILY_PROMPT_HOUR}:{config.DAILY_PROMPT_MINUTE:02d} {config.TIMEZONE}")
            logger.info(f"Last month from log: {self.last_month}")
            
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")
            raise
    
    async def stop(self):
        """Stop the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")
    
    def _append_to_log(self, date: datetime):
        """Append a date entry to the log file and push to GitHub."""
        # Use shared function to append to log
        if append_to_log(self.log_file, date, debug=False):
            # Push log file to GitHub
            try:
                with open(self.log_file, 'r') as f:
                    log_content = f.read()
                
                # Get github service from message handler
                if hasattr(self.bot.message_handler, 'github_service'):
                    self.bot.message_handler.github_service.save_questions_log(log_content)
                    logger.info("Pushed questions log to GitHub")
            except Exception as e:
                logger.error(f"Failed to push log to GitHub: {e}")
    
    async def send_daily_prompt(self):
        """Send the daily brag document prompt to the user."""
        try:
            # Skip daily prompt on the 1st of the month (monthly prompt takes precedence)
            current_date = datetime.now(config.TIMEZONE)
            if current_date.day == 1:
                logger.info("Skipping daily prompt on 1st of month - monthly prompt takes precedence")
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
                await user.send(question)
                logger.info(f"Sent daily prompt to user {config.DISCORD_USER_ID}")
                
                # Log this prompt and update last month
                current_date = datetime.now(config.TIMEZONE)
                self._append_to_log(current_date)
                self.last_month = current_date.strftime('%Y-%m')
                
                # Mark that we're waiting for a response
                self.bot.message_handler.set_waiting_for_daily(config.DISCORD_USER_ID, question)
                
            except discord.Forbidden:
                logger.error(f"Cannot send DM to user {config.DISCORD_USER_ID} - they may have DMs disabled")
            except Exception as e:
                logger.error(f"Error sending daily prompt: {e}")
                
        except Exception as e:
            logger.error(f"Error in send_daily_prompt: {e}")
    
    async def send_monthly_prompt(self):
        """Send the monthly reflection prompt to the user."""
        try:
            # Get the target user
            user = await self.bot.fetch_user(config.DISCORD_USER_ID)
            if not user:
                logger.error(f"Could not find user with ID {config.DISCORD_USER_ID}")
                return
            
            # Send the monthly questions
            try:
                await user.send(config.MONTHLY_QUESTIONS)
                logger.info(f"Sent monthly prompt to user {config.DISCORD_USER_ID}")
                
                # Log this prompt and update last month
                current_date = datetime.now(config.TIMEZONE)
                self._append_to_log(current_date)
                self.last_month = current_date.strftime('%Y-%m')
                
                # Mark that we're waiting for a monthly response
                self.bot.message_handler.set_waiting_for_monthly(config.DISCORD_USER_ID)
                
            except discord.Forbidden:
                logger.error(f"Cannot send DM to user {config.DISCORD_USER_ID} - they may have DMs disabled")
            except Exception as e:
                logger.error(f"Error sending monthly prompt: {e}")
                
        except Exception as e:
            logger.error(f"Error in send_monthly_prompt: {e}")
    
    async def send_test_daily_prompt(self):
        """Send a test daily prompt immediately (for testing purposes)."""
        logger.info("Sending test daily prompt...")
        await self.send_daily_prompt()
    
    async def send_test_monthly_prompt(self):
        """Send a test monthly prompt immediately (for testing purposes)."""
        logger.info("Sending test monthly prompt...")
        await self.send_monthly_prompt()
