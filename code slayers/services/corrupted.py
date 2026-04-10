"""
Agent 2 — Corrupted File Detection Service
Identifies potentially corrupted files.
"""

import os
from pathlib import Path
from services.scanner import get_file_info

EXPECTED_MIN_SIZES = {
    ".jpg": 100, ".jpeg": 100, ".png": 100, ".gif": 100, ".bmp": 100,
    ".mp3": 1000, ".wav": 1000, ".flac": 1000,
    ".mp4": 1000, ".avi": 1000, ".mkv": 1000, ".mov": 1000,
    ".pdf": 100, ".doc": 100, ".docx": 100, ".xls": 100, ".xlsx": 100,
    ".zip": 22, ".rar": 20, ".7z": 32, ".gz": 20,
    ".exe": 100, ".dll": 100,
}

MAGIC_BYTES = {
    ".jpg": [b"\xff\xd8\xff"], ".jpeg": [b"\xff\xd8\xff"],
    ".png": [b"\x89PNG"], ".gif": [b"GIF87a", b"GIF89a"],
    ".pdf": [b"%PDF"], ".zip": [b"PK\x03\x04", b"PK\x05\x06"],
    ".rar": [b"Rar!"], ".7z": [b"7z\xbc\xaf"], ".gz": [b"\x1f\x8b"],
    ".bmp": [b"BM"], ".mp3": [b"ID3", b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"],
    ".exe": [b"MZ"], ".dll": [b"MZ"],
}


def find_corrupted_files(path: str, recursive: bool = True) -> list:
    """Find potentially corrupted files by checking signatures and sizes."""
    corrupted = []
    try:
        if recursive:
            for dirpath, _, filenames in os.walk(path):
                for fname in filenames:
                    fpath = os.path.join(dirpath, fname)
                    result = _check_corrupted(fpath, fname)
                    if result:
                        corrupted.append(result)
        else:
            for entry in os.scandir(path):
                if entry.is_file():
                    result = _check_corrupted(entry.path, entry.name)
                    if result:
                        corrupted.append(result)
    except (PermissionError, OSError):
        pass
    corrupted.sort(key=lambda f: f.get("size", 0), reverse=True)
    return corrupted


def _check_corrupted(fpath, fname):
    ext = Path(fname).suffix.lower()
    reasons = []
    try:
        fsize = os.path.getsize(fpath)
        if fsize == 0 and ext in EXPECTED_MIN_SIZES:
            reasons.append(f"Empty file with {ext} extension")
        if ext in EXPECTED_MIN_SIZES and 0 < fsize < EXPECTED_MIN_SIZES[ext]:
            reasons.append(f"File too small for {ext} type ({fsize} bytes)")
        if ext in MAGIC_BYTES and fsize > 0:
            try:
                with open(fpath, "rb") as f:
                    header = f.read(16)
                if not any(header.startswith(sig) for sig in MAGIC_BYTES[ext]):
                    reasons.append(f"File signature mismatch for {ext}")
            except (PermissionError, OSError):
                reasons.append("File cannot be read")
        if not os.access(fpath, os.R_OK):
            reasons.append("File is not readable")
    except (PermissionError, OSError):
        reasons.append("Cannot access file")
    if reasons:
        info = get_file_info(fpath)
        info["corruption_reasons"] = reasons
        info["severity"] = "high" if len(reasons) > 1 else "medium"
        return info
    return None


def get_corrupted_stats(corrupted: list) -> dict:
    total = len(corrupted)
    total_size = sum(f.get("size", 0) for f in corrupted)
    high = sum(1 for f in corrupted if f.get("severity") == "high")
    return {"total_files": total, "total_size": total_size, "high_severity": high, "medium_severity": total - high}
