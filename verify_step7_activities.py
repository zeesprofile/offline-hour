"""Step 7b verification: Activity Library (temporary DB only).

Checks what the SERVER sends. The duration filter runs in the browser, so this
script only checks that every card carries the data it needs; you test the
filter itself by hand (see the checklist).
Run with:  .\\.venv\\Scripts\\python.exe verify_step7_activities.py
"""

import re
import sys
import tempfile
from pathlib import Path

from markupsafe import escape
from werkzeug.security import generate_password_hash

from app import create_app
from app.db import init_db, seed_db
from app.models import activity as activity_model
from app.models import user as user_model

results = {"passed": 0, "failed": 0}
PASSWORD = "CorrectHorse9!"

CARD = 'class="card activity-card"'
EMPTY_TAG = re.compile(r'<section id="activities-empty" class="empty-state"\s*(hidden)?\s*>')
TIMER_IDS = re.compile(r'href="/timer\?activityId=(\d+)"')
DURATIONS = re.compile(r'data-duration="(\d+)"')
ACTIVE_PILL = re.compile(r'filter-pill is-active"\s*href="[^"]*"\s*>\s*(.*?)\s*</a>', re.S)

CATEGORY_NAMES = ["Reading", "Creativity", "Exercise", "Learning", "Relaxation", "Productivity"]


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


def login(app, username):
    client = app.test_client()
    client.get("/login")
    with client.session_transaction() as sess:
        token = sess["csrf_token"]
    response = client.post("/login", data={
        "csrf_token": token, "identity": username, "password": PASSWORD})
    check(f"{username} can log in", response.status_code == 302)
    return client


def get_page(client, query=""):
    response = client.get("/activities" + query)
    return response.status_code, response.get_data(as_text=True)


def card_count(html):
    return html.count(CARD)


def has(html, title):
    """True if an activity title appears in the page (HTML-escaped)."""
    return str(escape(title)) in html


def empty_state_visible(html):
    match = EMPTY_TAG.search(html)
    return match is not None and match.group(1) is None


