"""Dashboard page route."""

from flask import Blueprint, render_template

from app.security import login_required

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/dashboard")
@login_required
def index():
    """Render the student dashboard page (login required)."""
    return render_template("dashboard.html")