"""Step 8 verification: timer API (temporary DB only).

Starts, pauses, resumes, completes and cancels sessions through the real API
with a Flask test client, and checks the database after each step.
The browser-side script (timer.js) cannot be run here; use the manual checklist.
Run with:  .\\.venv\\Scripts\\python.exe verify_step8_timer.py
"""

import re
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

from werkzeug.security import generate_password_hash

from app import create_app
from app.db import get_db, init_db, seed_db
from app.models import activity as activity_model
from app.models import session as session_model
from app.models import user as user_model
from app.services.dashboard_service import build_dashboard
from app.services.timer_service import now_utc, parse_time, to_text

results = {"passed": 0, "failed": 0}
PASSWORD = "CorrectHorse9!"
EXPECTED_TABLES = {"users", "categories", "activities", "offline_sessions",
                   "daily_challenges", "user_challenge_completions"}


def check(name, condition):
    if condition:
        results["passed"] += 1
        print(f"  PASS  {name}")
    else:
        results["failed"] += 1
        print(f"  FAIL  {name}")


def fingerprint(path):
    path = Path(path)
    if not path.exists():
        return None
    info = path.stat()
    return (info.st_size, info.st_mtime_ns)


def near(value, expected, tolerance=3):
    """True if value is within `tolerance` seconds of expected."""
    return value is not None and abs(value - expected) <= tolerance


def ago(seconds):
    return to_text(now_utc() - timedelta(seconds=seconds))


def sess_of(data):
    return (data or {}).get("session") or {}


# ----- database helpers (own app context, results copied to plain dicts) ----

def db_one(app, sql, params=()):
    with app.app_context():
        row = get_db().execute(sql, params).fetchone()
        return dict(row) if row else None


def db_run(app, sql, params=()):
    with app.app_context():
        db = get_db()
        db.execute(sql, params)
        db.commit()


def row_of(app, session_id):
    return db_one(app, "SELECT * FROM offline_sessions WHERE id = ?", (session_id,))


def count_rows(app, where="1=1", params=()):
    return db_one(app, f"SELECT COUNT(*) AS n FROM offline_sessions WHERE {where}", params)["n"]


def open_count(app, user_id):
    return count_rows(app, "user_id = ? AND status IN ('active', 'paused')", (user_id,))


# ----- HTTP helpers ---------------------------------------------------------

def token_for(client):
    with client.session_transaction() as sess:
        return sess.get("csrf_token")


def api(client, method, url, body=None, token="auto"):
    """Call the API. token='auto' sends the session's CSRF token; None sends none."""
    headers = {}
    if token == "auto":
        token = token_for(client)
    if token:
        headers["X-CSRFToken"] = token
    options = {"method": method, "headers": headers}
    if body is not None:
        options["json"] = body
    response = client.open(url, **options)
    return response.status_code, response.get_json(silent=True)


def login(app, username):
    client = app.test_client()
    client.get("/login")
    with client.session_transaction() as sess:
        token = sess["csrf_token"]
    response = client.post("/login", data={
        "csrf_token": token, "identity": username, "password": PASSWORD})
    check(f"{username} can log in", response.status_code == 302)
    client.get("/timer")  # renders a page, which creates this session's CSRF token
    return client


def start(client, body):
    return api(client, "POST", "/api/sessions/start", body)


def act(client, session_id, action, body=None, token="auto"):
    return api(client, "POST", f"/api/sessions/{session_id}/{action}", body, token)


# ===========================================================================
# Sections
# ===========================================================================

