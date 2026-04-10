"""
Agent 2 — File Organizer Service
Renames and categorizes files by type, date, or last usage.
"""

import os
import shutil
import time
from datetime import datetime
from pathlib import Path

FILE_CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff", ".tif"},
    "Documents": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".rtf", ".odt", ".csv"},
    "Videos": {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Code": {".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".h", ".cs", ".go", ".rs", ".ts", ".jsx", ".tsx"},
    "Executables": {".exe", ".msi", ".bat", ".cmd", ".ps1", ".sh"},
    "Data": {".json", ".xml", ".yaml", ".yml", ".sql", ".db", ".sqlite"},
}


def _get_category(ext):
    for category, extensions in FILE_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Other"


def organize_by_type(path: str, dry_run: bool = True) -> list:
    """Organize files into category folders."""
    actions = []
    try:
        for entry in os.scandir(path):
            if not entry.is_file():
                continue
            ext = Path(entry.name).suffix.lower()
            category = _get_category(ext)
            if category:
                dest_dir = os.path.join(path, category)
                dest_path = os.path.join(dest_dir, entry.name)
                action = {"file": entry.name, "source": entry.path, "destination": dest_path, "category": category, "action": "move"}
                if not dry_run:
                    os.makedirs(dest_dir, exist_ok=True)
                    if not os.path.exists(dest_path):
                        shutil.move(entry.path, dest_path)
                        action["status"] = "completed"
                    else:
                        action["status"] = "skipped"
                        action["reason"] = "File already exists in destination"
                else:
                    action["status"] = "preview"
                actions.append(action)
    except (PermissionError, OSError) as e:
        actions.append({"error": str(e)})
    return actions


def organize_by_date(path: str, date_format: str = "%Y-%m", dry_run: bool = True) -> list:
    """Organize files into date-based folders."""
    actions = []
    try:
        for entry in os.scandir(path):
            if not entry.is_file():
                continue
            try:
                st = entry.stat()
                date_str = datetime.fromtimestamp(st.st_mtime).strftime(date_format)
                dest_dir = os.path.join(path, date_str)
                dest_path = os.path.join(dest_dir, entry.name)
                action = {"file": entry.name, "source": entry.path, "destination": dest_path, "category": date_str, "action": "move"}
                if not dry_run:
                    os.makedirs(dest_dir, exist_ok=True)
                    if not os.path.exists(dest_path):
                        shutil.move(entry.path, dest_path)
                        action["status"] = "completed"
                    else:
                        action["status"] = "skipped"
                else:
                    action["status"] = "preview"
                actions.append(action)
            except (PermissionError, OSError):
                continue
    except (PermissionError, OSError) as e:
        actions.append({"error": str(e)})
    return actions


def organize_by_usage(path: str, dry_run: bool = True) -> list:
    """Categorize files by last access time: Recent, Active, Inactive, Archive."""
    actions = []
    now = time.time()
    try:
        for entry in os.scandir(path):
            if not entry.is_file():
                continue
            try:
                st = entry.stat()
                days_ago = (now - st.st_atime) / 86400
                category = "Recent" if days_ago < 7 else "Active" if days_ago < 30 else "Inactive" if days_ago < 90 else "Archive"
                dest_dir = os.path.join(path, category)
                dest_path = os.path.join(dest_dir, entry.name)
                action = {"file": entry.name, "source": entry.path, "destination": dest_path, "category": category, "days_since_access": int(days_ago), "action": "move"}
                if not dry_run:
                    os.makedirs(dest_dir, exist_ok=True)
                    if not os.path.exists(dest_path):
                        shutil.move(entry.path, dest_path)
                        action["status"] = "completed"
                    else:
                        action["status"] = "skipped"
                else:
                    action["status"] = "preview"
                actions.append(action)
            except (PermissionError, OSError):
                continue
    except (PermissionError, OSError) as e:
        actions.append({"error": str(e)})
    return actions


def rename_files(files: list, pattern: str = "{name}_{date}", dry_run: bool = True) -> list:
    """Rename files using a pattern. Tokens: {name}, {ext}, {date}, {index}, {size}."""
    actions = []
    for i, filepath in enumerate(files):
        if not os.path.exists(filepath):
            continue
        try:
            st = os.stat(filepath)
            p = Path(filepath)
            ext = p.suffix
            date_str = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d")
            new_name = pattern.replace("{name}", p.stem).replace("{ext}", ext).replace("{date}", date_str).replace("{index}", str(i + 1).zfill(3)).replace("{size}", str(st.st_size))
            if not new_name.endswith(ext):
                new_name += ext
            new_path = os.path.join(p.parent, new_name)
            action = {"original_name": p.name, "new_name": new_name, "source": filepath, "destination": new_path, "action": "rename"}
            if not dry_run:
                if not os.path.exists(new_path):
                    os.rename(filepath, new_path)
                    action["status"] = "completed"
                else:
                    action["status"] = "skipped"
                    action["reason"] = "Target name already exists"
            else:
                action["status"] = "preview"
            actions.append(action)
        except (PermissionError, OSError) as e:
            actions.append({"original_name": os.path.basename(filepath), "source": filepath, "action": "rename", "status": "error", "reason": str(e)})
    return actions
