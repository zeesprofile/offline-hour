"""Public landing and health-check routes for Offline Hour."""

from flask import Blueprint, jsonify, render_template

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def landing():
    """Render the public Offline Hour landing page."""
    return render_template("index.html")


@main_bp.get("/health")
def health_check():
    """Lightweight JSON health check endpoint for verifying server status."""
    return jsonify({"status": "ok", "app": "offline-hour"})