def section_auth(c):
    print("\n[2] Authentication (logged out)")
    anonymous = c.app.test_client()
    status, data = api(anonymous, "GET", "/api/sessions/current")
    check("GET /api/sessions/current returns 401 JSON",
          status == 401 and data is not None and data["status"] == "error")

    anonymous.get("/login")  # gives this client a valid CSRF token
    for label, url, body in [
        ("start", "/api/sessions/start", {"activity_id": 1, "target_minutes": 25}),
        ("pause", "/api/sessions/1/pause", None),
        ("resume", "/api/sessions/1/resume", None),
        ("complete", "/api/sessions/1/complete", {"notes": "x"}),
        ("cancel", "/api/sessions/1/cancel", None),
    ]:
        status, data = api(anonymous, "POST", url, body)
        check(f"logged out: {label} returns 401 JSON",
              status == 401 and data is not None and data["status"] == "error")

    fresh = c.app.test_client()
    status, _ = api(fresh, "POST", "/api/sessions/start", {"activity_id": 1}, token=None)
    check("logged out, no CSRF token: start is rejected (400 or 401)", status in (400, 401))
    check("no session rows were created by logged-out requests", count_rows(c.app) == 0)


def section_csrf(c):
    print("\n[3] CSRF protection (logged in)")
    body = {"activity_id": 1, "target_minutes": 25}
    status, data = api(c.alpha, "POST", "/api/sessions/start", body, token=None)
    check("missing CSRF token is rejected (400 JSON)",
          status == 400 and data is not None and data["status"] == "error")
    status, data = api(c.alpha, "POST", "/api/sessions/start", body, token="not-the-token")
    check("wrong CSRF token is rejected (400 JSON)", status == 400)
    check("rejected requests created no session", open_count(c.app, c.alpha_id) == 0)
    status, data = api(c.alpha, "POST", "/api/sessions/start", body)
    check("valid CSRF token allows the request (201)", status == 201)
    act(c.alpha, sess_of(data).get("id", 0), "cancel")


def section_start(c):
    print("\n[4] Starting sessions")
    today = date.today().isoformat()

    status, data = start(c.alpha, {"activity_id": 1, "target_minutes": 25,
                                   "session_date": today, "user_id": c.beta_id})
    s = sess_of(data)
    sid = s.get("id")
    check("default activity: 201 + ok", status == 201 and data["status"] == "ok")
    check("response: active, right activity, title and target",
          s.get("status") == "active" and s.get("activity_id") == 1
          and s.get("title") == "Read 20 Pages of a Physical Book"
          and s.get("target_minutes") == 25)
    check("response: elapsed starts near 0", near(s.get("elapsed_seconds"), 0))
    row = row_of(c.app, sid) or {}
    check("database row: owner is the logged-in user (user_id in body ignored)",
          row.get("user_id") == c.alpha_id)
    check("database row: status, target and date saved",
          row.get("status") == "active" and row.get("target_minutes") == 25
          and row.get("session_date") == today)
    check("database row: zero totals and no end/pause times",
          row.get("duration_seconds") == 0 and row.get("paused_seconds") == 0
          and row.get("ended_at") is None and row.get("paused_at") is None)
    started_ok = False
    if row.get("started_at"):
        started_ok = abs((now_utc() - parse_time(row["started_at"])).total_seconds()) <= 5
    check("database row: started_at is a UTC time close to now", started_ok)

    status, data = start(c.alpha, {"activity_id": 2, "target_minutes": 15})
    check("second start while one is open: 409 with the open session",
          status == 409 and sess_of(data).get("id") == sid)
    check("still exactly one open session", open_count(c.app, c.alpha_id) == 1)
    act(c.alpha, sid, "cancel")

    status, data = start(c.alpha, {"activity_id": c.alpha_custom, "target_minutes": 15})
    s = sess_of(data)
    check("own custom activity: 201 and its title",
          status == 201 and s.get("title") == "ALPHA_CUSTOM_READING"
          and s.get("activity_id") == c.alpha_custom)
    act(c.alpha, s.get("id", 0), "cancel")

    status, data = start(c.alpha, {"activity_id": None,
                                   "custom_activity_name": "  Practice   guitar  ",
                                   "target_minutes": 0})
    s = sess_of(data)
    row = row_of(c.app, s.get("id", 0)) or {}
    check("manual name: 201, trimmed and spaces collapsed",
          status == 201 and row.get("custom_activity_name") == "Practice guitar"
          and s.get("title") == "Practice guitar" and s.get("activity_id") is None)
    check("stopwatch: NULL in database, 0 in the API",
          row.get("target_minutes") is None and s.get("target_minutes") == 0)
    act(c.alpha, s.get("id", 0), "cancel")

    status, data = start(c.alpha, {"custom_activity_name": "   ", "target_minutes": 10})
    s = sess_of(data)
    check("blank manual name falls back to the default name",
          status == 201 and s.get("title") == "Free Offline Focus")
    act(c.alpha, s.get("id", 0), "cancel")

    yesterday = (date.today() - timedelta(days=1)).isoformat()
    for label, given, expected in [
        ("garbage date falls back to today", "garbage", today),
        ("far-away date falls back to today", "2000-01-01", today),
        ("yesterday's date is accepted", yesterday, yesterday),
    ]:
        status, data = start(c.alpha, {"activity_id": 3, "session_date": given})
        s = sess_of(data)
        row = row_of(c.app, s.get("id", 0)) or {}
        check(label, status == 201 and row.get("session_date") == expected)
        act(c.alpha, s.get("id", 0), "cancel")


