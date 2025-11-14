#!/usr/bin/env python3
import json
import logging
import subprocess
import time
from datetime import date
from pathlib import Path
from typing import List, TypedDict


# CONFIGURATION - Edit these values if needed
CHROME_DAILY_LIMIT_MINUTES = 90
SAFARI_DAILY_LIMIT_MINUTES = 2
CHECK_INTERVAL_SECONDS = 15

DATA_FILE = Path("/Library/Application Support/BrowserTimeMonitor/usage.json")
LOG_FILE = Path("/Library/Logs/BrowserTimeMonitor.log")


class UsageData(TypedDict):
    date: str
    chrome_seconds: int
    safari_seconds: int
    bonus_minutes: int


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler()
        ]
    )


def load_usage_data() -> UsageData:
    today = date.today().isoformat()
    
    if DATA_FILE.exists():
        with open(DATA_FILE) as f:
            data: UsageData = json.load(f)
        
        if data["date"] != today:
            logging.info(f"New day detected. Resetting counters. Previous: {data['date']}")
            data = {
                "date": today,
                "chrome_seconds": 0,
                "safari_seconds": 0,
                "bonus_minutes": 0
            }
            save_usage_data(data)
        
        return data
    
    data: UsageData = {
        "date": today,
        "chrome_seconds": 0,
        "safari_seconds": 0,
        "bonus_minutes": 0
    }
    
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    save_usage_data(data)
    return data


def save_usage_data(data: UsageData) -> None:
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)


def get_running_pids(process_name: str) -> List[int]:
    try:
        result = subprocess.run(
            ["pgrep", "-i", process_name],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            return [int(pid) for pid in result.stdout.strip().split('\n') if pid]
        return []
    except Exception as e:
        logging.error(f"Error getting PIDs for {process_name}: {e}")
        return []


def kill_process(pid: int, process_name: str) -> bool:
    try:
        subprocess.run(["kill", "-9", str(pid)], check=True)
        logging.info(f"Killed {process_name} (PID: {pid})")
        return True
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to kill {process_name} (PID: {pid}): {e}")
        return False


def check_and_enforce(
    process_name: str,
    usage_seconds: int,
    limit_minutes: int,
    bonus_minutes: int,
    check_interval: int
) -> int:
    pids = get_running_pids(process_name)
    
    if not pids:
        return 0
    
    total_limit_seconds = (limit_minutes + bonus_minutes) * 60
    
    if usage_seconds >= total_limit_seconds:
        logging.warning(
            f"{process_name} limit exceeded ({usage_seconds}s / {total_limit_seconds}s). "
            f"Terminating {len(pids)} process(es)."
        )
        for pid in pids:
            kill_process(pid, process_name)
        return 0
    
    logging.info(
        f"{process_name} running: {len(pids)} process(es). "
        f"Usage: {usage_seconds}s / {total_limit_seconds}s"
    )
    return check_interval


def main() -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    setup_logging()
    
    logging.info("Browser Time Monitor started")
    logging.info(f"Chrome limit: {CHROME_DAILY_LIMIT_MINUTES} minutes")
    logging.info(f"Safari limit: {SAFARI_DAILY_LIMIT_MINUTES} minutes")
    
    while True:
        try:
            data = load_usage_data()
            
            chrome_added = check_and_enforce(
                "Chrome",
                data["chrome_seconds"],
                CHROME_DAILY_LIMIT_MINUTES,
                data["bonus_minutes"],
                CHECK_INTERVAL_SECONDS
            )
            
            safari_added = check_and_enforce(
                "Safari",
                data["safari_seconds"],
                SAFARI_DAILY_LIMIT_MINUTES,
                0,
                CHECK_INTERVAL_SECONDS
            )
            
            if chrome_added > 0 or safari_added > 0:
                data["chrome_seconds"] += chrome_added
                data["safari_seconds"] += safari_added
                save_usage_data(data)
            
            time.sleep(CHECK_INTERVAL_SECONDS)
            
        except KeyboardInterrupt:
            logging.info("Monitor stopped by user")
            break
        except Exception as e:
            logging.error(f"Unexpected error: {e}")
            time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()

