"""Database functions for daily challenges and completions."""

from datetime import date

from app.db import get_db

_CHALLENGE_SELECT = (
    "SELECT dc.*, c.name AS category_name, c.slug AS category_slug "
    "FROM daily_challenges dc "
    "LEFT JOIN categories c ON c.id = dc.category_id "
)


def count_challenges():
    return get_db().execute(
        "SELECT COUNT(*) AS total FROM daily_challenges"
    ).fetchone()["total"]


def get_challenge(challenge_id):
    return get_db().execute(
        _CHALLENGE_SELECT + "WHERE dc.id = ?", (challenge_id,)
    ).fetchone()


def get_challenge_for_date(date_string):
    """Pick the challenge for a 'YYYY-MM-DD' date.

    The date is turned into a day number, then we take the remainder after
    dividing by the number of challenges. Same date -> same challenge,
    and the pool rotates through every challenge in order.
    """
    total = count_challenges()
    if total == 0:
        return None
    offset = date.fromisoformat(date_string).toordinal() % total
    return get_db().execute(
        _CHALLENGE_SELECT + "ORDER BY dc.rotation_order LIMIT 1 OFFSET ?",
        (offset,),
    ).fetchone()


def is_challenge_completed(user_id, challenge_id, completed_date):
    row = get_db().execute(
        "SELECT 1 FROM user_challenge_completions "
        "WHERE user_id = ? AND challenge_id = ? AND completed_date = ?",
        (user_id, challenge_id, completed_date),
    ).fetchone()
    return row is not None


def complete_challenge(user_id, challenge_id, completed_date, completed_at):
    """Mark a challenge done. Returns False if it was already marked."""
    db = get_db()
    cursor = db.execute(
        "INSERT OR IGNORE INTO user_challenge_completions "
        "(user_id, challenge_id, completed_date, completed_at) "
        "VALUES (?, ?, ?, ?)",
        (user_id, challenge_id, completed_date, completed_at),
    )
    db.commit()
    return cursor.rowcount > 0


def uncomplete_challenge(user_id, challenge_id, completed_date):
    """Undo a completion (the dashboard toggle will use this)."""
    db = get_db()
    cursor = db.execute(
        "DELETE FROM user_challenge_completions "
        "WHERE user_id = ? AND challenge_id = ? AND completed_date = ?",
        (user_id, challenge_id, completed_date),
    )
    db.commit()
    return cursor.rowcount > 0


def list_recent_completions(user_id, limit=7):
    return get_db().execute(
        "SELECT ucc.*, dc.title AS challenge_title "
        "FROM user_challenge_completions ucc "
        "JOIN daily_challenges dc ON dc.id = ucc.challenge_id "
        "WHERE ucc.user_id = ? "
        "ORDER BY ucc.completed_date DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()