def section_start_invalid(c):
    print("\n[5] Invalid start requests")
    bad = [
        ("unknown activity id", {"activity_id": 9999, "target_minutes": 25}, 404),
        ("another user's private activity", {"activity_id": c.beta_custom, "target_minutes": 25}, 404),
        ("non-numeric activity id", {"activity_id": "abc"}, 400),
        ("boolean activity id", {"activity_id": True}, 400),
        ("negative activity id", {"activity_id": -1}, 400),
        ("zero activity id", {"activity_id": 0}, 400),
        ("huge activity id", {"activity_id": 10 ** 30}, 400),
        ("target above 480", {"activity_id": 1, "target_minutes": 481}, 400),
        ("negative target", {"activity_id": 1, "target_minutes": -5}, 400),
        ("target sent as text", {"activity_id": 1, "target_minutes": "25"}, 400),
        ("fractional target", {"activity_id": 1, "target_minutes": 12.5}, 400),
        ("custom name too long", {"custom_activity_name": "a" * 81}, 400),
        ("custom name not text", {"custom_activity_name": 123}, 400),
    ]
    for label, body, expected in bad:
        status, data = start(c.alpha, body)
        check(f"rejected ({expected}): {label}",
              status == expected and data is not None and data["status"] == "error")

    status, data = api(c.alpha, "POST", "/api/sessions/start", [1, 2])
    check("rejected (400): body is a JSON list", status == 400)
    response = c.alpha.post("/api/sessions/start", data="plain text",
                            headers={"X-CSRFToken": token_for(c.alpha)})
    check("rejected (400): body is not JSON", response.status_code == 400)

    _, data = start(c.alpha, {"activity_id": c.beta_custom})
    check("other user's activity gives the same message as a missing one",
          data["message"] == start(c.alpha, {"activity_id": 9999})[1]["message"])
    check("no invalid request created a session", count_rows(c.app) == 0)


