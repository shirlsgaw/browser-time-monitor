# Browser Time Monitor - Installation Guide

## Overview
Monitors Chrome and Safari usage on macOS, enforcing daily time limits.

## Installation Steps

### 1. Copy files to system directories

```bash
# Create application directory
sudo mkdir -p "/Library/Application Support/BrowserTimeMonitor"

# Copy the monitor script
sudo cp monitor.py "/Library/Application Support/BrowserTimeMonitor/monitor.py"

# Make it executable
sudo chmod +x "/Library/Application Support/BrowserTimeMonitor/monitor.py"

# Copy the LaunchDaemon
sudo cp com.browsertimemonitor.plist /Library/LaunchDaemons/

# Set correct permissions
sudo chown root:wheel /Library/LaunchDaemons/com.browsertimemonitor.plist
sudo chmod 644 /Library/LaunchDaemons/com.browsertimemonitor.plist
```

### 1.5. Configure log rotation

```bash
# Copy the newsyslog config for automatic log rotation
sudo cp browsertimemonitor.newsyslog.conf /etc/newsyslog.d/

# Set correct permissions
sudo chmod 644 /etc/newsyslog.d/browsertimemonitor.newsyslog.conf
```

This configures automatic log rotation:
- Rotates logs daily at midnight
- Keeps 7 days of history
- Compresses old logs to save space

### 2. Load and start the service

```bash
# Load the LaunchDaemon
sudo launchctl load /Library/LaunchDaemons/com.browsertimemonitor.plist

# Verify it's running
sudo launchctl list | grep browsertimemonitor
```

## Configuration

The config file is automatically created at:
`/Library/Application Support/BrowserTimeMonitor/config.json`

Default settings:
```json
{
  "chrome_daily_limit_minutes": 90,
  "safari_daily_limit_minutes": 2,
  "check_interval_seconds": 15,
  "data_file": "/Library/Application Support/BrowserTimeMonitor/usage.json",
  "log_file": "/Library/Logs/BrowserTimeMonitor.log"
}
```

To change limits:
```bash
sudo nano "/Library/Application Support/BrowserTimeMonitor/config.json"
# Then restart: sudo launchctl unload /Library/LaunchDaemons/com.browsertimemonitor.plist
#               sudo launchctl load /Library/LaunchDaemons/com.browsertimemonitor.plist
```

## Parent Commands

### Check current usage
```bash
sudo cat "/Library/Application Support/BrowserTimeMonitor/usage.json"
```

Example output:
```json
{
  "date": "2025-11-13",
  "chrome_seconds": 3420,
  "safari_seconds": 15,
  "bonus_minutes": 0
}
```

### Add bonus time (for homework)
```bash
# Add 30 minutes
sudo nano "/Library/Application Support/BrowserTimeMonitor/usage.json"
# Change "bonus_minutes": 0 to "bonus_minutes": 30
```

### Reset daily counter (emergency override)
```bash
sudo rm "/Library/Application Support/BrowserTimeMonitor/usage.json"
# File will be recreated automatically
```

### View logs
```bash
# Main log
sudo tail -f /Library/Logs/BrowserTimeMonitor.log

# System output
sudo tail -f /Library/Logs/BrowserTimeMonitor.stdout.log

# Errors
sudo tail -f /Library/Logs/BrowserTimeMonitor.stderr.log
```

## Uninstallation

```bash
# Stop and unload the service
sudo launchctl unload /Library/LaunchDaemons/com.browsertimemonitor.plist

# Remove files
sudo rm /Library/LaunchDaemons/com.browsertimemonitor.plist
sudo rm -rf "/Library/Application Support/BrowserTimeMonitor"
sudo rm /Library/Logs/BrowserTimeMonitor.*
```

## Troubleshooting

### Service not running
```bash
# Check if loaded
sudo launchctl list | grep browsertimemonitor

# Check for errors
sudo tail -30 /Library/Logs/BrowserTimeMonitor.stderr.log
```

### Chrome/Safari not being killed
```bash
# Verify Python3 is available
which python3

# Check if monitor can see processes
pgrep -i Chrome
pgrep -i Safari

# Check permissions
ls -l "/Library/Application Support/BrowserTimeMonitor/monitor.py"
```

### Restarting the service
```bash
sudo launchctl unload /Library/LaunchDaemons/com.browsertimemonitor.plist
sudo launchctl load /Library/LaunchDaemons/com.browsertimemonitor.plist
```

## How It Works

1. **LaunchDaemon** runs the Python script as root at system startup
2. **Monitor checks every 15 seconds** if Chrome or Safari are running
3. **Tracks cumulative time** in `/Library/Application Support/BrowserTimeMonitor/usage.json`
4. **Enforces limits** by killing the browser process when exceeded
5. **Resets daily** at midnight automatically
6. **Bonus minutes** apply only to Chrome (for homework overrides)

## Security Notes

- Runs as root (necessary to kill processes owned by your daughter)
- Your daughter cannot disable it without admin password
- She cannot modify the config or data files without admin access
- Logs all activity for your review


