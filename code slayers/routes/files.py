"""
Agent 2 — File Browsing Routes
"""

from flask import Blueprint, request, jsonify
from services import scanner, storage

files_bp = Blueprint("files", __name__)


@files_bp.route("/api/drives", methods=["GET"])
def get_drives():
    return jsonify({"drives": storage.get_system_drives()})


@files_bp.route("/api/files", methods=["GET"])
def list_files():
    path = request.args.get("path", "")
    if not path:
        return jsonify({"error": "Path parameter required"}), 400
    path = path.replace("/", "\\") if "\\" not in path else path
    items = scanner.list_directory(path)
    return jsonify({"path": path, "items": items, "count": len(items)})


@files_bp.route("/api/storage", methods=["GET"])
def get_storage():
    path = request.args.get("path", "")
    if path:
        return jsonify(storage.get_disk_usage(path))
    return jsonify(storage.get_system_overview())


@files_bp.route("/api/folder-size", methods=["POST"])
def get_folder_size():
    data = request.get_json() or {}
    path = data.get("path", "")
    if not path:
        return jsonify({"error": "Path required"}), 400
    return jsonify(storage.get_folder_size(path))