def section_flow(c):
    print("\n[6] Current session, pause, resume, complete (paused session)")
    today = date.today().isoformat()

    status, data = api(c.alpha, "GET", "/api/sessions/current")
    check("no open session: 200 with session null",
          status == 200 and data["status"] == "ok" and data.get("session", "missing") is None)

    _, data = start(c.alpha, {"activity_id": 1, "target_minutes": 25, "session_date": today})
    sid = sess_of(data)["id"]
    db_run(c.app, "UPDATE offline_sessions SET started_at = ? WHERE id = ?", (ago(600), sid))

    status, data = api(c.alpha, "GET", "/api/sessions/current")
    s = sess_of(data)
    check("current returns the active session",
          status == 200 and s.get("id") == sid and s.get("status") == "active"
          and s.get("target_minutes") == 25)
    check("current: elapsed is about 600 seconds", near(s.get("elapsed_seconds"), 600))
    status, data = api(c.beta, "GET", "/api/sessions/current")
    check("another user's current is empty (session not exposed)",
          status == 200 and data.get("session", "missing") is None)

    status, data = act(c.alpha, sid, "pause", token=None)
    check("pause without CSRF token is rejected (400)", status == 400)
    check("session is still active after the rejected pause",
          (row_of(c.app, sid) or {}).get("status") == "active")

    status, data = act(c.alpha, sid, "pause")
    s = sess_of(data)
    row = row_of(c.app, sid) or {}
    check("pause: 200, status paused, paused_at set",
          status == 200 and s.get("status") == "paused" and s.get("paused_at") is not None
          and row.get("status") == "paused" and row.get("paused_at") is not None)
    check("pause: elapsed time is about 600 seconds", near(s.get("elapsed_seconds"), 600))
    status, data = act(c.alpha, sid, "pause")
    check("pausing an already-paused session: 409", status == 409 and data["status"] == "error")
    status, data = api(c.alpha, "GET", "/api/sessions/current")
    check("current returns the paused session",
          sess_of(data).get("id") == sid and sess_of(data).get("status") == "paused")

    # Make it look like: started 600s ago, paused 300s ago.
    db_run(c.app, "UPDATE offline_sessions SET started_at = ?, paused_at = ? WHERE id = ?",
           (ago(600), ago(300), sid))
    _, data = api(c.alpha, "GET", "/api/sessions/current")
    s = sess_of(data)
    check("paused: elapsed is frozen at about 300", near(s.get("elapsed_seconds"), 300))
    check("paused: open pause counted, about 300 paused",
          near(s.get("total_paused_seconds"), 300))

    status, data = act(c.alpha, sid, "resume")
    s = sess_of(data)
    row = row_of(c.app, sid) or {}
    check("resume: 200, status active, paused_at cleared",
          status == 200 and s.get("status") == "active" and row.get("paused_at") is None)
    check("resume: paused_seconds saved as about 300 in the database",
          near(row.get("paused_seconds"), 300))
    check("resume: elapsed is about 300 (600 - 300 paused)", near(s.get("elapsed_seconds"), 300))
    status, data = act(c.alpha, sid, "resume")
    check("resuming an active session: 409", status == 409 and data["status"] == "error")

    act(c.alpha, sid, "pause")
    db_run(c.app, "UPDATE offline_sessions SET paused_at = ? WHERE id = ?", (ago(50), sid))
    _, data = api(c.alpha, "GET", "/api/sessions/current")
    s = sess_of(data)
    check("second pause: elapsed about 250", near(s.get("elapsed_seconds"), 250))
    check("second pause: total paused about 350 (300 + 50)",
          near(s.get("total_paused_seconds"), 350))

    status, _ = act(c.alpha, sid, "complete", {"notes": "x"}, token=None)
    check("complete without CSRF token is rejected (400)", status == 400)
    cheat = {"notes": "Felt great", "duration_seconds": 99999, "paused_seconds": 0,
             "status": "cancelled", "user_id": c.beta_id, "ended_at": "2000-01-01T00:00:00+00:00"}
    status, data = act(c.alpha, sid, "complete", cheat)
    s = sess_of(data)
    row = row_of(c.app, sid) or {}
    check("complete a paused session: 200 and status completed",
          status == 200 and s.get("status") == "completed" and row.get("status") == "completed")
    check("duration comes from the server (about 250), not the browser's 99999",
          near(row.get("duration_seconds"), 250))
    check("paused time includes the open pause (about 350)",
          near(row.get("paused_seconds"), 350))
    check("notes saved; end time set; pause cleared; owner unchanged",
          row.get("notes") == "Felt great" and row.get("ended_at") is not None
          and row.get("ended_at") != "2000-01-01T00:00:00+00:00"
          and row.get("paused_at") is None and row.get("user_id") == c.alpha_id)

    saved = row.get("duration_seconds")
    for label, action, body in [("complete", "complete", {"notes": "again"}),
                                ("pause", "pause", None), ("resume", "resume", None),
                                ("cancel", "cancel", None)]:
        status, data = act(c.alpha, sid, action, body)
        check(f"{label} on a completed session: 409", status == 409 and data["status"] == "error")
    check("completed session was not changed by those requests",
          (row_of(c.app, sid) or {}).get("duration_seconds") == saved
          and (row_of(c.app, sid) or {}).get("notes") == "Felt great")

    with c.app.app_context():
        totals = session_model.get_completed_totals(c.alpha_id)
        count, total = totals["session_count"], totals["total_seconds"]
        listed = [r["id"] for r in session_model.list_user_sessions(c.alpha_id)]
        day_seconds = session_model.get_completed_seconds_for_date(c.alpha_id, today)
    check("completed session counts in get_completed_totals",
          count == 1 and total == saved)
    check("completed session is in list_user_sessions", listed == [sid])
    check("completed session counts for today's date", day_seconds == saved)
    check("open-session count is back to 0", open_count(c.app, c.alpha_id) == 0)
    c.first_completed = sid


