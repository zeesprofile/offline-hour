"""Offline Timer and Session History routes."""

from flask import Blueprint, render_template

sessions_bp = Blueprint("sessions", __name__)


@sessions_bp.get("/timer")
def timer_page():
    """Render the offline focus timer page."""
    return render_template("timer.html")


@sessions_bp.get("/history")
def history_page():
    """Render the past offline sessions history page."""
    return render_template("history.html")
