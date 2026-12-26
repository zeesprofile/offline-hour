"""Activity library page route."""

from flask import Blueprint, g, render_template, request

from app.models import activity as activity_model
from app.security import login_required

activities_bp = Blueprint("activities", __name__)

MAX_SEARCH_LENGTH = 100


@activities_bp.get("/activities")
@login_required
def index():
    """Show default activities plus the logged-in user's own custom ones."""
    categories = activity_model.list_categories()

    # Only accept a category that really exists; otherwise show everything.
    valid_slugs = {category["slug"] for category in categories}
    active_category = request.args.get("category", "all").strip()
    if active_category not in valid_slugs:
        active_category = "all"

    search_query = request.args.get("search", "").strip()[:MAX_SEARCH_LENGTH]

    activities = activity_model.list_activities(
        user_id=g.user["id"],  # always the logged-in user, never from the URL
        category_slug=None if active_category == "all" else active_category,
        search=search_query or None,
    )

    return render_template(
        "activities.html",
        categories=categories,
        activities=activities,
        active_category=active_category,
        search_query=search_query,
    )