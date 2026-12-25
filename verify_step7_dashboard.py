"""Step 7a verification: dashboard integration (temporary DB only).

Creates several users with known sessions, then checks each user's dashboard
and that no user can see another user's data. Also confirms the development
database file was not touched.
Run with:  .\\.venv\\Scripts\\python.exe verify_step7_dashboard.py
"""

import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from markupsafe import escape
from werkzeug.security import generate_password_hash

from app import create_app
from app.db import get_db, init_db, seed_db
from app.models import activity as activity_model
from app.models import challenge as challenge_model
from app.models import session as session_model
from app.models import user as user_model
from app.services.dashboard_service import build_dashboard, format_duration

results = {"passed": 0, "failed": 0}
PASSWORD = "CorrectHorse9!"


def check(name, condition):
    if condition:
        results["passed"] += 1
        print(f"  PASS  {name}")
    else:
        results["failed"] += 1
        print(f"  FAIL  {name}")


def fingerprint(path):
    """(size, modified-time) of a file, or None if it does not exist."""
    path = Path(path)
    if not path.exists():
        return None
    info = path.stat()
    return (info.st_size, info.st_mtime_ns)


def add_completed(user_id, day, clock, seconds, activity_id=None, custom=None):
    started = f"{day.isoformat()}T{clock}:00+00:00"
    sid = session_model.create_session(
        user_id, started, day.isoformat(),
        activity_id=activity_id, custom_activity_name=custom)
    session_model.complete_session(sid, user_id, seconds, 0, started, None)


def set_duration(session_id, seconds):
    db = get_db()
    db.execute("UPDATE offline_sessions SET duration_seconds = ? WHERE id = ?",
               (seconds, session_id))
    db.commit()


def seed_users(app, today):
    """Create four users with known data. Returns their ids."""
    yesterday = today - timedelta(days=1)
    two_days = today - timedelta(days=2)
    pw = generate_password_hash(PASSWORD)
    with app.app_context():
        alpha = user_model.create_user("alpha_user", "alpha@example.com", pw)
        beta = user_model.create_user("beta_user", "beta@example.com", pw)
        gamma = user_model.create_user("gamma_user", "gamma@example.com", pw)
        delta = user_model.create_user("delta_user", "delta@example.com", pw)

        # alpha: goal 60, streak 4/9, completed 1800+900+2700+300 = 5700s
        user_model.update_streak(alpha, 4, 9, today.isoformat())
        add_completed(alpha, today, "10:00", 1800, activity_id=1)
        add_completed(alpha, today, "11:00", 900, custom="ALPHA_SECRET_SESSION")
        add_completed(alpha, yesterday, "09:00", 2700, activity_id=11)
        add_completed(alpha, two_days, "08:00", 300, custom="Old note run")
        # A cancelled and an open session must NOT count, even with seconds set.
        cancelled = session_model.create_session(
            alpha, f"{today.isoformat()}T12:00:00+00:00", today.isoformat(),
            custom_activity_name="Cancelled run")
        set_duration(cancelled, 600)
        session_model.cancel_session(alpha, alpha, "x") if False else None
        session_model.cancel_session(cancelled, alpha, "2026-01-01T00:00:00+00:00")
        open_one = session_model.create_session(
            alpha, f"{today.isoformat()}T13:00:00+00:00", today.isoformat(),
            custom_activity_name="Still running")
        set_duration(open_one, 9999)

        # beta: goal 30, nothing at all
        user_model.update_daily_goal(beta, 30)

        # gamma: only yesterday (nothing today)
        add_completed(gamma, yesterday, "09:00", 2700, custom="GAMMA_SECRET_SESSION")

        # delta: goal 30 and 45 minutes today (goes over the goal)
        user_model.update_daily_goal(delta, 30)
        add_completed(delta, today, "09:00", 2700, activity_id=7)
    return alpha, beta, gamma, delta


def login(app, username):
    client = app.test_client()
    client.get("/login")
    with client.session_transaction() as sess:
        token = sess["csrf_token"]
    response = client.post("/login", data={
        "csrf_token": token, "identity": username, "password": PASSWORD})
    check(f"{username} can log in", response.status_code == 302)
    return client


def page(client):
    response = client.get("/dashboard")
    return response.status_code, response.get_data(as_text=True)


