"""Step 6 verification script (temporary).

Tests registration, login, logout, CSRF protection and route protection
against a TEMPORARY database. The development database is never touched.
Run with:  .\\.venv\\Scripts\\python.exe verify_step6.py
"""

import sys
import tempfile
from pathlib import Path

from app import create_app
from app.db import get_db, init_db, seed_db
from app.models import user as user_model
from app.security import login_required

results = {"passed": 0, "failed": 0}

PROTECTED_PAGES = ["/dashboard", "/timer", "/activities", "/challenges", "/history", "/stats"]
PASSWORD = "CorrectHorse9!"


def check(name, condition):
    if condition:
        results["passed"] += 1
        print(f"  PASS  {name}")
    else:
        results["failed"] += 1
        print(f"  FAIL  {name}")


def db_one(app, sql, params=()):
    """Run one SELECT inside its own app context and return a dict (or None)."""
    with app.app_context():
        row = get_db().execute(sql, params).fetchone()
        return dict(row) if row else None


def user_count(app):
    return db_one(app, "SELECT COUNT(*) AS n FROM users")["n"]


def get_token(client):
    """Load a page so the session has a CSRF token, then read it."""
    client.get("/login")
    with client.session_transaction() as sess:
        token = sess.get("csrf_token")
    if token is None:  # a logged-in user is redirected away from /login
        client.get("/dashboard")
        with client.session_transaction() as sess:
            token = sess.get("csrf_token")
    return token


def post(client, url, data):
    """POST a form including a valid CSRF token."""
    data = dict(data)
    data["csrf_token"] = get_token(client)
    return client.post(url, data=data)


def reg_data(**overrides):
    data = {
        "username": "tester_one",
        "email": "Tester@Example.com",
        "daily_goal_minutes": "45",
        "password": PASSWORD,
        "confirm_password": PASSWORD,
    }
    data.update(overrides)
    return data


def session_has_user(client):
    with client.session_transaction() as sess:
        return "user_id" in sess


def check_public_and_protected(app):
    print("\n[1] Public pages and route protection")
    client = app.test_client()
    for path in ["/", "/health", "/login", "/register"]:
        check(f"logged out: {path} is public (200)", client.get(path).status_code == 200)
    for path in PROTECTED_PAGES:
        r = client.get(path)
        check(f"logged out: {path} redirects to /login",
              r.status_code == 302 and "/login" in r.headers["Location"])
    r = client.get("/dashboard", follow_redirects=True)
    check("redirect shows 'Please log in' message", b"Please log in to continue." in r.data)
    r = client.get("/api/_test_protected")
    check("logged out: /api route returns 401 JSON",
          r.status_code == 401 and r.get_json()["status"] == "error")
    r = client.post("/api/_test_post")
    check("POST to /api without CSRF token returns 400 JSON",
          r.status_code == 400 and r.get_json()["status"] == "error")


def check_csrf(app):
    print("\n[2] CSRF protection")
    client = app.test_client()
    r = client.post("/register", data=reg_data())
    check("POST /register without token is rejected",
          r.status_code == 302 and user_count(app) == 0)
    r = client.post("/register", data=reg_data(csrf_token="wrong-token"))
    check("POST /register with wrong token is rejected",
          r.status_code == 302 and user_count(app) == 0)
    r = client.post("/login", data={"identity": "x", "password": "y"})
    check("POST /login without token is rejected",
          r.status_code == 302 and not session_has_user(client))


def check_registration_validation(app):
    print("\n[3] Registration validation")
    client = app.test_client()
    cases = [
        ("short username", reg_data(username="ab"), b"Username must be 3-30"),
        ("username with bad characters", reg_data(username="bad name!"), b"Username must be 3-30"),
        ("invalid email", reg_data(email="not-an-email"), b"valid email address"),
        ("short password", reg_data(password="short", confirm_password="short"), b"at least 8"),
        ("password too long", reg_data(password="a" * 129, confirm_password="a" * 129), b"at most 128"),
        ("passwords do not match", reg_data(confirm_password="Different123!"), b"do not match"),
        ("tampered daily goal", reg_data(daily_goal_minutes="5"), b"valid daily goal"),
    ]
    for label, data, message in cases:
        r = post(client, "/register", data)
        check(f"rejected: {label}", r.status_code == 400 and message in r.data)
    check("no users were created by invalid forms", user_count(app) == 0)

    r = post(client, "/register", reg_data(email="not-an-email"))
    check("entered username is kept in the form", b'value="tester_one"' in r.data)
    check("password is never sent back in the page", PASSWORD.encode() not in r.data)


