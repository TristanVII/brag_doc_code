# Brag Document Bot - Debug Mode

Debug mode has been implemented with the following features:

## Usage

```bash
# Run in debug mode
python bot.py --debug

# Run in production mode (normal)
python bot.py
```

## Debug Mode Features

### 1. Local Storage (No GitHub)
- All entries are saved to `fake_github/` folder instead of pushing to GitHub
- Directory structure mirrors GitHub structure:
  - `fake_github/daily/{year}/{date}.json` - Daily entries
  - `fake_github/monthly/{year}/{month}-{name}-reflection.json` - Monthly reflections
  - `fake_github/summaries/{year}/{month}-{name}.md` - Monthly summaries

### 2. Manual Triggering (No Scheduler)
- **No cron-based scheduling** - prompts are sent immediately when you send any message
- Alternates between daily and monthly prompts:
  - First message: Sends daily prompt
  - Second message (after responding): Sends monthly prompt
  - Third message (after responding): Sends daily prompt again
  - And so on...

### 3. Debug Logging
- All debug operations are prefixed with `[DEBUG]` in logs
- Prompts are prefixed with `[DEBUG MODE]` when sent

## Testing Workflow

1. Start bot in debug mode: `python bot.py --debug`
2. Send any message to the bot to receive a daily prompt
3. Respond to the daily prompt (your response is processed and saved to `fake_github/daily/`)
4. Send another message to receive a monthly prompt
5. Respond to the monthly prompt (your response is processed, summary generated, saved to `fake_github/`)
6. Check `fake_github/` folder to see your saved entries

## Files Created

- `local_github_service.py` - Saves entries locally
- `debug_scheduler.py` - Triggers prompts on any input
- `github_service_factory.py` - Factory for GitHub service
- `scheduler_factory.py` - Factory for scheduler