def section_active_complete(c):
    print("\n[7] Completing an ACTIVE session")
    today = date.today().isoformat()
    _, data = start(c.alpha, {"activity_id": 7, "target_minutes": 30, "session_date": today})
    sid = sess_of(data)["id"]
    db_run(c.app, "UPDATE offline_sessions SET started_at = ? WHERE id = ?", (ago(300), sid))

    status, _ = act(c.alpha, sid, "complete", {"notes": "x" * 1001})
    check("notes over 1000 characters: 400", status == 400)
    status, _ = act(c.alpha, sid, "complete", {"notes": 123})
    check("notes that are not text: 400", status == 400)
    check("session still active after bad notes",
          (row_of(c.app, sid) or {}).get("status") == "active")

    status, data = act(c.alpha, sid, "complete", {"duration_seconds": 5})
    row = row_of(c.app, sid) or {}
    check("complete an active session: 200 and completed",
          status == 200 and row.get("status") == "completed")
    check("duration is about 300 (browser's 5 ignored)", near(row.get("duration_seconds"), 300))
    check("no pauses: paused_seconds is 0", row.get("paused_seconds") == 0)
    check("no notes sent: notes is NULL", row.get("notes") is None)
    with c.app.app_context():
        count = session_model.get_completed_totals(c.alpha_id)["session_count"]
    check("two completed sessions now counted", count == 2)


def section_discard(c):
    print("\n[8] Discarding sessions")
    with c.app.app_context():
        before = dict(session_model.get_completed_totals(c.alpha_id))

    _, data = start(c.alpha, {"activity_id": 4, "target_minutes": 20})
    sid = sess_of(data)["id"]
    status, data = act(c.alpha, sid, "cancel")
    row = row_of(c.app, sid) or {}
    check("cancel an active session: 200 and cancelled",
          status == 200 and sess_of(data).get("status") == "cancelled"
          and row.get("status") == "cancelled" and row.get("ended_at") is not None)

    _, data = start(c.alpha, {"activity_id": 4, "target_minutes": 20})
    sid2 = sess_of(data)["id"]
    act(c.alpha, sid2, "pause")
    status, data = act(c.alpha, sid2, "cancel")
    check("cancel a paused session: 200 and cancelled",
          status == 200 and (row_of(c.app, sid2) or {}).get("status") == "cancelled")

    status, data = act(c.alpha, sid2, "cancel")
    check("cancelling twice: 409", status == 409)
    status, data = act(c.alpha, sid2, "complete", {"notes": "x"})
    check("completing a cancelled session: 409", status == 409)
    status, _ = act(c.alpha, 99999, "cancel")
    check("cancelling an unknown id: 404", status == 404)
    status, _ = act(c.alpha, 99999999999999999999999, "cancel")
    check("cancelling a huge id: 404, no crash", status == 404)
    status, _ = act(c.alpha, "abc", "cancel")
    check("cancelling a non-numeric id: 404", status == 404)

    with c.app.app_context():
        after = dict(session_model.get_completed_totals(c.alpha_id))
        listed = [r["id"] for r in session_model.list_user_sessions(c.alpha_id)]
    check("cancelled sessions do not count as completed", before == after)
    check("cancelled sessions are not in the history list", sid not in listed and sid2 not in listed)


