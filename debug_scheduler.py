import logging
import discord
import config

logger = logging.getLogger(__name__)


class DebugScheduler:
    """Debug scheduler that sends prompts on any user input instead of on a schedule."""
    
    def __init__(self, bot):
        self.bot = bot
        self.prompt_type = 'daily'  # Start with daily, alternate on each trigger
        self.daily_question_index = 0
        
    async def start(self):
        """Start the debug scheduler (no-op since it's triggered manually)."""
        logger.info("[DEBUG] Debug scheduler started - prompts will be sent on any user input")
    
    async def stop(self):
        """Stop the scheduler (no-op)."""
        logger.info("[DEBUG] Debug scheduler stopped")
    
    async def trigger_next_prompt(self):
        """
        Trigger the next prompt (alternates between daily and monthly).
        Called when the bot receives any message from the user.
        """
        try:
            if self.prompt_type == 'daily':
                await self.send_daily_prompt()
                self.prompt_type = 'monthly'  # Next time send monthly
            else:
                await self.send_monthly_prompt()
                self.prompt_type = 'daily'  # Next time send daily
                
        except Exception as e:
            logger.error(f"[DEBUG] Error triggering prompt: {e}")
    
    async def send_daily_prompt(self):
        """Send a daily brag document prompt to the user."""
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
                await user.send(f"[DEBUG MODE] {question}")
                logger.info(f"[DEBUG] Sent daily prompt to user {config.DISCORD_USER_ID}")
                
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
                
                # Mark that we're waiting for a monthly response
                self.bot.message_handler.set_waiting_for_monthly(config.DISCORD_USER_ID)
                
            except discord.Forbidden:
                logger.error(f"Cannot send DM to user {config.DISCORD_USER_ID} - they may have DMs disabled")
            except Exception as e:
                logger.error(f"[DEBUG] Error sending monthly prompt: {e}")
                
        except Exception as e:
            logger.error(f"[DEBUG] Error in send_monthly_prompt: {e}")
