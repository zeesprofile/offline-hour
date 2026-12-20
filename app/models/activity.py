"""Database functions for categories and activities."""

from app.db import get_db, utc_now


# ----- Categories ---------------------------------------------------------

def list_categories():
    return get_db().execute("SELECT * FROM categories ORDER BY id").fetchall()


def get_category_by_slug(slug):
    return get_db().execute(
        "SELECT * FROM categories WHERE slug = ?", (slug,)
    ).fetchone()


# ----- Activities ---------------------------------------------------------

def list_activities(user_id=None, category_slug=None, search=None):
    """Return default activities plus this user's own custom ones.

    Optionally filter by category slug and/or a search word.
    """
    sql = (
        "SELECT a.*, c.name AS category_name, c.slug AS category_slug, "
        "c.color_hex AS category_color "
        "FROM activities a JOIN categories c ON c.id = a.category_id "
        "WHERE (a.is_default = 1 OR a.created_by_user_id = ?)"
    )
    params = [user_id]

    if category_slug:
        sql += " AND c.slug = ?"
        params.append(category_slug)

    if search:
        sql += " AND (a.title LIKE ? OR a.description LIKE ?)"
        pattern = f"%{search.strip()}%"
        params.extend([pattern, pattern])

    sql += " ORDER BY a.id"
    return get_db().execute(sql, params).fetchall()


def get_activity(activity_id):
    return get_db().execute(
        "SELECT a.*, c.name AS category_name, c.slug AS category_slug, "
        "c.color_hex AS category_color "
        "FROM activities a JOIN categories c ON c.id = a.category_id "
        "WHERE a.id = ?",
        (activity_id,),
    ).fetchone()


def create_custom_activity(user_id, category_id, title, description, estimated_minutes):
    """Create an activity owned by one user. Returns the new id."""
    db = get_db()
    cursor = db.execute(
        "INSERT INTO activities "
        "(category_id, title, description, estimated_minutes, "
        "is_default, created_by_user_id, created_at) "
        "VALUES (?, ?, ?, ?, 0, ?, ?)",
        (category_id, title.strip(), description.strip(),
         estimated_minutes, user_id, utc_now()),
    )
    db.commit()
    return cursor.lastrowid


def update_custom_activity(activity_id, user_id, title, description, estimated_minutes):
    """Edit a custom activity. Only its owner can; defaults are protected."""
    db = get_db()
    cursor = db.execute(
        "UPDATE activities SET title = ?, description = ?, estimated_minutes = ? "
        "WHERE id = ? AND created_by_user_id = ? AND is_default = 0",
        (title.strip(), description.strip(), estimated_minutes, activity_id, user_id),
    )
    db.commit()
    return cursor.rowcount > 0


def delete_custom_activity(activity_id, user_id):
    """Delete a custom activity. Only its owner can; defaults are protected."""
    db = get_db()
    cursor = db.execute(
        "DELETE FROM activities "
        "WHERE id = ? AND created_by_user_id = ? AND is_default = 0",
        (activity_id, user_id),
    )
    db.commit()
    return cursor.rowcount > 0