def main():
    app = create_app("testing")
    dev_db = Path(app.config["DATABASE_PATH"]).resolve()
    dev_before = fingerprint(dev_db)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        test_db = Path(tmp) / "test_activities.db"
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
            activity_model.create_custom_activity(
                alpha_id, reading, "ALPHA_CUSTOM_READING", "Alpha only notes", 10)
            activity_model.create_custom_activity(
                beta_id, exercise, "BETA_PRIVATE_WALK", "Private walk notes", 40)
            default_titles = [a["title"] for a in activity_model.list_activities()]
            all_for_alpha = activity_model.list_activities(user_id=alpha_id)
            alpha_custom_id = [a["id"] for a in all_for_alpha
                               if a["title"] == "ALPHA_CUSTOM_READING"][0]
            beta_custom_id = [a["id"] for a in activity_model.list_activities(user_id=beta_id)
                              if a["title"] == "BETA_PRIVATE_WALK"][0]

        print("\n[1] Logged-out access")
        anonymous = app.test_client()
        response = anonymous.get("/activities")
        check("logged out: /activities redirects to /login",
              response.status_code == 302 and "/login" in response.headers["Location"])
        response = anonymous.get("/activities?search=walk")
        check("logged out: filtered URL is protected too", response.status_code == 302)

        print("\n[2] alpha_user: full library")
        alpha = login(app, "alpha_user")
        status, html = get_page(alpha)
        check("page loads (200)", status == 200)
        check("18 defaults + alpha's own custom = 19 cards", card_count(html) == 19)
        check("every default activity title is shown",
              all(has(html, title) for title in default_titles))
        check("alpha's own custom activity is shown", "ALPHA_CUSTOM_READING" in html)
        check("beta's custom activity is NOT shown",
              "BETA_PRIVATE_WALK" not in html and "Private walk notes" not in html)
        check("count line says 19", "Showing 19 activities" in html)
        check("empty state is hidden when there are results", not empty_state_visible(html))
        check("page no longer loads sample-data.js", "sample-data.js" not in html)
        check("page loads activities.js", "js/activities.js" in html)

        print("\n[3] Categories")
        check("7 filter pills (All + 6 categories)", html.count('class="filter-pill') == 7)
        check("all six category names appear as pills",
              all(f"\n            {name}\n" in html for name in CATEGORY_NAMES))
        active = ACTIVE_PILL.findall(html)
        check("'All Categories' is the active pill by default", active == ["All Categories"])
        check("category badge colour class is present", "badge badge-cat-reading" in html)

        print("\n[4] Timer links and duration data")
        shown_ids = {int(i) for i in TIMER_IDS.findall(html)}
        expected_ids = {a["id"] for a in all_for_alpha}
        check("every card links to /timer?activityId=<its own id>", shown_ids == expected_ids)
        check("default activity 1 links to /timer?activityId=1",
              "/timer?activityId=1\"" in html)
        check("alpha's custom activity links to its own id",
              f"/timer?activityId={alpha_custom_id}\"" in html)
        check("beta's custom id is not linked",
              f"/timer?activityId={beta_custom_id}\"" not in html)
        durations = DURATIONS.findall(html)
        check("every card has a data-duration number for the browser filter",
              len(durations) == 19)
        check("durations are the real database values (10 and 45 present)",
              "10" in durations and "45" in durations)
        check("'Use Custom Activity' link is kept",
              "/timer?activityId=custom" in html and "Use Custom Activity" in html)

        print("\n[5] Category filtering")
        status, html = get_page(alpha, "?category=reading")
        check("reading: 3 defaults + alpha's custom = 4 cards", card_count(html) == 4)
        check("reading: alpha's custom shown", "ALPHA_CUSTOM_READING" in html)
        check("reading: no exercise activity shown", not has(html, "Phone-Free Neighborhood Walk"))
        check("reading pill is the active one", ACTIVE_PILL.findall(html) == ["Reading"])
        check("category is kept in the form (hidden input)",
              '<input type="hidden" name="category" value="reading">' in html)
        status, html = get_page(alpha, "?category=exercise")
        check("exercise: only the 3 defaults for alpha (beta's is hidden)",
              card_count(html) == 3 and "BETA_PRIVATE_WALK" not in html)
        status, html = get_page(alpha, "?category=bogus")
        check("unknown category falls back to all (19 cards)", status == 200 and card_count(html) == 19)
        check("fallback marks 'All Categories' active", ACTIVE_PILL.findall(html) == ["All Categories"])
        status, html = get_page(alpha, "?category=reading&category=exercise")
        check("repeated category parameter does not crash", status == 200)

        print("\n[6] Keyword search")
        status, html = get_page(alpha, "?search=walk")
        check("search 'walk': 1 card for alpha", card_count(html) == 1)
        check("search finds the walk activity", has(html, "Phone-Free Neighborhood Walk"))
        check("search keeps the typed text in the box", 'value="walk"' in html)
        status, html = get_page(alpha, "?search=WALK")
        check("search is not case sensitive", card_count(html) == 1)
        status, html = get_page(alpha, "?search=flashcard")
        check("search also looks in titles/descriptions", card_count(html) >= 1)
        status, html = get_page(alpha, "?category=exercise&search=walk")
        check("category + search work together", card_count(html) == 1)
        status, html = get_page(alpha, "?category=reading&search=walk")
        check("no matches: 0 cards", card_count(html) == 0)
        check("no matches: empty state is visible", empty_state_visible(html))
        check("no matches: 'Showing 0 activities'", "Showing 0 activities" in html)
        check("no matches: Reset Filters link points to /activities",
              'href="/activities"' in html and "Reset Filters" in html)
        status, html = get_page(alpha, "?search=")
        check("empty search shows everything", card_count(html) == 19)
        status, html = get_page(alpha, "?search=" + "a" * 500)
        check("very long search does not crash", status == 200)

        print("\n[7] Search text is safe")
        status, html = get_page(alpha, "?search=<script>alert(1)</script>")
        check("script tag typed in search is escaped, not run",
              status == 200 and "<script>alert(1)</script>" not in html
              and "&lt;script&gt;" in html)
        status, html = get_page(alpha, "?search=%27+OR+1%3D1+--")
        check("SQL-style text is just a search word (0 cards, no error)",
              status == 200 and card_count(html) == 0)
        status, html = get_page(alpha, '?search=%22+onfocus%3D%22alert(1)')
        check("quote characters cannot break out of the input value",
              status == 200 and 'onfocus="alert(1)' not in html)

        print("\n[8] beta_user cannot see alpha's data (and vice versa)")
        beta = login(app, "beta_user")
        status, html = get_page(beta)
        check("beta sees 18 defaults + own custom = 19", card_count(html) == 19)
        check("beta sees own custom activity", "BETA_PRIVATE_WALK" in html)
        check("beta does NOT see alpha's custom activity",
              "ALPHA_CUSTOM_READING" not in html and "Alpha only notes" not in html)
        status, html = get_page(beta, "?category=exercise&search=walk")
        check("beta: exercise + walk = default walk + own custom (2)", card_count(html) == 2)
        status, html = get_page(beta, "?category=reading")
        check("beta: reading shows only the 3 defaults", card_count(html) == 3)
        status, html = get_page(alpha, f"?user_id={beta_id}")
        check("passing ?user_id=<beta> in the URL does not expose beta's data",
              "BETA_PRIVATE_WALK" not in html and card_count(html) == 19)
        status, html = get_page(beta, f"?user_id={alpha_id}")
        check("passing ?user_id=<alpha> in the URL does not expose alpha's data",
              "ALPHA_CUSTOM_READING" not in html)

        print("\n[9] Other pages still work")
        for path in ["/dashboard", "/timer", "/challenges", "/history", "/stats"]:
            check(f"logged in: {path} returns 200", alpha.get(path).status_code == 200)

    print("\n[10] Development database safety")
    check("development database file was not modified", fingerprint(dev_db) == dev_before)

    print(f"\nRESULT: {results['passed']} passed, {results['failed']} failed")
    sys.exit(1 if results["failed"] else 0)


if __name__ == "__main__":
    main()