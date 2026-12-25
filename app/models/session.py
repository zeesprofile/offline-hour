"""Database functions for offline_sessions.

These functions only read and write rows. The timer math (how many seconds
were active, how long a pause lasted) is computed by the caller in Step 8.
Every function that changes a session checks `user_id`, so a user can never
touch someone else's session.
"""

from app.db import get_db

# Shared SELECT: a session plus its activity title and category (if any).
_SESSION_SELECT = (
    "SELECT s.*, a.title AS activity_title, "
    "c.name AS category_name, c.slug AS category_slug "
    "FROM offline_sessions s "
    "LEFT JOIN activities a ON a.id = s.activity_id "
    "LEFT JOIN categories c ON c.id = a.category_id "
)


def create_session(user_id, started_at, session_date, activity_id=None,
                   custom_activity_name=None, target_minutes=None):
    """Start a new session with status 'active'. Returns the new id."""
    db = get_db()
    cursor = db.execute(
        "INSERT INTO offline_sessions "
        "(user_id, activity_id, custom_activity_name, target_minutes, "
        "status, started_at, session_date) "
        "VALUES (?, ?, ?, ?, 'active', ?, ?)",
        (user_id, activity_id, custom_activity_name, target_minutes,
         started_at, session_date),
    )
    db.commit()
    return cursor.lastrowid


def get_session(session_id, user_id):
    """Return one session, but only if it belongs to this user."""
    return get_db().execute(
        _SESSION_SELECT + "WHERE s.id = ? AND s.user_id = ?",
        (session_id, user_id),
    ).fetchone()


def get_current_session(user_id):
    """Return the user's active or paused session, or None."""
    return get_db().execute(
        _SESSION_SELECT
        + "WHERE s.user_id = ? AND s.status IN ('active', 'paused') LIMIT 1",
        (user_id,),
    ).fetchone()


def list_user_sessions(user_id, limit=50):
    """Return the user's completed sessions, newest first."""
    return get_db().execute(
        _SESSION_SELECT
        + "WHERE s.user_id = ? AND s.status = 'completed' "
        "ORDER BY s.started_at DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()


def pause_session(session_id, user_id, paused_at):
    db = get_db()
    cursor = db.execute(
        "UPDATE offline_sessions SET status = 'paused', paused_at = ? "
        "WHERE id = ? AND user_id = ? AND status = 'active'",
        (paused_at, session_id, user_id),
    )
    db.commit()
    return cursor.rowcount > 0


def resume_session(session_id, user_id, extra_paused_seconds):
    """Resume a paused session and add the length of the pause."""
    db = get_db()
    cursor = db.execute(
        "UPDATE offline_sessions "
        "SET status = 'active', paused_at = NULL, "
        "paused_seconds = paused_seconds + ? "
        "WHERE id = ? AND user_id = ? AND status = 'paused'",
        (extra_paused_seconds, session_id, user_id),
    )
    db.commit()
    return cursor.rowcount > 0


def complete_session(session_id, user_id, duration_seconds, paused_seconds,
                     ended_at, notes=None):
    db = get_db()
    cursor = db.execute(
        "UPDATE offline_sessions "
        "SET status = 'completed', duration_seconds = ?, paused_seconds = ?, "
        "paused_at = NULL, ended_at = ?, notes = ? "
        "WHERE id = ? AND user_id = ? AND status IN ('active', 'paused')",
        (duration_seconds, paused_seconds, ended_at, notes, session_id, user_id),
    )
    db.commit()
    return cursor.rowcount > 0


def cancel_session(session_id, user_id, ended_at):
    db = get_db()
    cursor = db.execute(
        "UPDATE offline_sessions "
        "SET status = 'cancelled', paused_at = NULL, ended_at = ? "
        "WHERE id = ? AND user_id = ? AND status IN ('active', 'paused')",
        (ended_at, session_id, user_id),
    )
    db.commit()
    return cursor.rowcount > 0


def delete_session(session_id, user_id):
    db = get_db()
    cursor = db.execute(
        "DELETE FROM offline_sessions WHERE id = ? AND user_id = ?",
        (session_id, user_id),
    )
    db.commit()
    return cursor.rowcount > 0


# ----- Totals (added in Step 7, used by the dashboard) --------------------

def get_completed_totals(user_id):
    """Return a row with `session_count` and `total_seconds` for this user.

    Only completed sessions count. A user with none gets 0 and 0.
    """
    return get_db().execute(
        "SELECT COUNT(*) AS session_count, "
        "COALESCE(SUM(duration_seconds), 0) AS total_seconds "
        "FROM offline_sessions WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()


def get_completed_seconds_for_date(user_id, session_date):
    """Return the user's completed offline seconds on one 'YYYY-MM-DD' date."""
    row = get_db().execute(
        "SELECT COALESCE(SUM(duration_seconds), 0) AS total_seconds "
        "FROM offline_sessions "
        "WHERE user_id = ? AND status = 'completed' AND session_date = ?",
        (user_id, session_date),
    ).fetchone()
    return row["total_seconds"]