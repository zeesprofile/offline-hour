"""Step 5 verification script (temporary).

Runs every Step 5 check against a TEMPORARY database file, so the real
development database (instance/offline_hour.db) is never touched.
Run with:  .\\.venv\\Scripts\\python.exe verify_step5.py
"""

import sqlite3
import sys
import tempfile
from pathlib import Path

from app import create_app
from app.db import get_db, init_db, seed_db
from app.models import activity as activity_model
from app.models import challenge as challenge_model
from app.models import session as session_model
from app.models import user as user_model

results = {"passed": 0, "failed": 0}


def check(name, condition):
    if condition:
        results["passed"] += 1
        print(f"  PASS  {name}")
    else:
        results["failed"] += 1
        print(f"  FAIL  {name}")


def expect_error(name, action):
    """Pass if `action()` raises sqlite3.IntegrityError."""
    try:
        action()
        get_db().commit()
        check(name, False)
    except sqlite3.IntegrityError:
        get_db().rollback()
        check(name, True)


def count(table):
    return get_db().execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()["n"]


def check_schema_and_seed():
    print("\n[1] Tables, foreign keys and seed data")
    db = get_db()
    init_db()
    init_db()  # running twice must be harmless

    rows = db.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    names = {row["name"] for row in rows}
    expected = {"users", "categories", "activities", "offline_sessions",
                "daily_challenges", "user_challenge_completions"}
    check("exactly the six expected tables exist", names == expected)
    check("PRAGMA foreign_keys is ON",
          db.execute("PRAGMA foreign_keys").fetchone()[0] == 1)

    seed_db()
    first = (count("categories"), count("activities"), count("daily_challenges"))
    check("6 categories seeded", first[0] == 6)
    check("18 activities seeded", first[1] == 18)
    check("at least 7 daily challenges seeded", first[2] >= 7)

    per_category = db.execute(
        "SELECT COUNT(*) AS n FROM activities GROUP BY category_id"
    ).fetchall()
    check("3 activities in each category",
          len(per_category) == 6 and all(r["n"] == 3 for r in per_category))
    ids = [r["id"] for r in db.execute("SELECT id FROM activities ORDER BY id")]
    check("activity ids are 1-18 (match frontend)", ids == list(range(1, 19)))
    check("no user accounts were created by seeding", count("users") == 0)

    seed_db()
    seed_db()
    init_db()
    second = (count("categories"), count("activities"), count("daily_challenges"))
    check("seeding again creates no duplicates", first == second)


def check_user_model():
    print("\n[2] User model")
    uid = user_model.create_user("tester", "Tester@Example.com", "not-a-real-hash")
    other = user_model.create_user("other", "other@example.com", "not-a-real-hash")
    row = user_model.get_user_by_id(uid)
    check("get_user_by_id works", row is not None and row["username"] == "tester")
    check("email stored in lowercase", row["email"] == "tester@example.com")
    check("column defaults applied",
          row["daily_goal_minutes"] == 60 and row["current_streak"] == 0
          and row["longest_streak"] == 0 and row["last_active_date"] is None)
    check("get_user_by_email ignores case",
          user_model.get_user_by_email("TESTER@example.com")["id"] == uid)
    check("get_user_by_username works",
          user_model.get_user_by_username("tester")["id"] == uid)
    check("missing user returns None", user_model.get_user_by_id(99999) is None)

    check("update_daily_goal returns True",
          user_model.update_daily_goal(uid, 45))
    check("daily goal saved", user_model.get_user_by_id(uid)["daily_goal_minutes"] == 45)
    user_model.update_streak(uid, 3, 7, "2026-12-20")
    row = user_model.get_user_by_id(uid)
    check("streak saved", (row["current_streak"], row["longest_streak"],
                           row["last_active_date"]) == (3, 7, "2026-12-20"))

    expect_error("duplicate username is rejected",
                 lambda: user_model.create_user("tester", "new@example.com", "x"))
    expect_error("duplicate email is rejected",
                 lambda: user_model.create_user("someone", "tester@example.com", "x"))
    return uid, other


