# Testing Guide

## Quick Test (Before Installation)

### 1. Create a test version with short limits

```bash
cd /home/workspace/browser-time-monitor

# Create test version with 1-minute limits
cp monitor.py monitor_test.py
```

Edit `monitor_test.py` and change:
```python
CHROME_DAILY_LIMIT_MINUTES = 1  # Was 90
SAFARI_DAILY_LIMIT_MINUTES = 1  # Was 2
CHECK_INTERVAL_SECONDS = 5      # Was 15 (faster for testing)

# Use test data file
DATA_FILE = Path("/tmp/browser_monitor_test.json")
LOG_FILE = Path("/tmp/browser_monitor_test.log")
```

### 2. Run the test script

```bash
# Run in foreground so you can see output
sudo python3 monitor_test.py
```

### 3. Test scenarios

**Test A: Detection**
- Open Chrome or Safari
- Watch terminal output - should log "Chrome running" or "Safari running" every 5 seconds
- Check `/tmp/browser_monitor_test.json` - seconds should increment
  ```bash
  cat /tmp/browser_monitor_test.json
  ```

**Test B: Enforcement**
- Keep Chrome open for 60+ seconds
- Browser should be forcibly killed when limit reached
- Log should show: "Chrome limit exceeded... Terminating process"

**Test C: Multiple processes**
- Open multiple Chrome windows
- All should be killed when limit reached

**Test D: Bonus time**
- After Chrome is killed, manually add bonus time:
  ```bash
  sudo nano /tmp/browser_monitor_test.json
  # Change "bonus_minutes": 0 to "bonus_minutes": 1
  ```
- Open Chrome again - should get another minute

**Test E: Daily reset**
- Manually change the date in the JSON file to yesterday:
  ```bash
  sudo nano /tmp/browser_monitor_test.json
  # Change "date": "2025-11-13" to "date": "2025-11-12"
  ```
- Script should detect new day and reset counters on next check

**Test F: Restart persistence**
- Stop script (Ctrl+C)
- Check current usage: `cat /tmp/browser_monitor_test.json`
- Restart script: `sudo python3 monitor_test.py`
- Verify it loads previous usage and continues from there

### 4. Stop testing

```bash
# Press Ctrl+C to stop
# Clean up test files
rm /tmp/browser_monitor_test.json /tmp/browser_monitor_test.log
```

## Full Integration Test (After Installation)

### 1. Install with test limits

Temporarily edit `monitor.py` to use short limits (5 minutes) before installation:
```python
CHROME_DAILY_LIMIT_MINUTES = 5
SAFARI_DAILY_LIMIT_MINUTES = 1
```

Then follow normal installation steps.

### 2. Verify service is running

```bash
# Check if loaded
sudo launchctl list | grep browsertimemonitor

# Check logs
tail -f /Library/Logs/BrowserTimeMonitor.log
```

### 3. Test enforcement

- Open Chrome for 5+ minutes
- Should be killed automatically
- Check logs for kill message

### 4. Return to production limits

Edit `/Library/Application Support/BrowserTimeMonitor/monitor.py`:
```python
CHROME_DAILY_LIMIT_MINUTES = 90
SAFARI_DAILY_LIMIT_MINUTES = 2
```

Restart service:
```bash
sudo launchctl unload /Library/LaunchDaemons/com.browsertimemonitor.plist
sudo launchctl load /Library/LaunchDaemons/com.browsertimemonitor.plist
```

## Common Issues

**Script can't kill processes**
- Must run as root: `sudo python3 monitor.py`
- Check if you have permission to kill the browser process

**Process detection not working**
- Verify process names: `ps aux | grep -i chrome`
- macOS might call it "Google Chrome Helper" - but `pgrep` should catch it

**File permission errors**
- `/Library/Application Support/` requires root to write
- Test version uses `/tmp/` to avoid this

**Browser reopens immediately**
- That's expected! The script only kills when limit is exceeded
- User can reopen, but it will be killed again immediately

