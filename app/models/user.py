"""Database functions for the users table."""

from app.db import get_db, utc_now


def create_user(username, email, password_hash):
    """Insert a new user and return the new user's id.

    The caller must hash the password first (Step 6). Raises
    sqlite3.IntegrityError if the username or email is already taken.
    """
    db = get_db()
    cursor = db.execute(
        "INSERT INTO users (username, email, password_hash, created_at) "
        "VALUES (?, ?, ?, ?)",
        (username.strip(), email.strip().lower(), password_hash, utc_now()),
    )
    db.commit()
    return cursor.lastrowid


def get_user_by_id(user_id):
    return get_db().execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()


def get_user_by_email(email):
    return get_db().execute(
        "SELECT * FROM users WHERE email = ?", (email.strip().lower(),)
    ).fetchone()


def get_user_by_username(username):
    return get_db().execute(
        "SELECT * FROM users WHERE username = ?", (username.strip(),)
    ).fetchone()


def update_daily_goal(user_id, minutes):
    """Change the daily goal. Returns True if a user was updated."""
    db = get_db()
    cursor = db.execute(
        "UPDATE users SET daily_goal_minutes = ? WHERE id = ?",
        (minutes, user_id),
    )
    db.commit()
    return cursor.rowcount > 0


def update_streak(user_id, current_streak, longest_streak, last_active_date):
    """Save streak numbers (the calculation itself comes in Step 10)."""
    db = get_db()
    cursor = db.execute(
        "UPDATE users SET current_streak = ?, longest_streak = ?, "
        "last_active_date = ? WHERE id = ?",
        (current_streak, longest_streak, last_active_date, user_id),
    )
    db.commit()
    return cursor.rowcount > 0


def delete_user(user_id):
    """Delete a user (their sessions and completions are deleted too)."""
    db = get_db()
    cursor = db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    return cursor.rowcount > 0