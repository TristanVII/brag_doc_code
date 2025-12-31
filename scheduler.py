from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import logging
from datetime import datetime
import discord
import config

logger = logging.getLogger(__name__)


class BragDocScheduler:
    """Handles scheduled prompts for the brag document bot."""
    
    def __init__(self, bot):
        self.bot = bot
        self.scheduler = AsyncIOScheduler(timezone=config.TIMEZONE)
        self.daily_question_index = 0
    
    async def start(self):
        """Start the scheduler with daily and monthly jobs."""
        try:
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
            
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")
            raise
    
    async def stop(self):
        """Stop the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")
    
    async def send_daily_prompt(self):
        """Send the daily brag document prompt to the user."""
        try:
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
