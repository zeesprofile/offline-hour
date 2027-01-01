"""Step 9 verification: Daily Challenges (temporary DB only).

Uses the real page and API through a Flask test client. The browser script
(challenges.js) cannot run here, so use the manual checklist for it.
Run with:  .\\.venv\\Scripts\\python.exe verify_step9_challenges.py
"""

import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

from markupsafe import escape
from werkzeug.security import generate_password_hash

from app import create_app
from app.db import get_db, init_db, seed_db
from app.models import challenge as challenge_model
from app.models import user as user_model

results = {"passed": 0, "failed": 0}
PASSWORD = "CorrectHorse9!"
ROW = 'class="challenge-row"'
DONE = 'badge-success">Completed</span>'
MISSED = 'badge-neutral">Missed</span>'
PENDING_LOG = 'badge-neutral">Pending</span>'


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


def db_count(app, user_id):
    with app.app_context():
        row = get_db().execute(
            "SELECT COUNT(*) AS n FROM user_challenge_completions WHERE user_id = ?",
            (user_id,)).fetchone()
        return row["n"]


def db_rows(app, user_id):
    with app.app_context():
        rows = get_db().execute(
            "SELECT * FROM user_challenge_completions WHERE user_id = ?",
            (user_id,)).fetchall()
        return [dict(r) for r in rows]


def token_for(client):
    with client.session_transaction() as sess:
        return sess.get("csrf_token")


def toggle(client, body=None, token="auto"):
    headers = {}
    if token == "auto":
        token = token_for(client)
    if token:
        headers["X-CSRFToken"] = token
    options = {"method": "POST", "headers": headers}
    if body is not None:
        options["json"] = body
    response = client.open("/api/challenges/today/toggle", **options)
    return response.status_code, response.get_json(silent=True)


def login(app, username):
    client = app.test_client()
    client.get("/login")
    with client.session_transaction() as sess:
        token = sess["csrf_token"]
    response = client.post("/login", data={
        "csrf_token": token, "identity": username, "password": PASSWORD})
    check(f"{username} can log in", response.status_code == 302)
    client.get("/challenges")  # creates this session's CSRF token
    return client


def page(client, url="/challenges"):
    response = client.get(url)
    return response.status_code, response.get_data(as_text=True)


