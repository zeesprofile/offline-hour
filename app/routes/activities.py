"""Offline Activity Library routes."""

from flask import Blueprint, render_template

activities_bp = Blueprint("activities", __name__)


@activities_bp.get("/activities")
def index():
    """Render the offline activity library page."""
    return render_template("activities.html")
