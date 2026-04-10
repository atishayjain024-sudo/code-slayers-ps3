"""
Digital Declutter Agent — Main Flask Application
Agent 4: Integration entry point that wires all routes together.
"""

import os
from flask import Flask, send_from_directory

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

from routes.files import files_bp
from routes.operations import operations_bp
from routes.organize import organize_bp
from routes.trash import trash_bp
from routes.logs import logs_bp

app.register_blueprint(files_bp)
app.register_blueprint(operations_bp)
app.register_blueprint(organize_bp)
app.register_blueprint(trash_bp)
app.register_blueprint(logs_bp)


@app.route("/")
def index():
    return send_from_directory("templates", "index.html")


@app.route("/health")
def health():
    return {"status": "ok", "app": "Digital Declutter Agent"}


@app.errorhandler(404)
def not_found(e):
    return {"error": "Not found"}, 404


@app.errorhandler(500)
def server_error(e):
    return {"error": "Internal server error"}, 500


if __name__ == "__main__":
    print()
    print("  ==========================================")
    print("     Digital Declutter Agent")
    print("     http://localhost:5000")
    print("  ==========================================")
    print()
    app.run(host="0.0.0.0", port=5000, debug=True)
