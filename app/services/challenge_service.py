"""Builds the data for the Challenges page and toggles today's challenge.

Every value belongs to ONE user. "Today" is always the server's date, and the
browser never chooses the challenge or the date.
"""

from datetime import datetime, timedelta, timezone

from app.models import challenge as challenge_model

LOG_DAYS = 7


def _day_label(offset, day):
    if offset == 0:
        name = "Today"
    elif offset == 1:
        name = "Yesterday"
    else:
        name = f"{offset} days ago"
    return f"{name} · {day:%b} {day.day}"


def _challenge_info(challenge, completed):
    return {
        "id": challenge["id"],
        "title": challenge["title"],
        "description": challenge["description"],
        "suggested_minutes": challenge["suggested_minutes"],
        "category_name": challenge["category_name"],
        "category_slug": challenge["category_slug"],
        "completed": completed,
    }


def build_challenges_page(user, today):
    """Return today's challenge plus a log of the last 7 days for this user."""
    user_id = user["id"]
    today_info = None
    log = []

    for offset in range(LOG_DAYS):
        day = today - timedelta(days=offset)
        day_text = day.isoformat()
        challenge = challenge_model.get_challenge_for_date(day_text)
        if challenge is None:
            continue  # no challenges seeded at all

        completed = challenge_model.is_challenge_completed(
            user_id, challenge["id"], day_text
        )
        if completed:
            status = "completed"
        elif offset == 0:
            status = "pending"
        else:
            status = "missed"

        if offset == 0:
            today_info = _challenge_info(challenge, completed)

        log.append({
            "label": _day_label(offset, day),
            "title": challenge["title"],
            "category_name": challenge["category_name"],
            "category_slug": challenge["category_slug"],
            "status": status,
            "is_today": offset == 0,
        })

    return {
        "today": today_info,
        "log": log,
        "completed_count": sum(1 for item in log if item["status"] == "completed"),
    }


def toggle_today(user, today):
    """Complete today's challenge, or undo it if already completed.

    Returns a dict with the new state, or None if there is no challenge.
    """
    user_id = user["id"]
    day_text = today.isoformat()
    challenge = challenge_model.get_challenge_for_date(day_text)
    if challenge is None:
        return None

    if challenge_model.is_challenge_completed(user_id, challenge["id"], day_text):
        challenge_model.uncomplete_challenge(user_id, challenge["id"], day_text)
    else:
        completed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        challenge_model.complete_challenge(
            user_id, challenge["id"], day_text, completed_at
        )

    # Re-read from the database so the answer is the real, final state.
    page = build_challenges_page(user, today)
    return {
        "completed": page["today"]["completed"],
        "completed_count": page["completed_count"],
        "total_days": len(page["log"]),
    }