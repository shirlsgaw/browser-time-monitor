# Browser Time Monitor for macOS

Simple, effective time-limiting system for Chrome and Safari on a single Mac.

## Features

- ✅ **Chrome**: Configurable daily limit (default: 90 minutes)
- ✅ **Safari**: Near-zero usage (default: 2 minutes, effectively blocking it)
- ✅ **Automatic daily reset** at midnight
- ✅ **Parent override**: Add bonus minutes for homework
- ✅ **Tamper-resistant**: Runs as root, requires admin password to modify
- ✅ **Comprehensive logging**: Track all browser usage

## Quick Start

See `INSTALLATION.md` for detailed setup instructions.

## Files

- `monitor.py` - Main Python monitoring script with type hints
- `com.browsertimemonitor.plist` - macOS LaunchDaemon configuration
- `INSTALLATION.md` - Complete installation and usage guide

## Default Configuration

- **Chrome**: 90 minutes/day
- **Safari**: 2 minutes/day (essentially blocked)
- **Check interval**: 15 seconds
- **Bonus time**: Can be added by parent for homework

## Parent Quick Reference

```bash
# Check usage
sudo cat "/Library/Application Support/BrowserTimeMonitor/usage.json"

# Add 30 bonus minutes (Chrome only)
# Edit: "bonus_minutes": 30

# Reset today's counter
sudo rm "/Library/Application Support/BrowserTimeMonitor/usage.json"

# View live logs
sudo tail -f /Library/Logs/BrowserTimeMonitor.log
```

## Requirements

- macOS 10.14 or later
- Python 3 (pre-installed on macOS)
- Admin/sudo access for installation

## How It Works

The monitor runs continuously as a system service, checking every 15 seconds whether Chrome or Safari are running. It tracks cumulative usage time and forcibly quits the browser when the daily limit is reached. The counter resets automatically at midnight.

## License

Free to use and modify for personal use.

