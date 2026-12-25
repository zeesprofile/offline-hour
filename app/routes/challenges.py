"""Daily challenges page route."""

from flask import Blueprint, render_template

from app.security import login_required

challenges_bp = Blueprint("challenges", __name__)


@challenges_bp.get("/challenges")
@login_required
def index():
    """Render the daily challenges page (login required)."""
    return render_template("challenges.html")