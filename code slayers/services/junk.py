"""
Agent 2 — Junk File Detection Service
Identifies files that haven't been accessed/modified in a long time.
"""

import os
import time
from pathlib import Path
from services.scanner import get_file_info

JUNK_EXTENSIONS = {
    ".tmp", ".temp", ".bak", ".old", ".log", ".cache",
    ".thumbs", ".ds_store", ".crdownload", ".part",
    "._", ".swp", ".swo", ".pyc", ".pyo",
}


def find_junk_files(path: str, days_threshold: int = 90, recursive: bool = True) -> list:
    """Find junk files based on access time, temp extensions, and zero-byte check."""
    junk_files = []
    cutoff_time = time.time() - (days_threshold * 86400)
    try:
        if recursive:
            for dirpath, _, filenames in os.walk(path):
                for fname in filenames:
                    fpath = os.path.join(dirpath, fname)
                    result = _check_junk(fpath, fname, cutoff_time, days_threshold)
                    if result:
                        junk_files.append(result)
        else:
            for entry in os.scandir(path):
                if entry.is_file():
                    result = _check_junk(entry.path, entry.name, cutoff_time, days_threshold)
                    if result:
                        junk_files.append(result)
    except (PermissionError, OSError):
        pass
    junk_files.sort(key=lambda f: f.get("size", 0), reverse=True)
    return junk_files


def _check_junk(fpath, fname, cutoff_time, days_threshold):
    try:
        st = os.stat(fpath)
        ext = Path(fname).suffix.lower()
        reasons = []
        if st.st_atime < cutoff_time:
            reasons.append(f"Not accessed in {int((time.time() - st.st_atime) / 86400)} days")
        if ext in JUNK_EXTENSIONS:
            reasons.append(f"Junk extension ({ext})")
        if fname.startswith("~"):
            reasons.append("Temporary file")
        if st.st_size == 0:
            reasons.append("Empty file (0 bytes)")
        if reasons:
            info = get_file_info(fpath)
            info["reasons"] = reasons
            cat = "stale"
            for r in reasons:
                if "extension" in r or "Temporary" in r:
                    cat = "temp"; break
                if "Empty" in r:
                    cat = "empty"; break
            info["category"] = cat
            return info
    except (PermissionError, OSError):
        pass
    return None


def get_junk_stats(junk_files: list) -> dict:
    total = len(junk_files)
    total_size = sum(f.get("size", 0) for f in junk_files)
    by_category = {}
    for f in junk_files:
        cat = f.get("category", "other")
        if cat not in by_category:
            by_category[cat] = {"count": 0, "size": 0}
        by_category[cat]["count"] += 1
        by_category[cat]["size"] += f.get("size", 0)
    return {"total_files": total, "total_size": total_size, "by_category": by_category}
