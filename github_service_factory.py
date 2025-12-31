"""Factory for creating the appropriate GitHub service based on debug mode."""
import logging
from github_service import GitHubService
from local_github_service import LocalGitHubService

logger = logging.getLogger(__name__)


def create_github_service(debug: bool = False):
    """
    Create the appropriate GitHub service based on debug mode.
    
    Args:
        debug: If True, creates LocalGitHubService that saves locally.
               If False, creates GitHubService that pushes to GitHub.
    
    Returns:
        GitHubService or LocalGitHubService instance
    """
    if debug:
        logger.info("[DEBUG] Creating LocalGitHubService (saves to fake_github/)")
        return LocalGitHubService()
    else:
        logger.info("Creating GitHubService (pushes to GitHub)")
        return GitHubService()
