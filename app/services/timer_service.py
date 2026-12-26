"""Timer logic: timestamp maths and validation of timer requests.

The model layer only reads and writes rows. All "how many seconds?" maths
lives here, and it always uses the SERVER clock and the stored timestamps,
never numbers sent by the browser.
"""

from datetime import date, datetime, timezone

from app.models import activity as activity_model

MAX_TARGET_MINUTES = 480
MAX_NAME_LENGTH = 80
MAX_NOTES_LENGTH = 1000
MAX_ID = 2 ** 62  # keeps huge numbers away from SQLite
DEFAULT_CUSTOM_NAME = "Free Offline Focus"


# ---------------------------------------------------------------------------
# Time helpers
# ---------------------------------------------------------------------------

def now_utc():
    """Current UTC time with the microseconds removed (whole seconds)."""
    return datetime.now(timezone.utc).replace(microsecond=0)


def to_text(moment):
    """Format a datetime like the rest of the project (ISO-8601, UTC)."""
    return moment.isoformat(timespec="seconds")


def parse_time(text):
    """Read a stored timestamp. A missing timezone is treated as UTC."""
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment


def seconds_between(later, earlier):
    """Whole seconds from `earlier` to `later`, never negative."""
    return max(0, int((later - earlier).total_seconds()))


def calculate_times(row, now):
    """Return (active_seconds, paused_seconds) for an active/paused session.

    active = (end of counting - started_at) - paused_seconds already saved
      - an active session counts up to `now`
      - a paused session is frozen at `paused_at`
    paused = paused_seconds already saved + the pause that is still open
    """
    stored_paused = max(0, row["paused_seconds"] or 0)
    try:
        started = parse_time(row["started_at"])
        if row["status"] == "paused" and row["paused_at"]:
            paused_at = parse_time(row["paused_at"])
            reference = paused_at
            open_pause = seconds_between(now, paused_at)
        else:
            reference = now
            open_pause = 0
    except (TypeError, ValueError):
        return 0, stored_paused  # unreadable timestamp: fail safe, not crash

    active = seconds_between(reference, started) - stored_paused
    return max(0, active), stored_paused + open_pause


def session_to_dict(row, now):
    """Turn a session row into the JSON the browser receives."""
    if row["status"] in ("active", "paused"):
        elapsed, paused = calculate_times(row, now)
    else:
        elapsed, paused = row["duration_seconds"], row["paused_seconds"]

    title = row["activity_title"] or row["custom_activity_name"] or DEFAULT_CUSTOM_NAME
    return {
        "id": row["id"],
        "status": row["status"],
        "activity_id": row["activity_id"],
        "title": title,
        "custom_activity_name": row["custom_activity_name"],
        "category_slug": row["category_slug"],
        "target_minutes": row["target_minutes"] or 0,  # 0 means stopwatch
        "started_at": row["started_at"],
        "paused_at": row["paused_at"],
        "ended_at": row["ended_at"],
        "session_date": row["session_date"],
        "notes": row["notes"],
        "duration_seconds": row["duration_seconds"],
        "elapsed_seconds": elapsed,
        "total_paused_seconds": paused,
        "server_time": to_text(now),
    }


# ---------------------------------------------------------------------------
# Request validation. Each function returns (value, error); error is
# (message, http_status) or None.
# ---------------------------------------------------------------------------

def _clean_session_date(value):
    """Use the browser's local date only if it is plausible (within 1 day)."""
    today = date.today()
    if isinstance(value, str):
        try:
            chosen = date.fromisoformat(value)
        except ValueError:
            return today.isoformat()
        if abs((chosen - today).days) <= 1:
            return chosen.isoformat()
    return today.isoformat()


def parse_start_request(data, user_id):
    """Validate the body of POST /api/sessions/start."""
    if not isinstance(data, dict):
        return None, ("Send the session details as JSON.", 400)

    target = data.get("target_minutes", 0)
    if (isinstance(target, bool) or not isinstance(target, int)
            or not 0 <= target <= MAX_TARGET_MINUTES):
        return None, (
            f"Target minutes must be a whole number from 0 to {MAX_TARGET_MINUTES}.", 400)

    activity_id = data.get("activity_id")
    custom_name = None

    if activity_id is not None:
        if (isinstance(activity_id, bool) or not isinstance(activity_id, int)
                or not 0 < activity_id < MAX_ID):
            return None, ("Activity id must be a positive whole number.", 400)
        activity = activity_model.get_activity(activity_id)
        # Allowed: a default activity, or one THIS user created.
        allowed = activity is not None and (
            activity["is_default"] == 1 or activity["created_by_user_id"] == user_id)
        if not allowed:
            return None, ("That activity is not available.", 404)
    else:
        name = data.get("custom_activity_name")
        if name is None:
            name = ""
        if not isinstance(name, str):
            return None, ("Custom activity name must be text.", 400)
        name = " ".join(name.split())  # trim and collapse whitespace
        if len(name) > MAX_NAME_LENGTH:
            return None, (
                f"Custom activity name must be at most {MAX_NAME_LENGTH} characters.", 400)
        custom_name = name or DEFAULT_CUSTOM_NAME

    values = {
        "activity_id": activity_id,
        "custom_activity_name": custom_name,
        "target_minutes": target or None,  # NULL in the database = stopwatch
        "session_date": _clean_session_date(data.get("session_date")),
    }
    return values, None


def parse_notes(data):
    """Read the optional reflection notes. Nothing else from the body is used."""
    if data is None:
        return None, None
    if not isinstance(data, dict):
        return None, ("Send the notes as JSON.", 400)
    notes = data.get("notes")
    if notes is None:
        return None, None
    if not isinstance(notes, str):
        return None, ("Notes must be text.", 400)
    notes = notes.strip()
    if len(notes) > MAX_NOTES_LENGTH:
        return None, (f"Notes must be at most {MAX_NOTES_LENGTH} characters.", 400)
    return (notes or None), None