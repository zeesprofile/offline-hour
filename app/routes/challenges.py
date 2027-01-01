"""Daily challenges page route and toggle API."""

from datetime import date

from flask import Blueprint, g, jsonify, render_template

from app.security import login_required
from app.services.challenge_service import build_challenges_page, toggle_today

challenges_bp = Blueprint("challenges", __name__)


@challenges_bp.get("/challenges")
@login_required
def index():
    """Render the challenges page with the logged-in user's real data."""
    page = build_challenges_page(g.user, date.today())
    return render_template("challenges.html", page=page)


@challenges_bp.post("/api/challenges/today/toggle")
@login_required
def api_toggle_today():
    """Complete or undo today's challenge for the logged-in user.

    Nothing is read from the request body: the server chooses the challenge
    and the date.
    """
    result = toggle_today(g.user, date.today())
    if result is None:
        return jsonify(status="error", message="No challenge is available today."), 404
    return jsonify(status="ok", **result)