"""
Agent 1 — Storage Service
Provides system drive listing and disk usage statistics.
"""

import os
import platform
import psutil


def get_system_drives() -> list:
    """List all available drives on the system with usage stats."""
    drives = []
    partitions = psutil.disk_partitions(all=False)
    for p in partitions:
        try:
            usage = psutil.disk_usage(p.mountpoint)
            drives.append({
                "drive": p.mountpoint.replace("\\", "/"),
                "label": p.device,
                "fstype": p.fstype,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": usage.percent,
            })
        except (PermissionError, OSError):
            drives.append({
                "drive": p.mountpoint.replace("\\", "/"),
                "label": p.device, "fstype": p.fstype,
                "total": 0, "used": 0, "free": 0, "percent": 0,
                "error": "Access denied",
            })
    return drives


def get_disk_usage(path: str) -> dict:
    """Get disk usage for a specific path."""
    try:
        usage = psutil.disk_usage(path)
        return {"path": path, "total": usage.total, "used": usage.used, "free": usage.free, "percent": usage.percent}
    except (PermissionError, OSError, FileNotFoundError):
        return {"path": path, "total": 0, "used": 0, "free": 0, "percent": 0, "error": "Cannot access path"}


def get_folder_size(path: str) -> dict:
    """Calculate total size of a folder and file counts."""
    total_size = 0
    file_count = 0
    dir_count = 0
    errors = 0
    try:
        for dirpath, dirnames, filenames in os.walk(path):
            dir_count += len(dirnames)
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    total_size += os.path.getsize(fp)
                    file_count += 1
                except (PermissionError, OSError):
                    errors += 1
    except (PermissionError, OSError):
        pass
    return {"path": path, "size": total_size, "file_count": file_count, "dir_count": dir_count, "errors": errors}


def get_system_overview() -> dict:
    """Get overall system storage overview."""
    drives = get_system_drives()
    total_storage = sum(d["total"] for d in drives)
    total_used = sum(d["used"] for d in drives)
    total_free = sum(d["free"] for d in drives)
    mem = psutil.virtual_memory()
    return {
        "drives": drives,
        "total_storage": total_storage,
        "total_used": total_used,
        "total_free": total_free,
        "overall_percent": round((total_used / total_storage * 100), 1) if total_storage > 0 else 0,
        "memory": {"total": mem.total, "used": mem.used, "free": mem.available, "percent": mem.percent},
        "platform": platform.system(),
        "hostname": platform.node(),
    }
