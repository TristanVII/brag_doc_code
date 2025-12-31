"""Factory for creating the appropriate scheduler based on debug mode."""
import logging
from scheduler import BragDocScheduler
from debug_scheduler import DebugScheduler

logger = logging.getLogger(__name__)


def create_scheduler(bot, debug: bool = False):
    """
    Create the appropriate scheduler based on debug mode.
    
    Args:
        bot: The Discord bot instance
        debug: If True, creates DebugScheduler that triggers on any input.
               If False, creates BragDocScheduler that uses cron scheduling.
    
    Returns:
        BragDocScheduler or DebugScheduler instance
    """
    if debug:
        logger.info("[DEBUG] Creating DebugScheduler (triggers on any input)")
        return DebugScheduler(bot)
    else:
        logger.info("Creating BragDocScheduler (uses cron scheduling)")
        return BragDocScheduler(bot)
