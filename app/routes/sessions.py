"""Offline timer and session history page routes."""

from flask import Blueprint, render_template

from app.security import login_required

sessions_bp = Blueprint("sessions", __name__)


@sessions_bp.get("/timer")
@login_required
def timer_page():
    """Render the offline timer page (login required)."""
    return render_template("timer.html")


@sessions_bp.get("/history")
@login_required
def history_page():
    """Render the session history page (login required)."""
    return render_template("history.html")