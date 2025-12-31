import os
from dotenv import load_dotenv
import pytz

# Load environment variables
load_dotenv()

# Debug Mode
DEBUG = False  # Set by command-line argument

# Discord Configuration
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
DISCORD_USER_ID = int(os.getenv('DISCORD_USER_ID', 0))

# GitHub Configuration
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
GITHUB_REPO = os.getenv('GITHUB_REPO')

# Gemini AI Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# Timezone Configuration
TIMEZONE = pytz.timezone(os.getenv('TIMEZONE', 'America/Los_Angeles'))

# Schedule Configuration
DAILY_PROMPT_HOUR = int(os.getenv('DAILY_PROMPT_HOUR', 17))  # 5 PM
DAILY_PROMPT_MINUTE = int(os.getenv('DAILY_PROMPT_MINUTE', 0))

# Daily rotating questions for variety
DAILY_QUESTIONS = [
    "🌟 **Daily Check-in**\n\nWhat did you accomplish today?",
    "💪 **Daily Check-in**\n\nWhat challenges did you overcome today?",
    "🧠 **Daily Check-in**\n\nWhat did you learn today?",
    "🤝 **Daily Check-in**\n\nWho did you help or collaborate with today?",
    "🎯 **Daily Check-in**\n\nWhat are you most proud of from today?",
    "⚡ **Daily Check-in**\n\nWhat progress did you make on your goals today?",
    "🔧 **Daily Check-in**\n\nWhat problem did you solve today?",
]

# Monthly comprehensive questions
MONTHLY_QUESTIONS = """🎉 **Monthly Review Time!**

Please share your reflections for this past month:

1. **Projects & Deliverables**: What projects did you complete or make significant progress on?

2. **Skills & Growth**: What new skills did you learn or existing skills did you improve?

3. **Impact & Achievements**: What measurable impact did you have? (metrics, outcomes, recognitions)

4. **Collaboration & Leadership**: Who did you work with? Did you mentor anyone or lead initiatives?

5. **Challenges & Learning**: What obstacles did you face and how did you overcome them?

6. **Next Month**: What are you looking forward to or planning to focus on?

Take your time - this will help create your monthly summary! 📝
"""

# Validation
def validate_config():
    """Validate that all required configuration is present."""
    required = {
        'DISCORD_TOKEN': DISCORD_TOKEN,
        'DISCORD_USER_ID': DISCORD_USER_ID,
        'GITHUB_TOKEN': GITHUB_TOKEN,
        'GITHUB_REPO': GITHUB_REPO,
        'GEMINI_API_KEY': GEMINI_API_KEY,
    }
    
    missing = [key for key, value in required.items() if not value]
    
    if missing:
        raise ValueError(f"Missing required configuration: {', '.join(missing)}")
    
    if DISCORD_USER_ID == 0:
        raise ValueError("DISCORD_USER_ID must be set to a valid user ID")
    
    return True
