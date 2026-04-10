"""
Agent 2 — Trash Manager Service
Soft-deletes files (moves to managed trash) and supports restore.
"""

import json
import os
import shutil
import uuid
from datetime import datetime

DATA_DIR = os.path.join(os.path.expanduser("~"), ".declutter-agent")
TRASH_DIR = os.path.join(DATA_DIR, "trash")
TRASH_META = os.path.join(DATA_DIR, "trash_metadata.json")


def _ensure_dirs():
    os.makedirs(TRASH_DIR, exist_ok=True)
    if not os.path.exists(TRASH_META):
        with open(TRASH_META, "w", encoding="utf-8") as f:
            json.dump([], f)


def _read_meta():
    try:
        with open(TRASH_META, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def _write_meta(meta):
    with open(TRASH_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


def soft_delete(file_paths: list) -> dict:
    """Move files to managed trash directory with metadata for restore."""
    _ensure_dirs()
    deleted = []
    errors = []
    for fpath in file_paths:
        if not os.path.exists(fpath):
            errors.append({"path": fpath, "error": "File not found"})
            continue
        try:
            trash_id = str(uuid.uuid4())[:8]
            fname = os.path.basename(fpath)
            trash_name = f"{trash_id}_{fname}"
            trash_path = os.path.join(TRASH_DIR, trash_name)
            shutil.move(fpath, trash_path)
            entry = {
                "id": trash_id, "original_name": fname, "original_path": fpath,
                "trash_path": trash_path, "trash_name": trash_name,
                "size": os.path.getsize(trash_path),
                "deleted_at": datetime.now().isoformat(),
                "is_dir": os.path.isdir(trash_path),
            }
            meta = _read_meta()
            meta.insert(0, entry)
            _write_meta(meta)
            deleted.append(entry)
        except (PermissionError, OSError, shutil.Error) as e:
            errors.append({"path": fpath, "error": str(e)})
    return {"deleted": deleted, "deleted_count": len(deleted), "error_count": len(errors), "errors": errors}


def list_trash() -> list:
    """List all files in managed trash."""
    _ensure_dirs()
    meta = _read_meta()
    valid = [e for e in meta if os.path.exists(e["trash_path"])]
    if len(valid) != len(meta):
        _write_meta(valid)
    return valid


def restore_files(trash_ids: list) -> dict:
    """Restore files from trash to their original locations."""
    _ensure_dirs()
    meta = _read_meta()
    restored = []
    errors = []
    for tid in trash_ids:
        entry = next((e for e in meta if e["id"] == tid), None)
        if not entry:
            errors.append({"id": tid, "error": "Not found in trash"})
            continue
        try:
            original_dir = os.path.dirname(entry["original_path"])
            os.makedirs(original_dir, exist_ok=True)
            dest = entry["original_path"]
            if os.path.exists(dest):
                base, ext = os.path.splitext(dest)
                dest = f"{base}_restored{ext}"
            shutil.move(entry["trash_path"], dest)
            entry["restored_to"] = dest
            entry["restored_at"] = datetime.now().isoformat()
            restored.append(entry)
            meta = [e for e in meta if e["id"] != tid]
            _write_meta(meta)
        except (PermissionError, OSError, shutil.Error) as e:
            errors.append({"id": tid, "error": str(e)})
    return {"restored": restored, "restored_count": len(restored), "error_count": len(errors), "errors": errors}


def permanent_delete(trash_ids: list) -> dict:
    """Permanently delete files from trash."""
    _ensure_dirs()
    meta = _read_meta()
    deleted = []
    errors = []
    for tid in trash_ids:
        entry = next((e for e in meta if e["id"] == tid), None)
        if not entry:
            errors.append({"id": tid, "error": "Not found in trash"})
            continue
        try:
            if os.path.isdir(entry["trash_path"]):
                shutil.rmtree(entry["trash_path"])
            else:
                os.remove(entry["trash_path"])
            deleted.append(entry)
            meta = [e for e in meta if e["id"] != tid]
            _write_meta(meta)
        except (PermissionError, OSError) as e:
            errors.append({"id": tid, "error": str(e)})
    return {"deleted": deleted, "deleted_count": len(deleted), "error_count": len(errors), "errors": errors}


def get_trash_stats() -> dict:
    items = list_trash()
    return {"total_items": len(items), "total_size": sum(e.get("size", 0) for e in items)}
