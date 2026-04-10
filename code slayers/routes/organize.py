"""
Agent 2 — File Organization Routes
"""

from flask import Blueprint, request, jsonify
from services import organizer
from services.logger import log_activity

organize_bp = Blueprint("organize", __name__)


@organize_bp.route("/api/organize", methods=["POST"])
def organize_files():
    data = request.get_json() or {}
    path = data.get("path", "")
    method = data.get("method", "type")
    dry_run = data.get("dry_run", True)
    if not path:
        return jsonify({"error": "Path required"}), 400
    if method == "type":
        actions = organizer.organize_by_type(path, dry_run=dry_run)
    elif method == "date":
        actions = organizer.organize_by_date(path, dry_run=dry_run)
    elif method == "usage":
        actions = organizer.organize_by_usage(path, dry_run=dry_run)
    else:
        return jsonify({"error": f"Unknown method: {method}"}), 400
    completed = [a for a in actions if a.get("status") == "completed"]
    if not dry_run and completed:
        log_activity("organize_files", f"Organized {len(completed)} files in '{path}' by {method}",
                     affected_files=[a.get("source", "") for a in completed])
    return jsonify({"path": path, "method": method, "dry_run": dry_run,
                    "mode": "preview" if dry_run else "executed",
                    "actions": actions, "total": len(actions), "completed": len(completed)})


@organize_bp.route("/api/rename", methods=["POST"])
def rename_files():
    data = request.get_json() or {}
    files = data.get("files", [])
    pattern = data.get("pattern", "{name}_{date}")
    dry_run = data.get("dry_run", True)
    if not files:
        return jsonify({"error": "Files list required"}), 400
    actions = organizer.rename_files(files, pattern=pattern, dry_run=dry_run)
    completed = [a for a in actions if a.get("status") == "completed"]
    if not dry_run and completed:
        log_activity("rename_files", f"Renamed {len(completed)} files with pattern '{pattern}'",
                     affected_files=[a.get("source", "") for a in completed])
    return jsonify({"pattern": pattern, "dry_run": dry_run, "actions": actions,
                    "total": len(actions), "completed": len(completed)})