def section_ownership(c):
    print("\n[9] Session ownership (alpha vs beta)")
    _, data = start(c.alpha, {"activity_id": 5, "target_minutes": 15})
    a_sid = sess_of(data)["id"]

    status, data = start(c.beta, {"activity_id": 2, "target_minutes": 15})
    b_sid = sess_of(data).get("id")
    check("beta can start a session while alpha has one open (201)",
          status == 201 and b_sid is not None and b_sid != a_sid)
    _, data = api(c.beta, "GET", "/api/sessions/current")
    check("beta's current is beta's own session", sess_of(data).get("id") == b_sid)
    _, data = api(c.alpha, "GET", "/api/sessions/current")
    check("alpha's current is still alpha's own session", sess_of(data).get("id") == a_sid)
    status, _ = start(c.beta, {"activity_id": c.alpha_custom})
    check("beta cannot use alpha's private activity (404)", status == 404)

    def beta_attacks(label_suffix, expected_status):
        for action, body in [("pause", None), ("resume", None),
                             ("complete", {"notes": "hacked"}), ("cancel", None)]:
            status, _ = act(c.beta, a_sid, action, body)
            check(f"beta cannot {action} alpha's session{label_suffix} (404)", status == 404)
        row = row_of(c.app, a_sid) or {}
        check(f"alpha's session unchanged after attacks{label_suffix}",
              row.get("status") == expected_status and row.get("notes") is None
              and row.get("user_id") == c.alpha_id)

    beta_attacks(" (active)", "active")
    act(c.alpha, a_sid, "pause")
    beta_attacks(" (paused)", "paused")

    status, data = act(c.beta, b_sid, "complete", {"notes": "beta done"})
    check("beta can complete beta's own session", status == 200)
    check("alpha's session is unaffected by beta completing",
          (row_of(c.app, a_sid) or {}).get("status") == "paused")
    act(c.alpha, a_sid, "cancel")
    check("no open sessions are left for alpha or beta",
          open_count(c.app, c.alpha_id) == 0 and open_count(c.app, c.beta_id) == 0)


