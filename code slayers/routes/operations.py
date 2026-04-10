"""
Agent 2 — Scan Operations Routes
"""

from flask import Blueprint, request, jsonify
from services import duplicates, junk, corrupted
from services.logger import log_activity

operations_bp = Blueprint("operations", __name__)


@operations_bp.route("/api/scan/duplicates", methods=["POST"])
def scan_duplicates():
    data = request.get_json() or {}
    path = data.get("path", "")
    recursive = data.get("recursive", True)
    if not path:
        return jsonify({"error": "Path required"}), 400
    groups = duplicates.find_duplicates(path, recursive=recursive)
    stats = duplicates.get_duplicate_stats(groups)
    log_activity("scan_duplicates", f"Scanned '{path}' - found {stats['groups']} groups, {stats['duplicate_files']} duplicates",
                 affected_files=[f["path"] for g in groups for f in g["files"]])
    return jsonify({"path": path, "groups": groups, "stats": stats})


@operations_bp.route("/api/scan/junk", methods=["POST"])
def scan_junk():
    data = request.get_json() or {}
    path = data.get("path", "")
    days = data.get("days_threshold", 90)
    recursive = data.get("recursive", True)
    if not path:
        return jsonify({"error": "Path required"}), 400
    files = junk.find_junk_files(path, days_threshold=days, recursive=recursive)
    stats = junk.get_junk_stats(files)
    log_activity("scan_junk", f"Scanned '{path}' - found {stats['total_files']} junk files",
                 affected_files=[f["path"] for f in files])
    return jsonify({"path": path, "files": files, "stats": stats})


@operations_bp.route("/api/scan/corrupted", methods=["POST"])
def scan_corrupted():
    data = request.get_json() or {}
    path = data.get("path", "")
    recursive = data.get("recursive", True)
    if not path:
        return jsonify({"error": "Path required"}), 400
    files = corrupted.find_corrupted_files(path, recursive=recursive)
    stats = corrupted.get_corrupted_stats(files)
    log_activity("scan_corrupted", f"Scanned '{path}' - found {stats['total_files']} corrupted files",
                 affected_files=[f["path"] for f in files])
    return jsonify({"path": path, "files": files, "stats": stats})
