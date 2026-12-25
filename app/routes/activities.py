
"""Activity library page route."""

from flask import Blueprint, g, render_template, request

from app.models.activity import list_activities, list_categories
from app.security import login_required

activities_bp = Blueprint("activities", __name__)


@activities_bp.get("/activities")
@login_required
def index():
    """Render the activity library using the logged-in user's database data."""

    category_slug = request.args.get("category", "").strip() or None
    search_query = request.args.get("search", "").strip() or None

    categories = list_categories()

    activities = list_activities(
        user_id=g.user["id"],
        category_slug=category_slug,
        search=search_query,
    )

    return render_template(
        "activities.html",
        categories=categories,
        activities=activities,
        active_category=category_slug or "all",
        search_query=search_query or "",
    )