def check_constraints(uid):
    print("\n[3] Database constraints")
    db = get_db()
    expect_error("foreign key blocks activity with missing category",
                 lambda: db.execute(
                     "INSERT INTO activities (category_id, title, description, "
                     "estimated_minutes, created_at) VALUES (9999, 'x', 'x', 5, 'x')"))
    expect_error("foreign key blocks session with missing user",
                 lambda: db.execute(
                     "INSERT INTO offline_sessions (user_id, status, started_at, "
                     "session_date) VALUES (9999, 'active', 'x', '2026-12-20')"))
    expect_error("duplicate category slug is rejected",
                 lambda: db.execute(
                     "INSERT INTO categories (name, slug, description, color_hex) "
                     "VALUES ('Other', 'reading', 'x', '#000000')"))
    expect_error("duplicate category name is rejected",
                 lambda: db.execute(
                     "INSERT INTO categories (name, slug, description, color_hex) "
                     "VALUES ('Reading', 'other', 'x', '#000000')"))
    expect_error("duplicate rotation_order is rejected",
                 lambda: db.execute(
                     "INSERT INTO daily_challenges (title, description, "
                     "suggested_minutes, rotation_order) VALUES ('x', 'x', 10, 1)"))
    expect_error("invalid session status fails the CHECK rule",
                 lambda: db.execute(
                     "INSERT INTO offline_sessions (user_id, status, started_at, "
                     "session_date) VALUES (?, 'bogus', 'x', '2026-12-20')", (uid,)))

    challenge_id = db.execute("SELECT id FROM daily_challenges LIMIT 1").fetchone()["id"]
    insert_completion = (
        "INSERT INTO user_challenge_completions "
        "(user_id, challenge_id, completed_date, completed_at) "
        "VALUES (?, ?, '2026-01-01', 'x')"
    )
    db.execute(insert_completion, (uid, challenge_id))
    db.commit()
    expect_error("duplicate challenge completion is rejected",
                 lambda: db.execute(insert_completion, (uid, challenge_id)))
    db.execute("DELETE FROM user_challenge_completions WHERE completed_date = '2026-01-01'")
    db.commit()


def check_activity_model(uid, other):
    print("\n[4] Activity model")
    check("list_categories returns 6", len(activity_model.list_categories()) == 6)
    check("get_category_by_slug works",
          activity_model.get_category_by_slug("reading")["name"] == "Reading")
    check("list_activities returns 18 defaults", len(activity_model.list_activities()) == 18)
    check("category filter returns 3",
          len(activity_model.list_activities(category_slug="reading")) == 3)
    check("search finds 'walk'", len(activity_model.list_activities(search="walk")) >= 1)
    check("get_activity(1) is the book activity",
          activity_model.get_activity(1)["title"] == "Read 20 Pages of a Physical Book")
    check("get_activity for missing id is None", activity_model.get_activity(9999) is None)

    cat_id = activity_model.get_category_by_slug("reading")["id"]
    aid = activity_model.create_custom_activity(uid, cat_id, "My Custom", "Do a thing", 10)
    check("owner sees default + custom (19)",
          len(activity_model.list_activities(user_id=uid)) == 19)
    check("other user sees only the 18 defaults",
          len(activity_model.list_activities(user_id=other)) == 18)
    check("owner can update custom activity",
          activity_model.update_custom_activity(aid, uid, "Renamed", "New text", 12))
    check("update saved", activity_model.get_activity(aid)["title"] == "Renamed")
    check("other user cannot update it",
          not activity_model.update_custom_activity(aid, other, "Hack", "x", 1))
    check("other user cannot delete it",
          not activity_model.delete_custom_activity(aid, other))
    check("default activity cannot be deleted",
          not activity_model.delete_custom_activity(1, uid))
    check("owner can delete custom activity",
          activity_model.delete_custom_activity(aid, uid))
    check("custom activity is gone", activity_model.get_activity(aid) is None)


def check_session_model(uid, other):
    print("\n[5] Session model")
    sid = session_model.create_session(
        uid, "2026-12-20T10:00:00+00:00", "2026-12-20",
        activity_id=1, target_minutes=25)
    row = session_model.get_session(sid, uid)
    check("new session is active with zero totals",
          row["status"] == "active" and row["duration_seconds"] == 0
          and row["paused_seconds"] == 0)
    check("session joins its activity title",
          row["activity_title"] == "Read 20 Pages of a Physical Book")
    check("other user cannot see the session",
          session_model.get_session(sid, other) is None)
    check("get_current_session finds it",
          session_model.get_current_session(uid)["id"] == sid)
    expect_error("second open session for same user is blocked",
                 lambda: session_model.create_session(
                     uid, "2026-12-20T11:00:00+00:00", "2026-12-20",
                     custom_activity_name="Free time"))

    check("other user cannot pause it",
          not session_model.pause_session(sid, other, "2026-12-20T10:10:00+00:00"))
    check("owner can pause it",
          session_model.pause_session(sid, uid, "2026-12-20T10:10:00+00:00"))
    row = session_model.get_session(sid, uid)
    check("paused status and paused_at saved",
          row["status"] == "paused" and row["paused_at"] is not None)
    check("owner can resume it", session_model.resume_session(sid, uid, 30))
    row = session_model.get_session(sid, uid)
    check("resume adds paused seconds and clears paused_at",
          row["status"] == "active" and row["paused_seconds"] == 30
          and row["paused_at"] is None)

    check("complete_session works",
          session_model.complete_session(
              sid, uid, 600, 30, "2026-12-20T10:20:00+00:00", "Great session"))
    row = session_model.get_session(sid, uid)
    check("completed values saved",
          row["status"] == "completed" and row["duration_seconds"] == 600
          and row["notes"] == "Great session")
    check("cannot complete twice",
          not session_model.complete_session(sid, uid, 1, 0, "x", None))
    check("no current session after completing",
          session_model.get_current_session(uid) is None)
    check("list_user_sessions has the completed one",
          len(session_model.list_user_sessions(uid)) == 1)

    sid2 = session_model.create_session(
        uid, "2026-12-20T12:00:00+00:00", "2026-12-20",
        custom_activity_name="Free time")
    check("cancel_session works",
          session_model.cancel_session(sid2, uid, "2026-12-20T12:01:00+00:00"))
    check("cancelled session not in history",
          len(session_model.list_user_sessions(uid)) == 1)
    check("other user cannot delete it", not session_model.delete_session(sid2, other))
    check("owner can delete it", session_model.delete_session(sid2, uid))


