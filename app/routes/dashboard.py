"""Dashboard page route."""

from flask import Blueprint, render_template

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/dashboard")
def index():
    """Render the student dashboard page."""
    return render_template("dashboard.html")