def main():
    app = create_app("testing")
    dev_db = Path(app.config["DATABASE_PATH"]).resolve()
    dev_before = fingerprint(dev_db)
    today = date.today()
    today_text = today.isoformat()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        test_db = Path(tmp) / "test_challenges.db"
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
            todays = challenge_model.get_challenge_for_date(today_text)
            today_id = todays["id"]
            today_title = str(escape(todays["title"]))
            ids_by_offset = {
                n: challenge_model.get_challenge_for_date(
                    (today - timedelta(days=n)).isoformat())["id"]
                for n in range(0, 9)
            }

        print("\n[1] Logged-out access")
        anonymous = app.test_client()
        response = anonymous.get("/challenges")
        check("logged out: /challenges redirects to /login",
              response.status_code == 302 and "/login" in response.headers["Location"])
        anonymous.get("/login")  # gives this client a valid CSRF token
        status, data = toggle(anonymous)
        check("logged out: toggle API returns 401 JSON",
              status == 401 and data is not None and data["status"] == "error")
        status, _ = toggle(app.test_client(), token=None)
        check("logged out, no token: toggle is rejected (400 or 401)", status in (400, 401))

        alpha = login(app, "alpha_user")
        beta = login(app, "beta_user")

        print("\n[2] CSRF and methods")
        status, data = toggle(alpha, token=None)
        check("missing CSRF token: 400 JSON",
              status == 400 and data is not None and data["status"] == "error")
        status, _ = toggle(alpha, token="wrong-token")
        check("wrong CSRF token: 400", status == 400)
        check("rejected requests created no completion", db_count(app, alpha_id) == 0)
        check("GET on the toggle endpoint is not allowed (405)",
              alpha.get("/api/challenges/today/toggle").status_code == 405)

        print("\n[3] Page before any completion")
        status, html = page(alpha)
        check("page loads (200)", status == 200)
        check("today's challenge title from the database is shown", today_title in html)
        check("status badge is Pending",
              'id="challenge-status-badge" class="badge badge-warning">Pending</span>' in html)
        check("button says 'Mark Challenge Complete'", ">Mark Challenge Complete</button>" in html)
        check("count badge says '0 of 7 days'", ">0 of 7 days</span>" in html)
        check("log has 7 rows", html.count(ROW) == 7)
        check("log: 1 pending (today) and 6 missed",
              html.count(PENDING_LOG) == 1 and html.count(MISSED) == 6)
        check("log labels include Today and Yesterday",
              "Today ·" in html and "Yesterday ·" in html and "6 days ago ·" in html)
        check("page no longer loads sample-data.js", "sample-data.js" not in html)
        check("page loads challenges.js", "js/challenges.js" in html)
        check("page carries the CSRF token for the script",
              f'data-csrf-token="{token_for(alpha)}"' in html)

        print("\n[4] Complete and undo (alpha)")
        status, data = toggle(alpha)
        check("toggle on: 200, completed true, count 1 of 7",
              status == 200 and data["status"] == "ok" and data["completed"] is True
              and data["completed_count"] == 1 and data["total_days"] == 7)
        rows = db_rows(app, alpha_id)
        check("one database row: right user, challenge and date",
              len(rows) == 1 and rows[0]["user_id"] == alpha_id
              and rows[0]["challenge_id"] == today_id
              and rows[0]["completed_date"] == today_text
              and rows[0]["completed_at"])
        status, html = page(alpha)
        check("page shows 'Completed Today' and 'Undo Completion'",
              'badge-success">Completed Today</span>' in html
              and ">Undo Completion</button>" in html)
        check("page shows '1 of 7 days' and today's log row completed",
              ">1 of 7 days</span>" in html and html.count(DONE) == 1
              and html.count(PENDING_LOG) == 0)
        _, dash = page(alpha, "/dashboard")
        check("dashboard shows today's challenge Completed for alpha", DONE in dash)

        status, data = toggle(alpha)
        check("toggle again (undo): completed false, count 0",
              status == 200 and data["completed"] is False and data["completed_count"] == 0)
        check("undo removed the row", db_count(app, alpha_id) == 0)
        toggle(alpha)
        toggle(alpha)
        toggle(alpha)
        check("odd number of toggles leaves exactly one row", db_count(app, alpha_id) == 1)
        with app.app_context():
            again = challenge_model.complete_challenge(
                alpha_id, today_id, today_text, "2099-01-01T00:00:00+00:00")
        check("model refuses a duplicate completion", again is False
              and db_count(app, alpha_id) == 1)
        toggle(alpha)
        check("back to no completion", db_count(app, alpha_id) == 0)

        print("\n[5] Browser-supplied values are ignored")
        other_id = ids_by_offset[1]
        status, data = toggle(alpha, {"challenge_id": other_id, "date": "2000-01-01",
                                      "user_id": beta_id, "completed": False})
        rows = db_rows(app, alpha_id)
        check("row uses today's challenge, today's date and alpha's id",
              status == 200 and len(rows) == 1 and rows[0]["challenge_id"] == today_id
              and rows[0]["completed_date"] == today_text
              and rows[0]["user_id"] == alpha_id)
        check("beta got nothing from alpha's request", db_count(app, beta_id) == 0)
        toggle(alpha)
        check("undo again returns to zero rows", db_count(app, alpha_id) == 0)

        print("\n[6] 7-day log with past completions")
        with app.app_context():
            add = challenge_model.complete_challenge
            add(alpha_id, ids_by_offset[1], (today - timedelta(days=1)).isoformat(), "x")
            add(alpha_id, ids_by_offset[3], (today - timedelta(days=3)).isoformat(), "x")
            # Wrong challenge for that day: must NOT count as completed.
            add(alpha_id, ids_by_offset[1], (today - timedelta(days=2)).isoformat(), "x")
            # Older than the 7-day window: must not count.
            add(alpha_id, ids_by_offset[8], (today - timedelta(days=8)).isoformat(), "x")
        status, html = page(alpha)
        check("2 completed, 4 missed, 1 pending in the log",
              html.count(DONE) == 2 and html.count(MISSED) == 4
              and html.count(PENDING_LOG) == 1)
        check("count badge says '2 of 7 days'", ">2 of 7 days</span>" in html)
        status, data = toggle(alpha)
        check("completing today makes it 3 of 7", data["completed_count"] == 3)
        status, data = toggle(alpha)
        check("undoing today makes it 2 of 7 (past days untouched)",
              data["completed_count"] == 2 and db_count(app, alpha_id) == 4)

        print("\n[7] Users cannot see each other's data")
        status, html = page(beta)
        check("beta: '0 of 7 days', nothing completed",
              ">0 of 7 days</span>" in html and html.count(DONE) == 0
              and html.count(MISSED) == 6)
        toggle(alpha)  # alpha completes today again
        status, html = page(beta)
        check("beta's page stays Pending after alpha completes today",
              'id="challenge-status-badge" class="badge badge-warning">Pending</span>' in html
              and html.count(DONE) == 0)
        _, beta_dash = page(beta, "/dashboard")
        check("beta's dashboard challenge is still Pending",
              'badge-warning">Pending</span>' in beta_dash and DONE not in beta_dash)
        status, data = toggle(beta)
        check("beta toggles own challenge: 1 of 7",
              status == 200 and data["completed"] is True and data["completed_count"] == 1)
        check("beta has 1 row; alpha still has 5 (4 past + today)",
              db_count(app, beta_id) == 1 and db_count(app, alpha_id) == 5)
        toggle(beta)
        check("beta undo does not touch alpha's rows",
              db_count(app, beta_id) == 0 and db_count(app, alpha_id) == 5)

        print("\n[8] Dashboard and challenges page agree")
        _, alpha_dash = page(alpha, "/dashboard")
        _, alpha_page = page(alpha)
        check("both show the same challenge title",
              today_title in alpha_dash and today_title in alpha_page)

        print("\n[9] Other pages still work")
        for path in ["/dashboard", "/activities", "/timer", "/history", "/stats"]:
            check(f"logged in: {path} returns 200", alpha.get(path).status_code == 200)

    print("\n[10] Development database safety")
    check("development database file was not modified", fingerprint(dev_db) == dev_before)

    print(f"\nRESULT: {results['passed']} passed, {results['failed']} failed")
    sys.exit(1 if results["failed"] else 0)


if __name__ == "__main__":
    main()