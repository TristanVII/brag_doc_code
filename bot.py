import discord
from discord.ext import commands
import logging
import argparse
import config
from message_handler import MessageHandler
from github_service_factory import create_github_service
from scheduler_factory import create_scheduler
from debug_scheduler import DebugScheduler

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BragDocBot(commands.Bot):
    """Discord bot for automated brag document collection."""
    
    def __init__(self, debug: bool = False):
        # Set up intents
        intents = discord.Intents.default()
        intents.message_content = True
        intents.dm_messages = True
        intents.guilds = True
        
        super().__init__(command_prefix='!', intents=intents)
        
        self.debug = debug
        
        # Create services using factories
        github_service = create_github_service(debug=debug)
        self.message_handler = MessageHandler(github_service)
        self.scheduler = None
    
    async def setup_hook(self):
        """Called when the bot is starting up."""
        if self.debug:
            logger.info("[DEBUG] Setting up bot in DEBUG mode...")
        else:
            logger.info("Setting up bot...")
        
        # Initialize scheduler using factory
        self.scheduler = create_scheduler(self, debug=self.debug)
        await self.scheduler.start()
        
        logger.info("Bot setup complete")
    
    async def on_ready(self):
        """Called when the bot is ready and connected."""
        logger.info(f'Logged in as {self.user} (ID: {self.user.id})')
        logger.info(f'Connected to {len(self.guilds)} guilds')
        logger.info(f'Monitoring DMs for user ID: {config.DISCORD_USER_ID}')
        if self.debug:
            logger.info('[DEBUG] Bot is ready! Send any message to trigger a prompt.')
        else:
            logger.info('Bot is ready!')
        
        user = await self.fetch_user(config.DISCORD_USER_ID)
        await user.send(content="Bot is ready!")
    
    async def on_message(self, message: discord.Message):
        """Handle incoming messages."""
        # Ignore messages from the bot itself
        if message.author.id == self.user.id:
            return
        
        # Only process DMs from the configured user
        if not isinstance(message.channel, discord.DMChannel):
            return
        
        if message.author.id != config.DISCORD_USER_ID:
            await message.channel.send("Sorry, this bot is configured for a specific user only.")
            return
        
        # Check if we're waiting for a response
        if not self.message_handler.is_waiting_for_response(message.author.id):
            # In debug mode, handle keywords
            message_lower = message.content.strip().lower()
            if message_lower == 'force_daily':
                await self.scheduler.send_daily_prompt()
                return
            if self.debug and isinstance(self.scheduler, DebugScheduler):
                
                # Handle ping command
                if message_lower == "ping":
                    await message.channel.send("pong")
                    return
                
                # Handle daily command
                elif message_lower == "daily":
                    await self.scheduler.send_daily_prompt()
                    return
                
                # Handle monthly command
                elif message_lower == "monthly":
                    await self.scheduler.send_monthly_prompt()
                    return
                
                # Any other input triggers the next prompt (alternating)
                else:
                    await self.scheduler.trigger_next_prompt()
                    return
            
            # Not waiting for a response in normal mode
            await message.channel.send(
                "👋 Hi! I'm your brag document bot.\n\n"
                "I'll send you daily prompts at 5 PM and monthly check-ins on the 1st of each month. "
                "Just reply to those prompts and I'll save your accomplishments!\n\n"
                "No prompt right now - you'll hear from me at the scheduled times!"
            )
            return
        
        # Process the response
        response_type = self.message_handler.get_waiting_type(message.author.id)
        logger.info(f"Processing {response_type} response from user {message.author.id}")
        
        # Show typing indicator while processing
        async with message.channel.typing():
            success, response_message = await self.message_handler.handle_response(
                message.author.id,
                message.content
            )
        
        # Send response
        await message.channel.send(response_message)
        
        if success:
            logger.info(f"Successfully processed {response_type} entry")
    
    async def on_error(self, event, *args, **kwargs):
        """Handle errors."""
        logger.exception(f'Error in {event}')
    
    async def close(self):
        """Clean up when bot is shutting down."""
        logger.info("Shutting down bot...")
        if self.scheduler:
            await self.scheduler.stop()
        await super().close()


def main():
    """Main entry point for the bot."""
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description='Brag Document Discord Bot')
    parser.add_argument('--debug', action='store_true', 
                       help='Run in debug mode (saves locally, triggers on any input)')
    args = parser.parse_args()
    
    try:
        # Set debug mode
        config.DEBUG = args.debug
        
        if args.debug:
            logger.info("="*60)
            logger.info("[DEBUG MODE ENABLED]")
            logger.info("- Saving to fake_github/ folder instead of GitHub")
            logger.info("- Send any message to trigger prompts (alternates daily/monthly)")
            logger.info("="*60)
        
        # Validate configuration
        config.validate_config()
        logger.info("Configuration validated successfully")
        
        # Create and run bot
        bot = BragDocBot(debug=args.debug)
        bot.run(config.DISCORD_TOKEN)
        
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        logger.error("Please check your .env file and ensure all required variables are set")
        exit(1)
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        exit(1)


if __name__ == '__main__':
    main()
