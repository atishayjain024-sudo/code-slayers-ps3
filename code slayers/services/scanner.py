"""
Agent 1 — File Scanner Service
Scans directories, builds file trees, and extracts file metadata.
"""

import os
import hashlib
from datetime import datetime
from pathlib import Path


def get_file_info(filepath: str) -> dict:
    """Get detailed metadata for a single file."""
    try:
        st = os.stat(filepath)
        return {
            "name": os.path.basename(filepath),
            "path": filepath,
            "size": st.st_size,
            "is_dir": os.path.isdir(filepath),
            "created": datetime.fromtimestamp(st.st_ctime).isoformat(),
            "modified": datetime.fromtimestamp(st.st_mtime).isoformat(),
            "accessed": datetime.fromtimestamp(st.st_atime).isoformat(),
            "extension": Path(filepath).suffix.lower(),
            "readable": os.access(filepath, os.R_OK),
            "writable": os.access(filepath, os.W_OK),
        }
    except (PermissionError, OSError, FileNotFoundError):
        return {
            "name": os.path.basename(filepath),
            "path": filepath,
            "size": 0,
            "is_dir": False,
            "error": "Access denied or file not found",
        }


def scan_directory(path: str, recursive: bool = False, max_depth: int = 3) -> list:
    """Scan a directory and return list of file info dicts."""
    results = []
    if not os.path.exists(path):
        return results
    try:
        if recursive:
            _scan_recursive(path, results, 0, max_depth)
        else:
            for entry in os.scandir(path):
                try:
                    info = get_file_info(entry.path)
                    results.append(info)
                except (PermissionError, OSError):
                    continue
    except (PermissionError, OSError):
        pass
    return results


def _scan_recursive(path: str, results: list, depth: int, max_depth: int):
    """Recursively scan directories."""
    if depth > max_depth:
        return
    try:
        for entry in os.scandir(path):
            try:
                info = get_file_info(entry.path)
                results.append(info)
                if entry.is_dir(follow_symlinks=False) and depth < max_depth:
                    _scan_recursive(entry.path, results, depth + 1, max_depth)
            except (PermissionError, OSError):
                continue
    except (PermissionError, OSError):
        pass


def list_directory(path: str) -> list:
    """List immediate children of a directory (files and folders)."""
    items = []
    if not os.path.exists(path) or not os.path.isdir(path):
        return items
    try:
        for entry in sorted(os.scandir(path), key=lambda e: (not e.is_dir(), e.name.lower())):
            try:
                st = entry.stat()
                items.append({
                    "name": entry.name,
                    "path": entry.path.replace("\\", "/"),
                    "is_dir": entry.is_dir(follow_symlinks=False),
                    "size": st.st_size if not entry.is_dir() else 0,
                    "modified": datetime.fromtimestamp(st.st_mtime).isoformat(),
                    "extension": Path(entry.name).suffix.lower() if not entry.is_dir() else "",
                })
            except (PermissionError, OSError):
                items.append({
                    "name": entry.name,
                    "path": entry.path.replace("\\", "/"),
                    "is_dir": entry.is_dir(follow_symlinks=False),
                    "size": 0, "modified": "", "extension": "",
                    "error": "Access denied",
                })
    except (PermissionError, OSError):
        pass
    return items


def compute_file_hash(filepath: str, algorithm: str = "md5") -> str:
    """Compute hash of a file for duplicate detection."""
    h = hashlib.new(algorithm)
    try:
        with open(filepath, "rb") as f:
            while True:
                chunk = f.read(8192)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()
    except (PermissionError, OSError, FileNotFoundError):
        return ""