def check_challenge_model(uid):
    print("\n[6] Challenge model")
    first = challenge_model.get_challenge_for_date("2026-12-20")
    again = challenge_model.get_challenge_for_date("2026-12-20")
    next_day = challenge_model.get_challenge_for_date("2026-12-21")
    check("a challenge is returned for a date", first is not None)
    check("same date gives same challenge", first["id"] == again["id"])
    check("next date gives a different challenge", first["id"] != next_day["id"])
    check("get_challenge works",
          challenge_model.get_challenge(first["id"])["title"] == first["title"])

    cid = first["id"]
    check("not completed at first",
          not challenge_model.is_challenge_completed(uid, cid, "2026-12-20"))
    check("complete_challenge returns True",
          challenge_model.complete_challenge(uid, cid, "2026-12-20", "2026-12-20T09:00:00+00:00"))
    check("completing again returns False (no duplicate)",
          not challenge_model.complete_challenge(uid, cid, "2026-12-20", "2026-12-20T09:05:00+00:00"))
    check("is_challenge_completed is True",
          challenge_model.is_challenge_completed(uid, cid, "2026-12-20"))
    check("list_recent_completions has 1",
          len(challenge_model.list_recent_completions(uid)) == 1)
    check("uncomplete_challenge works",
          challenge_model.uncomplete_challenge(uid, cid, "2026-12-20"))
    check("no longer completed",
          not challenge_model.is_challenge_completed(uid, cid, "2026-12-20"))


def check_cascades(uid, other):
    print("\n[7] Delete rules (CASCADE / SET NULL)")
    db = get_db()
    cat_id = activity_model.get_category_by_slug("exercise")["id"]
    aid = activity_model.create_custom_activity(uid, cat_id, "Temp", "Temp", 5)
    sid = session_model.create_session(
        uid, "2026-12-20T14:00:00+00:00", "2026-12-20", activity_id=aid)
    session_model.cancel_session(sid, uid, "2026-12-20T14:01:00+00:00")
    activity_model.delete_custom_activity(aid, uid)
    check("deleting an activity sets session.activity_id to NULL",
          session_model.get_session(sid, uid)["activity_id"] is None)

    challenge_id = challenge_model.get_challenge_for_date("2026-12-20")["id"]
    challenge_model.complete_challenge(uid, challenge_id, "2026-12-20", "x")
    user_model.delete_user(uid)
    sessions_left = db.execute(
        "SELECT COUNT(*) AS n FROM offline_sessions WHERE user_id = ?", (uid,)
    ).fetchone()["n"]
    completions_left = db.execute(
        "SELECT COUNT(*) AS n FROM user_challenge_completions WHERE user_id = ?", (uid,)
    ).fetchone()["n"]
    check("deleting a user deletes their sessions", sessions_left == 0)
    check("deleting a user deletes their completions", completions_left == 0)
    user_model.delete_user(other)
    check("no users left at the end", count("users") == 0)


def main():
    app = create_app("testing")
    dev_db = Path(app.config["DATABASE_PATH"]).resolve()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        test_db = Path(tmp) / "test_offline_hour.db"
        # Point the app at the temporary file instead of the dev database.
        app.config["DATABASE_PATH"] = str(test_db)
        if test_db.resolve() == dev_db:
            print("Refusing to run: test database equals development database.")
            sys.exit(2)
        print(f"Using temporary database: {test_db}")
        print(f"(Development database untouched: {dev_db})")

        with app.app_context():
            check_schema_and_seed()
            uid, other = check_user_model()
            check_constraints(uid)
            check_activity_model(uid, other)
            check_session_model(uid, other)
            check_challenge_model(uid)
            check_cascades(uid, other)

    print(f"\nRESULT: {results['passed']} passed, {results['failed']} failed")
    sys.exit(1 if results["failed"] else 0)


if __name__ == "__main__":
    main()