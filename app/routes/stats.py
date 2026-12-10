"""Progress Statistics and Streaks routes."""

from flask import Blueprint, render_template

stats_bp = Blueprint("stats", __name__)


@stats_bp.get("/stats")
def index():
    """Render the progress statistics and streak insights page."""
    return render_template("stats.html")
