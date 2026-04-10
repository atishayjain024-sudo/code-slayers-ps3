"""
Agent 2 — Duplicate File Detection Service
Finds duplicate files by comparing MD5 hashes.
"""

import os
from collections import defaultdict
from services.scanner import compute_file_hash, get_file_info


def find_duplicates(path: str, recursive: bool = True, min_size: int = 1) -> list:
    """Find duplicate files in a directory. Returns groups of duplicates."""
    size_groups = defaultdict(list)
    try:
        if recursive:
            for dirpath, _, filenames in os.walk(path):
                for fname in filenames:
                    fpath = os.path.join(dirpath, fname)
                    try:
                        fsize = os.path.getsize(fpath)
                        if fsize >= min_size:
                            size_groups[fsize].append(fpath)
                    except (PermissionError, OSError):
                        continue
        else:
            for entry in os.scandir(path):
                if entry.is_file():
                    try:
                        fsize = entry.stat().st_size
                        if fsize >= min_size:
                            size_groups[fsize].append(entry.path)
                    except (PermissionError, OSError):
                        continue
    except (PermissionError, OSError):
        pass

    duplicate_groups = []
    for size, files in size_groups.items():
        if len(files) < 2:
            continue
        hash_groups = defaultdict(list)
        for fpath in files:
            file_hash = compute_file_hash(fpath)
            if file_hash:
                hash_groups[file_hash].append(fpath)
        for file_hash, group_files in hash_groups.items():
            if len(group_files) >= 2:
                duplicate_groups.append({
                    "hash": file_hash,
                    "size": size,
                    "count": len(group_files),
                    "wasted_space": size * (len(group_files) - 1),
                    "files": [get_file_info(f) for f in group_files],
                })

    duplicate_groups.sort(key=lambda g: g["wasted_space"], reverse=True)
    return duplicate_groups


def get_duplicate_stats(groups: list) -> dict:
    """Get summary statistics for duplicate scan results."""
    return {
        "groups": len(groups),
        "duplicate_files": sum(g["count"] - 1 for g in groups),
        "wasted_space": sum(g["wasted_space"] for g in groups),
    }