def section_pages(c):
    print("\n[10] Pages and earlier features still work")
    for path in ["/dashboard", "/activities", "/timer", "/challenges", "/history", "/stats"]:
        check(f"logged in: {path} returns 200", c.alpha.get(path).status_code == 200)

    html = c.alpha.get("/timer").get_data(as_text=True)
    token = token_for(c.alpha)
    check("timer page lists 18 defaults + alpha's custom + 'custom' (20 options)",
          html.count('<option value="') == 20)
    check("timer page shows alpha's custom activity", "ALPHA_CUSTOM_READING" in html)
    check("timer page hides beta's custom activity", "BETA_PRIVATE_WALK" not in html)
    check("timer page carries the CSRF token for the script",
          f'data-csrf-token="{token}"' in html)
    check("timer page no longer loads sample-data.js", "sample-data.js" not in html)
    check("timer page still loads timer.js", "js/timer.js" in html)
    check("timer page keeps the summary modal ids",
          all(i in html for i in ["timer-summary-modal", "summary-notes", "btn-save-summary"]))

    html = c.alpha.get("/timer?activityId=5").get_data(as_text=True)
    check("?activityId=5 preselects activity 5",
          re.search(r'<option value="5"[^>]*\sselected', html) is not None
          and 'data-preselected="5"' in html)
    html = c.alpha.get("/timer?activityId=custom").get_data(as_text=True)
    check("?activityId=custom preselects the custom option",
          re.search(r'<option value="custom"[^>]*\sselected', html) is not None)
    html = c.alpha.get("/timer?activityId=9999").get_data(as_text=True)
    check("unknown ?activityId is ignored with a message",
          'data-preselected=""' in html and "That activity is not available" in html)
    html = c.alpha.get(f"/timer?activityId={c.beta_custom}").get_data(as_text=True)
    check("another user's ?activityId is ignored with a message",
          'data-preselected=""' in html and "BETA_PRIVATE_WALK" not in html
          and "That activity is not available" in html)

    with c.app.app_context():
        check("list_activities still returns 19 for alpha",
              len(activity_model.list_activities(user_id=c.alpha_id)) == 19)
        dash = build_dashboard(user_model.get_user_by_id(c.alpha_id), date.today())
        check("dashboard service counts the 2 completed timer sessions",
              dash["session_count"] == 2)
    html = c.alpha.get("/dashboard").get_data(as_text=True)
    check("dashboard page shows '2 completed sessions'", "2 completed sessions" in html)


def main():
    app = create_app("testing")
    dev_db = Path(app.config["DATABASE_PATH"]).resolve()
    dev_before = fingerprint(dev_db)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        test_db = Path(tmp) / "test_timer.db"
        app.config["DATABASE_PATH"] = str(test_db)
        if test_db.resolve() == dev_db:
            print("Refusing to run: test database equals development database.")
            sys.exit(2)
        print(f"Using temporary database: {test_db}")
        print(f"(Development database untouched: {dev_db})")

        with app.app_context():
            init_db()
            seed_db()
            pw = generate_password_hash(PASSWORD)
            alpha_id = user_model.create_user("alpha_user", "alpha@example.com", pw)
            beta_id = user_model.create_user("beta_user", "beta@example.com", pw)
            reading = activity_model.get_category_by_slug("reading")["id"]
            exercise = activity_model.get_category_by_slug("exercise")["id"]
            alpha_custom = activity_model.create_custom_activity(
                alpha_id, reading, "ALPHA_CUSTOM_READING", "Alpha only", 10)
            beta_custom = activity_model.create_custom_activity(
                beta_id, exercise, "BETA_PRIVATE_WALK", "Beta only", 40)

        print("\n[1] Database safety (start)")
        check("temporary database is not the development database",
              test_db.resolve() != dev_db)

        alpha = login(app, "alpha_user")
        beta = login(app, "beta_user")
        c = SimpleNamespace(app=app, alpha=alpha, beta=beta, alpha_id=alpha_id,
                            beta_id=beta_id, alpha_custom=alpha_custom,
                            beta_custom=beta_custom, first_completed=None)

        section_auth(c)
        section_csrf(c)
        section_start(c)
        section_start_invalid(c)
        section_flow(c)
        section_active_complete(c)
        section_discard(c)
        section_ownership(c)
        section_pages(c)

        print("\n[11] Database safety (end)")
        with app.app_context():
            names = {r["name"] for r in get_db().execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")}
            index = get_db().execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'index' "
                "AND name = 'idx_one_open_session_per_user'").fetchone()
        check("schema still has exactly the six tables", names == EXPECTED_TABLES)
        check("one-open-session index still exists", index is not None)

    check("development database file was not modified", fingerprint(dev_db) == dev_before)

    print(f"\nRESULT: {results['passed']} passed, {results['failed']} failed")
    sys.exit(1 if results["failed"] else 0)


if __name__ == "__main__":
    main()