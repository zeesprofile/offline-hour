"""Builds the data shown on the dashboard.

Every value here belongs to ONE user (the user passed in), except the
featured activity and daily challenge, which come from shared pools.
"""

from datetime import date, timedelta

from app.models import activity as activity_model
from app.models import challenge as challenge_model
from app.models import session as session_model

RECENT_SESSION_LIMIT = 3


def format_duration(seconds):
    """Turn seconds into text like '2h 55m' or '45m'."""
    seconds = max(0, int(seconds or 0))
    hours, rest = divmod(seconds, 3600)
    minutes = rest // 60
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def _day_label(session_date, today):
    """'Today', 'Yesterday' or a short date such as 'Dec 8'."""
    try:
        day = date.fromisoformat(session_date)
    except (TypeError, ValueError):
        return session_date or ""
    if day == today:
        return "Today"
    if day == today - timedelta(days=1):
        return "Yesterday"
    return f"{day:%b} {day.day}"


def _featured_activity(today):
    """Pick today's default activity (same date -> same activity)."""
    activities = activity_model.list_activities()  # defaults only
    if not activities:
        return None
    chosen = activities[today.toordinal() % len(activities)]
    return {
        "id": chosen["id"],
        "title": chosen["title"],
        "description": chosen["description"],
        "estimated_minutes": chosen["estimated_minutes"],
        "category_name": chosen["category_name"],
        "category_slug": chosen["category_slug"],
    }


def _todays_challenge(user_id, today):
    """Return today's challenge and whether THIS user completed it."""
    today_text = today.isoformat()
    challenge = challenge_model.get_challenge_for_date(today_text)
    if challenge is None:
        return None
    return {
        "id": challenge["id"],
        "title": challenge["title"],
        "description": challenge["description"],
        "completed": challenge_model.is_challenge_completed(
            user_id, challenge["id"], today_text
        ),
    }


def _recent_sessions(user_id, today):
    rows = session_model.list_user_sessions(user_id, limit=RECENT_SESSION_LIMIT)
    recent = []
    for row in rows:
        recent.append({
            "title": (row["activity_title"] or row["custom_activity_name"]
                      or "Offline session"),
            "day_label": _day_label(row["session_date"], today),
            "category_name": row["category_name"],
            "category_slug": row["category_slug"],
            "duration": format_duration(row["duration_seconds"]),
        })
    return recent


def build_dashboard(user, today):
    """Collect everything the dashboard page needs for this user."""
    user_id = user["id"]
    goal_minutes = user["daily_goal_minutes"]
    goal_seconds = goal_minutes * 60

    today_seconds = session_model.get_completed_seconds_for_date(
        user_id, today.isoformat()
    )
    if goal_seconds > 0:
        goal_pct = min(100, today_seconds * 100 // goal_seconds)
    else:
        goal_pct = 0

    totals = session_model.get_completed_totals(user_id)

    return {
        "username": user["username"],
        "date_label": f"{today:%A, %B} {today.day}",
        "goal_minutes": goal_minutes,
        "today_minutes": today_seconds // 60,
        "goal_pct": goal_pct,
        "current_streak": user["current_streak"],
        "longest_streak": user["longest_streak"],
        "total_time": format_duration(totals["total_seconds"]),
        "session_count": totals["session_count"],
        "featured": _featured_activity(today),
        "challenge": _todays_challenge(user_id, today),
        "recent_sessions": _recent_sessions(user_id, today),
    }