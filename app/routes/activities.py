"""Activity library page route."""

from flask import Blueprint, render_template

from app.security import login_required

activities_bp = Blueprint("activities", __name__)


@activities_bp.get("/activities")
@login_required
def index():
    """Render the activity library page (login required)."""
    return render_template("activities.html")