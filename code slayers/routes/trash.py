"""
Agent 2 — Trash & Restore Routes
"""

from flask import Blueprint, request, jsonify
from services import trash
from services.logger import log_activity

trash_bp = Blueprint("trash", __name__)


@trash_bp.route("/api/delete", methods=["POST"])
def delete_files():
    data = request.get_json() or {}
    files = data.get("files", [])
    if not files:
        return jsonify({"error": "Files list required"}), 400
    result = trash.soft_delete(files)
    if result["deleted_count"] > 0:
        log_activity("delete_files", f"Deleted {result['deleted_count']} files to trash", affected_files=files[:20])
    return jsonify(result)


@trash_bp.route("/api/trash", methods=["GET"])
def list_trash():
    items = trash.list_trash()
    stats = trash.get_trash_stats()
    return jsonify({"items": items, "stats": stats})


@trash_bp.route("/api/restore", methods=["POST"])
def restore_files():
    data = request.get_json() or {}
    ids = data.get("ids", [])
    if not ids:
        return jsonify({"error": "Trash IDs required"}), 400
    result = trash.restore_files(ids)
    if result["restored_count"] > 0:
        log_activity("restore_files", f"Restored {result['restored_count']} files from trash",
                     affected_files=[r.get("restored_to", "") for r in result["restored"]])
    return jsonify(result)


@trash_bp.route("/api/trash/permanent", methods=["POST"])
def permanent_delete():
    data = request.get_json() or {}
    ids = data.get("ids", [])
    if not ids:
        return jsonify({"error": "Trash IDs required"}), 400
    result = trash.permanent_delete(ids)
    if result["deleted_count"] > 0:
        log_activity("permanent_delete", f"Permanently deleted {result['deleted_count']} files")
    return jsonify(result)
