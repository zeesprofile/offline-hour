"""Progress statistics page route."""

from flask import Blueprint, render_template

from app.security import login_required

stats_bp = Blueprint("stats", __name__)


@stats_bp.get("/stats")
@login_required
def index():
    """Render the progress statistics page (login required)."""
    return render_template("stats.html")