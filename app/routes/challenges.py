"""Daily Challenges routes."""

from flask import Blueprint, render_template

challenges_bp = Blueprint("challenges", __name__)


@challenges_bp.get("/challenges")
def index():
    """Render the daily offline challenges page."""
    return render_template("challenges.html")