def check_register_and_pages(app):
    print("\n[4] Successful registration")
    client = app.test_client()
    r = post(client, "/register", reg_data())
    check("valid registration redirects to /dashboard",
          r.status_code == 302 and "/dashboard" in r.headers["Location"])

    user = db_one(app, "SELECT * FROM users WHERE username = ?", ("tester_one",))
    check("user row was created", user is not None)
    check("email stored in lowercase", user["email"] == "tester@example.com")
    check("daily goal saved from the form", user["daily_goal_minutes"] == 45)
    check("password is hashed, not stored as plain text",
          user["password_hash"] != PASSWORD and PASSWORD not in user["password_hash"]
          and user["password_hash"].startswith(("scrypt:", "pbkdf2:")))
    with client.session_transaction() as sess:
        check("session holds the new user's id", sess.get("user_id") == user["id"])

    r = client.get("/dashboard")
    check("logged in: /dashboard loads and shows username",
          r.status_code == 200 and b"tester_one" in r.data)
    for path in PROTECTED_PAGES:
        check(f"logged in: {path} returns 200", client.get(path).status_code == 200)
    r = client.get("/login")
    check("logged in: /login redirects to dashboard",
          r.status_code == 302 and "/dashboard" in r.headers["Location"])
    r = client.get("/register")
    check("logged in: /register redirects to dashboard",
          r.status_code == 302 and "/dashboard" in r.headers["Location"])

    print("\n[5] Duplicates")
    other = app.test_client()
    r = post(other, "/register", reg_data(email="other@example.com"))
    check("duplicate username is rejected", r.status_code == 400 and b"already taken" in r.data)
    r = post(other, "/register", reg_data(username="tester_two", email="TESTER@example.COM"))
    check("duplicate email (any case) is rejected",
          r.status_code == 400 and b"already exists" in r.data)
    check("still only one user", user_count(app) == 1)
    return client


def check_logout(app, client):
    print("\n[6] Logout")
    r = client.get("/logout")
    check("GET /logout is not allowed (405)", r.status_code == 405)
    r = client.post("/logout")
    check("POST /logout without token is rejected and keeps the session",
          r.status_code == 302 and client.get("/dashboard").status_code == 200)
    token = get_token(client)
    r = client.post("/logout", data={"csrf_token": token})
    check("POST /logout with token redirects to the landing page",
          r.status_code == 302 and "dashboard" not in r.headers["Location"])
    check("session no longer has a user", not session_has_user(client))
    r = client.get("/dashboard")
    check("after logout: /dashboard redirects to /login",
          r.status_code == 302 and "/login" in r.headers["Location"])


def check_login(app):
    print("\n[7] Login")
    client = app.test_client()
    message = b"Invalid email/username or password."

    r = post(client, "/login", {"identity": "tester_one", "password": "wrong-pass-1"})
    check("wrong password gives generic error (401)", r.status_code == 401 and message in r.data)
    r = post(client, "/login", {"identity": "nobody_here", "password": PASSWORD})
    check("unknown user gives the SAME generic error", r.status_code == 401 and message in r.data)
    r = post(client, "/login", {"identity": "", "password": ""})
    check("empty fields give the generic error", r.status_code == 401 and message in r.data)
    r = post(client, "/login", {"identity": "tester_one", "password": "wrong-pass-1"})
    check("typed username is kept, password is not shown",
          b'value="tester_one"' in r.data and b"wrong-pass-1" not in r.data)
    check("failed logins did not create a session", not session_has_user(client))

    old_token = get_token(client)
    r = post(client, "/login", {"identity": "TESTER@example.com", "password": PASSWORD})
    check("login with email (any case) works",
          r.status_code == 302 and "/dashboard" in r.headers["Location"])
    with client.session_transaction() as sess:
        check("login created a session for the right user", sess.get("user_id") is not None)
        check("CSRF token changed after login", sess.get("csrf_token") != old_token)

    by_username = app.test_client()
    r = post(by_username, "/login", {"identity": "tester_one", "password": PASSWORD})
    check("login with username works",
          r.status_code == 302 and "/dashboard" in r.headers["Location"])


def check_deleted_user(app):
    print("\n[8] Account deleted while logged in")
    client = app.test_client()
    post(client, "/login", {"identity": "tester_one", "password": PASSWORD})
    check("logged in before deletion", client.get("/dashboard").status_code == 200)
    user = db_one(app, "SELECT id FROM users WHERE username = ?", ("tester_one",))
    with app.app_context():
        user_model.delete_user(user["id"])
    r = client.get("/dashboard")
    check("deleted user is sent back to /login",
          r.status_code == 302 and "/login" in r.headers["Location"])
    check("stale session was cleared", not session_has_user(client))


def main():
    app = create_app("testing")
    dev_db = Path(app.config["DATABASE_PATH"]).resolve()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        test_db = Path(tmp) / "test_offline_hour.db"
        app.config["DATABASE_PATH"] = str(test_db)
        if test_db.resolve() == dev_db:
            print("Refusing to run: test database equals development database.")
            sys.exit(2)
        print(f"Using temporary database: {test_db}")
        print(f"(Development database untouched: {dev_db})")

        # Two throwaway /api routes to test JSON behaviour (added before any request).
        @app.get("/api/_test_protected")
        @login_required
        def _protected():
            return {"status": "ok"}

        @app.post("/api/_test_post")
        def _post_route():
            return {"status": "ok"}

        with app.app_context():
            init_db()
            seed_db()

        check_public_and_protected(app)
        check_csrf(app)
        check_registration_validation(app)
        client = check_register_and_pages(app)
        check_logout(app, client)
        check_login(app)
        check_deleted_user(app)

    print(f"\nRESULT: {results['passed']} passed, {results['failed']} failed")
    sys.exit(1 if results["failed"] else 0)


if __name__ == "__main__":
    main()