def main():
    app = create_app("testing")
    dev_db = Path(app.config["DATABASE_PATH"]).resolve()
    dev_before = fingerprint(dev_db)
    today = date.today()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        test_db = Path(tmp) / "test_dashboard.db"
        app.config["DATABASE_PATH"] = str(test_db)
        if test_db.resolve() == dev_db:
            print("Refusing to run: test database equals development database.")
            sys.exit(2)
        print(f"Using temporary database: {test_db}")
        print(f"(Development database untouched: {dev_db})")

        with app.app_context():
            init_db()
            seed_db()
        alpha_id, beta_id, gamma_id, delta_id = seed_users(app, today)

        with app.app_context():
            activities = activity_model.list_activities()
            featured = activities[today.toordinal() % len(activities)]
            featured_title = str(escape(featured["title"]))
            featured_id = featured["id"]
            challenge = challenge_model.get_challenge_for_date(today.isoformat())
            challenge_title = str(escape(challenge["title"]))
            challenge_id = challenge["id"]

        print("\n[1] Helper functions")
        check("0 seconds -> '0m'", format_duration(0) == "0m")
        check("59 seconds -> '0m'", format_duration(59) == "0m")
        check("60 seconds -> '1m'", format_duration(60) == "1m")
        check("3600 seconds -> '1h 0m'", format_duration(3600) == "1h 0m")
        check("10500 seconds -> '2h 55m'", format_duration(10500) == "2h 55m")
        check("negative/None -> '0m'",
              format_duration(-5) == "0m" and format_duration(None) == "0m")

        print("\n[2] Logged-out access")
        anonymous = app.test_client()
        response = anonymous.get("/dashboard")
        check("logged out: /dashboard redirects to /login",
              response.status_code == 302 and "/login" in response.headers["Location"])

        print("\n[3] alpha_user: sessions today, yesterday and older")
        alpha = login(app, "alpha_user")
        status, html = page(alpha)
        check("dashboard loads (200)", status == 200)
        check("greeting shows alpha_user",
              '<span id="dash-welcome-name">alpha_user</span>' in html)
        check("no sample name 'Alex Rivera'", "Alex Rivera" not in html)
        check("today progress 45 / 60 min (completed sessions only)",
              "45 / 60 min" in html)
        check("progress is 75% and bar width matches",
              "75% of daily goal" in html and 'style="width: 75%;"' in html)
        check("streak 4 days / best 9 days",
              ">4 days</div>" in html and "Best: 9 days" in html)
        check("total time 1h 35m (cancelled and open sessions excluded)",
              ">1h 35m</div>" in html)
        check("4 completed sessions", ">4 completed sessions</div>" in html)
        check("recent list shows newest sessions",
              "ALPHA_SECRET_SESSION" in html)
        check("recent list is limited to 3 (oldest hidden)",
              "Old note run" not in html)
        check("custom session shows a 'Custom' badge", ">Custom</span>" in html)
        check("featured activity is today's pick",
              featured_title in html
              and f"/timer?activityId={featured_id}" in html)
        check("challenge title shown", challenge_title in html)
        check("challenge is Pending", 'badge-warning">Pending</span>' in html)

        with app.app_context():
            challenge_model.complete_challenge(
                alpha_id, challenge_id, today.isoformat(),
                datetime.now(timezone.utc).isoformat(timespec="seconds"))
        status, html = page(alpha)
        check("after completion: alpha challenge is Completed",
              'badge-success">Completed</span>' in html)

        print("\n[4] beta_user: brand-new account (no sessions at all)")
        beta = login(app, "beta_user")
        status, html = page(beta)
        check("dashboard loads (200)", status == 200)
        check("greeting shows beta_user",
              '<span id="dash-welcome-name">beta_user</span>' in html)
        check("shows 0 / 30 min and 0%",
              "0 / 30 min" in html and "0% of daily goal" in html
              and 'style="width: 0%;"' in html)
        check("shows 0 days / Best: 0 days",
              ">0 days</div>" in html and "Best: 0 days" in html)
        check("total time 0m and 0 completed sessions",
              'stat-card__value tabular-nums">0m</div>' in html
              and ">0 completed sessions</div>" in html)
        check("empty-state message for recent sessions",
              "No completed sessions yet" in html)
        check("daily challenge is still Pending for beta",
              'badge-warning">Pending</span>' in html)

        print("\n[5] gamma_user: activity yesterday only (nothing today)")
        gamma = login(app, "gamma_user")
        status, html = page(gamma)
        check("shows 0 / 60 min today", "0 / 60 min" in html)
        check("total time 45m and singular '1 completed session'",
              ">45m</div>" in html and ">1 completed session</div>" in html)
        check("session is labelled Yesterday",
              "GAMMA_SECRET_SESSION" in html and ">Yesterday</div>" in html)

        print("\n[6] delta_user: over the daily goal")
        delta = login(app, "delta_user")
        status, html = page(delta)
        check("45 / 30 min is capped at 100%",
              "45 / 30 min" in html and "100% of daily goal" in html
              and 'style="width: 100%;"' in html)

        print("\n[7] Users cannot see each other's data")
        _, alpha_html = page(alpha)
        _, beta_html = page(beta)
        _, gamma_html = page(gamma)
        _, delta_html = page(delta)
        check("beta page has none of alpha's data",
              "alpha_user" not in beta_html and "ALPHA_SECRET_SESSION" not in beta_html
              and "1h 35m" not in beta_html)
        check("gamma page has none of alpha's data",
              "alpha_user" not in gamma_html and "ALPHA_SECRET_SESSION" not in gamma_html)
        check("delta page has none of alpha's or gamma's data",
              "ALPHA_SECRET_SESSION" not in delta_html
              and "GAMMA_SECRET_SESSION" not in delta_html)
        check("alpha page has none of gamma's or beta's data",
              "GAMMA_SECRET_SESSION" not in alpha_html and "beta_user" not in alpha_html)

        print("\n[8] Service-level checks")
        with app.app_context():
            alpha_row = user_model.get_user_by_id(alpha_id)
            future = build_dashboard(alpha_row, date(2099, 1, 1))
            check("a day with no activity shows 0 minutes and 0%",
                  future["today_minutes"] == 0 and future["goal_pct"] == 0)
            check("totals do not depend on the date",
                  future["session_count"] == 4 and future["total_time"] == "1h 35m")
            check("session counts for each user are separate",
                  build_dashboard(user_model.get_user_by_id(beta_id), today)["session_count"] == 0)

    print("\n[9] Development database safety")
    check("development database file was not modified",
          fingerprint(dev_db) == dev_before)

    print(f"\nRESULT: {results['passed']} passed, {results['failed']} failed")
    sys.exit(1 if results["failed"] else 0)


if __name__ == "__main__":
    main()