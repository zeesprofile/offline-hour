"""Dashboard page route."""

from datetime import date

from flask import Blueprint, g, render_template

from app.security import login_required
from app.services.dashboard_service import build_dashboard

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/dashboard")
@login_required
def index():
    """Render the dashboard with the logged-in user's real data."""
    dash = build_dashboard(g.user, date.today())
    return render_template("dashboard.html", dash=dash)