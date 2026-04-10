"""
Agent 2 — Activity Log Routes
"""

from flask import Blueprint, request, jsonify
from services import logger

logs_bp = Blueprint("logs", __name__)


@logs_bp.route("/api/logs", methods=["GET"])
def get_logs():
    limit = request.args.get("limit", 100, type=int)
    action_filter = request.args.get("action", None)
    logs = logger.get_logs(limit=limit, action_filter=action_filter)
    return jsonify({"logs": logs, "count": len(logs)})


@logs_bp.route("/api/logs", methods=["DELETE"])
def clear_logs():
    logger.clear_logs()
    logger.log_activity("clear_logs", "All activity logs cleared")
    return jsonify({"message": "Logs cleared"})
