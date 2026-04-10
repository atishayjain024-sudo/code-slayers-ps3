"""
Agent 2 — Activity Logger Service
Maintains a JSON-based activity log of all operations performed.
"""

import json
import os
import time
import threading
from datetime import datetime

DATA_DIR = os.path.join(os.path.expanduser("~"), ".declutter-agent")
LOG_FILE = os.path.join(DATA_DIR, "logs.json")
_lock = threading.Lock()


def _ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)


def log_activity(action: str, details: str, status: str = "success", affected_files: list = None):
    """Log an activity to the log file."""
    _ensure_data_dir()
    entry = {
        "id": int(time.time() * 1000),
        "timestamp": datetime.now().isoformat(),
        "action": action,
        "details": details,
        "status": status,
        "affected_files": affected_files or [],
        "file_count": len(affected_files) if affected_files else 0,
    }
    with _lock:
        logs = _read_logs()
        logs.insert(0, entry)
        logs = logs[:1000]
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(logs, f, indent=2)
    return entry


def _read_logs():
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def get_logs(limit: int = 100, action_filter: str = None):
    """Get recent activity logs, optionally filtered by action type."""
    _ensure_data_dir()
    logs = _read_logs()
    if action_filter:
        logs = [l for l in logs if l.get("action") == action_filter]
    return logs[:limit]


def clear_logs():
    """Clear all activity logs."""
    _ensure_data_dir()
    with _lock:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)
    return True
