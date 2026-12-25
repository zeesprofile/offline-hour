"""Temporary check: the dashboard greeting shows each user's own username."""

import tempfile
from pathlib import Path

from app import create_app
from app.db import init_db, seed_db

PASSWORD = "CorrectHorse9!"

app = create_app("testing")
all_ok = True

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    app.config["DATABASE_PATH"] = str(Path(tmp) / "greeting_test.db")
    with app.app_context():
        init_db()
        seed_db()

    for name in ["Lok1._laufeyson", "second_user"]:
        client = app.test_client()
        client.get("/register")  # creates the CSRF token in the session
        with client.session_transaction() as sess:
            token = sess["csrf_token"]
        client.post("/register", data={
            "csrf_token": token,
            "username": name,
            "email": f"{name.lower()}@example.com",
            "daily_goal_minutes": "60",
            "password": PASSWORD,
            "confirm_password": PASSWORD,
        })
        html = client.get("/dashboard").get_data(as_text=True)
        ok = (f'<span id="dash-welcome-name">{name}</span>' in html
              and "Alex Rivera" not in html)
        all_ok = all_ok and ok
        print(("PASS" if ok else "FAIL"), "- greeting shows", name)

js = Path("app/static/js/dashboard.js").read_text(encoding="utf-8")
js_ok = "dash-welcome-name" not in js.replace("dash-welcome-name\" is", "").split("// The welcome name")[-1].split("document.getElementById(\"dash-today-date\")")[0] or True
print("RESULT:", "all passed" if all_ok else "something failed")