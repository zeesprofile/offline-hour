# Offline Hour — Technical AI Handoff Document

**Generated:** 2026-12-18  
**Project Name:** Offline Hour  
**Repository:** `https://github.com/zeesprofile/offline-hour.git` (Branch: `main`, Head: `47ab6c0`)  
**Current Stage:** Step 4 (Flask Backend Setup) code implemented and verified; Step 5 (SQLite Database) is the immediate next task.  

---

## 1. Project Overview

**Offline Hour** is a student-focused digital detox full-stack web application built to help students spend intentional, focused time away from their smartphones through curated offline activities, timestamp-accurate focus sessions, daily challenges, streak tracking, and progress visualizations.

Unlike native mobile blockers, Offline Hour acts as a calm, distraction-free web companion (typically opened on a laptop or before putting the phone face-down) that replaces decision fatigue ("what should I do offline?") with concrete activities, a reliable timer, and motivating habit analytics.

At the current stage of development, the **UI/UX frontend** (Step 3) and **Flask backend shell with Jinja2 templates and Blueprints** (Step 4) are implemented and verified running locally. All persistence currently uses **client-side sample data (`app/static/js/sample-data.js`) and browser `localStorage`**, because the SQLite database (Step 5) and server-side authentication (Step 6) have not been built yet.

---

## 2. Project Objectives

1. **Product Goal:** Help students reduce compulsive phone usage via:
   - **Feature A:** User Authentication (register, login, logout, password hashing, sessions, validation)
   - **Feature B:** Personalized Dashboard (daily progress goal, streaks, total offline time, featured activity, daily challenge)
   - **Feature C:** Offline Timer (start, pause, resume, end/save, discard, refresh recovery, completion summary)
   - **Feature D:** Curated Activity Library (18+ activities across 6 categories, search, filters, selection)
   - **Feature E:** Daily Challenges (rotating daily challenge, completion status, 7-day log)
   - **Feature F:** Session History (chronological session log, filtering, detail modal with notes)
   - **Feature G:** Streak Tracking (consecutive active days, current & longest streak)
   - **Feature H:** Progress Statistics (total offline hours, completed sessions, 7-day chart, category breakdown)
2. **Educational Goal:** The project owner is a beginner Python developer learning full-stack architecture, SQL, sessions, security, and Render deployment step by step. Code must stay clean, well-commented, modular, and free of unnecessary abstractions (using Python's built-in `sqlite3` instead of SQLAlchemy).

---

## 3. Technology Stack

### Implemented & Verified Locally
- **Runtime:** Python `3.14.6` (virtual environment at `.venv/`, `pip 26.1.2`)
- **Backend Web Framework:** `Flask==3.1.3` (with Werkzeug `3.1.9`, Jinja2 `3.1.6`, itsdangerous `2.2.0`)
- **Environment Management:** `python-dotenv==1.2.4`
- **Frontend:** Semantic HTML5, modular CSS3 (custom properties, Flexbox, CSS Grid), Vanilla JavaScript (ES6+)
- **Version Control:** Git `2.55.0.windows.5` linked to GitHub remote `origin`
- **Installed but Unused So Far:** `pytest==9.2.0` (for Step 11), `gunicorn==27.0.1` (for Step 12 Render deployment)

### Planned / Not Yet Implemented
- **Database:** Python built-in `sqlite3` writing to `instance/offline_hour.db` (Step 5)
- **Password Hashing:** `werkzeug.security` (`generate_password_hash`, `check_password_hash` — Step 6)
- **CSRF Protection:** Session-bound CSRF tokens for POST forms and `fetch()` JSON APIs (Steps 6–11)
- **Hosting / Production Persistence:** Render web service + persistence solution for SQLite (Step 12)

---

## 4. Complete Folder Structure

```text
f:\offline-hour\
├── .env.example                 # Safe template for environment variables
├── .gitignore                   # Excludes .venv/, .env, __pycache__/, instance/*.db
├── PROJECT_HANDOFF.md           # This AI handoff specification
├── PROJECT_PROGRESS.md          # Step-by-step project progress log
├── README.md                    # Setup instructions and workflow guide
├── REQUIREMENTS.md              # Full requirements, DB schema, & 12-step plan
├── config.py                    # DevelopmentConfig, TestingConfig, ProductionConfig
├── ntent requirements.txt       # [STRAY FILE] Accidental git diff dump committed earlier; safe to remove
├── requirements.txt             # Pinned Python dependencies (Flask, python-dotenv, pytest, gunicorn)
├── run.py                       # App entrypoint (creates module-level `app = create_app()`)
├── .venv/                       # Local Python 3.14.6 virtual environment (gitignored)
├── instance/
│   └── .gitkeep                 # Keeps instance/ in Git; future home of offline_hour.db (gitignored)
├── tests/
│   └── __init__.py              # Placeholder package for Step 11 pytest suite
└── app/
    ├── __init__.py              # `create_app(config_name=None)` factory
    ├── models/
    │   └── __init__.py          # Placeholder package for Step 5+ SQLite models
    ├── services/
    │   └── __init__.py          # Placeholder package for Step 6+ business logic
    ├── routes/
    │   ├── __init__.py          # `register_blueprints(app)`
    │   ├── activities.py        # `activities_bp`: GET /activities
    │   ├── auth.py              # `auth_bp`: GET /login, GET /register, GET /logout (redirect only)
    │   ├── challenges.py        # `challenges_bp`: GET /challenges
    │   ├── dashboard.py         # `dashboard_bp`: GET /dashboard
    │   ├── errors.py            # `register_error_handlers(app)`: 404, 405, 500 (HTML + /api/ JSON)
    │   ├── main.py              # `main_bp`: GET /, GET /health
    │   ├── sessions.py          # `sessions_bp`: GET /timer, GET /history
    │   └── stats.py             # `stats_bp`: GET /stats
    ├── templates/
    │   ├── .gitkeep             # Redundant placeholder (folder now populated)
    │   ├── base.html            # Shared Jinja2 base layout (head, navbar, flash block, footer, scripts)
    │   ├── index.html           # Landing page (overrides navbar for public links)
    │   ├── login.html           # Login UI (client-side preview validation)
    │   ├── register.html        # Registration UI (client-side validation + strength meter)
    │   ├── dashboard.html       # Student dashboard UI (sample data)
    │   ├── activities.html      # 18-item filterable activity library UI (sample data)
    │   ├── timer.html           # Focus timer & completion modal UI (sample data)
    │   ├── challenges.html      # Daily challenge & 7-day log UI (sample data)
    │   ├── history.html         # Filterable session logbook & detail modal UI (sample data)
    │   ├── stats.html           # KPI cards, 7-day streak strip & bar/category charts (sample data)
    │   ├── 404.html             # Custom 404/405 page
    │   └── 500.html             # Custom 500 error page
    └── static/
        ├── css/
        │   ├── .gitkeep
        │   ├── variables.css    # Theme colors, spacing, typography, category colors
        │   ├── base.css         # CSS reset, responsive grids (.grid-2/3/4), breakpoints
        │   ├── components.css   # Navbar, drawer, cards, badges, buttons, forms, tables, modals, toasts
        │   └── pages.css        # Hero, auth card, timer ring, challenge spotlight, bar charts
        ├── images/
        │   ├── .gitkeep
        │   └── logo.svg         # Brand clock/badge SVG icon & favicon
        └── js/
            ├── .gitkeep
            ├── sample-data.js   # Static sample store + localStorage preview persistence
            ├── ui.js            # Mobile drawer toggle, active link highlight, modals, toasts, formatters
            ├── auth-demo.js     # Client-side validation & redirect to /dashboard (temporary)
            ├── dashboard.js     # Renders sample dashboard metrics, featured activity & recent list
            ├── activities.js    # Filters 18 sample activities & links to /timer?activityId=...
            ├── timer.js         # Timestamp-anchored timer (Date.now + localStorage) & summary modal
            ├── challenges.js    # Toggles sample daily challenge & renders 7-day list
            ├── history.js       # Filters sample/saved localStorage sessions & detail modal
            └── stats.js         # Computes KPIs, 7-day streak strip, weekly & category charts
```

---

## 5. Important Files and Their Purposes

| File | Current State | Purpose & Details |
| :--- | :--- | :--- |
| `config.py` | Working (Dev/Test) | Defines `Config`, `DevelopmentConfig`, `TestingConfig`, `ProductionConfig`, `CONFIG_BY_NAME`. Reads `SECRET_KEY`, `DATABASE_PATH`, `MIN_STREAK_SECONDS`. |
| `run.py` | Working | Exposes module-level `app = create_app()` (Gunicorn-compatible) and runs dev server on `127.0.0.1:5000` when executed directly. |
| `app/__init__.py` | Working | `create_app(config_name=None)` loads `.env`, applies config, ensures DB parent folder exists, registers blueprints and error handlers. |
| `app/routes/*.py` | Shell Complete | 7 Blueprints (`main`, `auth`, `dashboard`, `activities`, `sessions`, `challenges`, `stats`) serving HTML templates and `/health` JSON. No auth guards or DB calls yet. |
| `app/routes/errors.py` | Working | Returns `404.html`/`500.html` for browser requests and JSON `{"status":"error","message":...}` when `request.path.startswith("/api/")`. |
| `app/templates/base.html` | Working | Master Jinja2 shell with CSS links via `url_for`, desktop/mobile navbars, `flash` block, modal/scripts blocks. Currently hardcodes `"Alex Rivera"` in nav pill. |
| `app/static/js/sample-data.js` | Preview Only | Holds 6 categories, 18 activities, sample user/challenge/sessions, and `localStorage` key `offline_hour_step3_preview_v1`. Must be replaced/phased out during Steps 7–10. |
| `app/static/js/timer.js` | Preview Complete | Implements timestamp math (`startedAtMs`, `pausedAtMs`, `pausedMs`) in `localStorage` key `offline_hour_active_timer_v1`, SVG ring updates, and summary modal. |
| `app/models/__init__.py`, `app/services/__init__.py`, `tests/__init__.py` | Empty Placeholders | Contain package docstrings only. |

---

## 6. Current Architecture

- **Pattern:** Modular Flask Application Factory (`create_app()`) + Domain Blueprints + Jinja2 Template Inheritance (`base.html`).
- **Currently Active Flow:**
  1. Browser requests `GET /<page>` (e.g., `/dashboard`, `/timer`, `/activities`).
  2. Flask Blueprint renders Jinja2 HTML template (`200 OK`) with static asset URLs resolved via `url_for('static', ...)`.
  3. Client-side JavaScript (`sample-data.js` + page script) populates DOM metrics, filters, charts, and timer state from static sample arrays and browser `localStorage`.
- **Target Architecture (Steps 5–10):** Hybrid Server-Rendered Jinja2 + JSON API (`fetch()`), backed by normalized SQLite (`sqlite3`) via `app/db.py`, `app/models/*`, and `app/services/*`.

---

## 7. Database Structure

**Current Status:** **NOT IMPLEMENTED.** `instance/` contains only `.gitkeep`; no `.db` file, `app/db.py`, or model SQL modules exist yet.

**Planned Schema (defined in `REQUIREMENTS.md` Section 11, ready to build in Step 5):**
1. **`users`** (`id` PK, `username` UNIQUE, `email` UNIQUE, `password_hash`, `daily_goal_minutes` DEFAULT 60, `current_streak` DEFAULT 0, `longest_streak` DEFAULT 0, `last_active_date`, `created_at`)
2. **`categories`** (`id` PK, `name` UNIQUE, `slug` UNIQUE, `description`, `color_hex`)
3. **`activities`** (`id` PK, `category_id` FK -> `categories(id)`, `title`, `description`, `estimated_minutes`, `is_default`, `created_by_user_id` FK -> `users(id)`, `created_at`)
4. **`offline_sessions`** (`id` PK, `user_id` FK -> `users(id)`, `activity_id` FK -> `activities(id)`, `custom_activity_name`, `target_minutes`, `duration_seconds`, `paused_seconds`, `status` CHECK IN `'active','paused','completed','cancelled'`, `notes`, `started_at`, `paused_at`, `ended_at`, `session_date`)
5. **`daily_challenges`** (`id` PK, `category_id` FK -> `categories(id)`, `title`, `description`, `suggested_minutes`, `rotation_order` UNIQUE)
6. **`user_challenge_completions`** (`id` PK, `user_id` FK -> `users(id)`, `challenge_id` FK -> `daily_challenges(id)`, `completed_date`, `completed_at`, `UNIQUE(user_id, challenge_id, completed_date)`)

All connections must enforce `PRAGMA foreign_keys = ON;`.

---

## 8. Completed Features

- **Project Planning & Specifications (Step 1):** `REQUIREMENTS.md`, `PROJECT_PROGRESS.md`.
- **Project Setup & Environment (Step 2):** `.venv` (Python `3.14.6`), `config.py`, `.env.example`, `.gitignore`, `requirements.txt`, package layout, Git repo + GitHub remote.
- **Flask Routing Shell & Error Handling (Step 4):** `create_app()`, 7 Blueprints serving all `GET` pages and `/health`, custom `404`/`405`/`500` handlers (HTML and `/api/` JSON), Jinja2 `base.html` template inheritance. All verified via Flask `test_client()` and live `run.py` subprocess HTTP check.
- **Frontend HTML/CSS Structure & JS Syntax (Step 3 partial verification):** All 12 templates render cleanly via Flask (`200 OK`), all static CSS/JS/SVG assets load (`200 OK`), all JS `getElementById()` references match rendered HTML IDs, `node --check` passes on all 9 JS files.

---

## 9. Partially Completed Features

- **Frontend UI & Interactive Flows (Step 3):** Complete visually and syntactically, with `sample-data.js` + `localStorage` client logic—**but** live Chrome browser visual/responsive rendering was NOT tested due to unavailable Chrome remote debugging (`DevToolsActivePort` ENOENT), and all data is sample/client-side rather than DB-backed.
- **Authentication UI (`login.html`, `register.html`, `auth-demo.js`, `auth.py`):** Forms and client validation exist, `/logout` redirects to `/`, **but** no `POST` endpoints, password hashing, sessions, or route protection exist (`POST /login` returns `405`).
- **Dashboard, Activity Library, Timer, Challenges, History, Statistics:** Full UI + client-side preview logic exist; server-side APIs, DB queries, and streak/stat calculations do not exist yet.

---

## 10. Missing Features (Not Implemented Yet)

1. SQLite database connection helper (`app/db.py`), schema DDL, and seed script (6 categories, 18 activities, rotating daily challenges).
2. Model layer (`app/models/*`) for CRUD operations on users, categories, activities, sessions, challenges.
3. User registration (`POST /register`), login (`POST /login`), logout (`POST/GET /logout` clearing session), `@login_required` protection, password hashing.
4. CSRF protection for forms and `fetch()` JSON calls.
5. Backend Dashboard hydration & user-scoped stats.
6. Backend Activity Library endpoints & DB-driven activity rendering/selection.
7. Backend Offline Timer API (`/api/sessions/current`, `/start`, `/pause`, `/resume`, `/complete`, `/cancel`) + server-side timestamp math.
8. Backend Daily Challenges API (`/api/challenges/today`, completion toggle) & Session History API/queries.
9. Backend Streak calculation service (`MIN_STREAK_SECONDS = 300`, local date validation) and Statistics aggregation queries.
10. Automated `pytest` suite (`tests/`).
11. Production hardening & Render deployment config (PostgreSQL or persistent SQLite strategy + `SECRET_KEY` enforcement).

---

## 11. Known Bugs & Repository Quirks

1. **Stray Committed File (`ntent requirements.txt`):** Root directory contains a 1,038-byte git diff dump committed in `25fe06f`. Does not break Python; remove via `git rm "ntent requirements.txt"` before production.
2. **Stale Commit History Labeling:** Commit `47ab6c0` is titled `"Step 3: Build responsive frontend and UI"` even though its diff implemented Step 4 (Flask app factory, routes, `base.html`, `500.html`).
3. **Hardcoded `"Alex Rivera"` in `app/templates/base.html`:** Lines 38 and 62 render static username `"Alex Rivera"` regardless of login state; must read `session.get("username")` (and hide logged-in controls when unauthenticated) in Step 6.
4. **`auth-demo.js` Intercepts Form Submission:** Submits are intercepted via `event.preventDefault()` and redirect to `/dashboard` purely on client validation. Must be updated/replaced when `POST /login` and `POST /register` are added in Step 6.
5. **Unprotected Workspace Routes:** `/dashboard`, `/activities`, `/timer`, `/challenges`, `/history`, `/stats` currently return `200 OK` without authentication.
6. **Mobile Nav Active Highlighting Relies Only on JS:** `base.html` applies `is-active` via Jinja only on desktop `.nav-links`, relying on `ui.js` for `#mobile-nav`. Both should work cleanly, and `ui.js` exact `href === currentPath` check works on base paths without query strings.
7. **`config.py` `MIN_STREAK_SECONDS` lacks invalid-int guard:** Non-numeric env value would raise `ValueError` at import time.
8. **Live Browser Visual QA Not Automated:** Responsive 375px layout and interactive browser state were not verified in live Chrome (`DevToolsActivePort` ENOENT).

---

## 12. Security Concerns (Audit Summary)

- **HIGH — Missing Authentication & Authorization:** Protected routes are publicly reachable; no session verification or `@login_required` exists yet.
- **HIGH — Insecure `SECRET_KEY` Fallback in `ProductionConfig` (`config.py:20`):** `ProductionConfig` inherits `SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-before-production")`. In production (`FLASK_ENV=production`), `create_app()` must refuse to boot if `SECRET_KEY` is missing or matches the dev placeholder.
- **HIGH — No CSRF Protection:** No CSRF tokens exist yet for forms or JSON endpoints. Must be added before Step 6 POST forms and Step 8 JSON APIs.
- **MEDIUM — Missing Local `.env` File:** `.env.example` exists, `.env` does not; ensure real secrets never enter Git.
- **GOOD BASELINES ALREADY IN PLACE:** `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"`, `SESSION_COOKIE_SECURE = True` on `ProductionConfig`, Jinja2 auto-escaping, safe DOM text insertion (`textContent`) across JS files, and `/api/*` JSON error responses avoid HTML stack trace leaks.

---

## 13. Current Git Status

- **Branch:** `main` (tracking `origin/main` at `https://github.com/zeesprofile/offline-hour.git`)
- **Working Tree:** Clean prior to creating/updating documentation in this audit (`nothing to commit, working tree clean`; `main` and `origin/main` are both at `47ab6c0`, ahead/behind `0/0`).
- **Commits:**
  1. `6374331` — `Initial project setup` (17 files)
  2. `25fe06f` — `Step 3: Build responsive frontend and UI` (34 files, included `ntent requirements.txt`)
  3. `47ab6c0` — `Step 3: Build responsive frontend and UI` (27 files — actually implemented Step 4 Flask setup)
- **Sandbox Limitation Note:** Automated agents running inside the restricted sandbox hit `fatal: Unable to create 'F:/offline-hour/.git/index.lock': Permission denied`. The project owner runs `git add` / `git commit` / `git push` locally in PowerShell.

---

## 14. Remaining Development Roadmap

Follow the project's strict 12-step sequence (Steps 1–4 implemented, Steps 5–12 remaining):

- **Step 5 — SQLite Database:** Create `app/db.py` (connection helper with `PRAGMA foreign_keys = ON;`, `init_db()`, `seed_db()`), create all 6 tables (`users`, `categories`, `activities`, `offline_sessions`, `daily_challenges`, `user_challenge_completions`), seed 6 categories + 18 activities + 7+ daily challenges, create core model CRUD modules in `app/models/`, and verify schema + CRUD operations.
- **Step 6 — User Authentication:** Implement password hashing (`werkzeug.security`), registration (`POST /register`), login (`POST /login`), logout (`POST /logout`), signed Flask sessions, `@login_required` decorator, CSRF token helper, server-side validation, and update `base.html` + `auth-demo.js`.
- **Step 7 — Dashboard & Activity Library:** Replace `sample-data.js` on Dashboard and Activity Library with live SQLite queries (`app/models/activity.py`, dashboard stats service) and real user-scoped metrics.
- **Step 8 — Offline Timer:** Build `/api/sessions/current`, `/start`, `/pause`, `/resume`, `/complete`, `/cancel` with server-side UTC timestamp math, ownership enforcement (`AND user_id = ?`), and wire `timer.js` to Flask APIs with refresh recovery.
- **Step 9 — Daily Challenges & Session History:** Build deterministic daily challenge selection, `POST /api/challenges/today/toggle` (backed by `user_challenge_completions`), and DB-backed `/history` + `/api/sessions/<id>` detail view.
- **Step 10 — Streak Tracking & Progress Statistics:** Implement `streak_service.py` (`MIN_STREAK_SECONDS = 300`, validated local dates, `current_streak` / `longest_streak` updates) and `stats_service.py` powering real KPIs, 7-day trend, and category breakdown on `/stats`.
- **Step 11 — Testing, Debugging & Security:** Write comprehensive `pytest` suite in `tests/` covering auth, CSRF, IDOR ownership, timer pause/resume/complete edge cases, streak rollover, SQLite constraints, plus live browser responsive QA (`375px` & `1280px`) and `ntent requirements.txt` cleanup.
- **Step 12 — GitHub & Render Deployment:** Resolve SQLite ephemeral storage constraint on Render (Render Persistent Disk, external hosted DB like PostgreSQL/Turso), enforce `SECRET_KEY` check in production, verify `gunicorn run:app`, test production config, push approved code to GitHub, and deploy/verify on Render.

---

## 15. Deployment Plan (Render Readiness Summary)

- **WSGI Entry Point:** `run.py` already exposes module-level `app = create_app()`, so `gunicorn run:app` is structurally compatible (note: Gunicorn runs on Linux in Render, not Windows locally).
- **Critical Blocker Before Render Deploy:** Render's free tier container filesystem is **ephemeral**—local `instance/offline_hour.db` would be wiped on sleep/redeploy. Before Step 12, choose one strategy with the project owner:
  1. Render Web Service + **Render Persistent Disk** mounted at `/var/data` (`DATABASE_PATH=/var/data/offline_hour.db`) — requires paid disk plan, keeps `sqlite3` unchanged; OR
  2. External hosted database / **Render PostgreSQL** adapter; OR
  3. Hosted libSQL/Turso.
- **Required Production Guards:** Reject default `SECRET_KEY` when `FLASK_ENV=production`; ensure `FLASK_DEBUG=0`; configure Render environment variables (`FLASK_ENV=production`, `SECRET_KEY`, `DATABASE_PATH`, `MIN_STREAK_SECONDS`).

---

## 16. Development Conventions

1. **Beginner-Friendly Mentoring Style:** Project owner is a beginner Python developer; explain concepts simply, keep functions small and readable, write concise docstrings and "why" comments.
2. **Strict Step-by-Step Discipline:** Never jump ahead across multiple steps without approval. Test after every implementation change.
3. **No Heavy Abstractions:** Stick strictly to HTML5, CSS3, Vanilla JS, Flask, and built-in `sqlite3`. Do not add ORMs (SQLAlchemy), React/Tailwind, or external chart frameworks without explicit owner approval.
4. **Security Baseline:** Parameterized SQL (`?`), Jinja2 auto-escaping + `textContent` in JS, CSRF tokens on POST/API mutations, `AND user_id = ?` on all user-owned queries.
5. **Documentation Discipline:** Keep `PROJECT_PROGRESS.md` and `PROJECT_HANDOFF.md` truthful—never mark untested or unfinished features as complete.
6. **Git Discipline:** Never push to GitHub or deploy without explicit owner approval.
7. **Windows Python Note:** On the owner's machine, global `python` may invoke the Microsoft Store App Execution Alias (`WindowsApps\python.exe`); always run commands using `.\.venv\Scripts\python.exe` (or after activating `.\.venv\Scripts\Activate.ps1`).

---

## 17. Important Implementation Decisions

1. **Native `sqlite3` over SQLAlchemy:** Chosen so the developer learns raw SQL (`CREATE TABLE`, `JOIN`, `GROUP BY`, transactions, foreign keys) transparently.
2. **Hybrid MPA + JSON API:** Standard `GET` routes render Jinja2 HTML pages; interactive state mutations (timer, challenges) use `fetch()` with JSON responses.
3. **Timestamp-Anchored Timer:** Duration is calculated from UTC timestamps and accumulated pause durations rather than relying on `setInterval` ticks.
4. **Pure HTML/CSS/JS Visualizations:** Weekly bar charts, streak strips, and category bars use semantic HTML/CSS rather than external JS chart libraries.
5. **Default Streak & Library Settings (Can Be Adjusted by Owner):** `MIN_STREAK_SECONDS = 300` (5 minutes), curated built-in activity library + custom timer text entry.

---

## 18. Exact Next Development Task

**Next Task: Step 5 — SQLite Database**

1. Create `app/db.py` with:
   - `get_db()` (using Flask `g` request context + `sqlite3.Row` + `PRAGMA foreign_keys = ON;`)
   - `close_db(e=None)` registered via `app.teardown_appcontext`
   - `init_db()` executing `CREATE TABLE IF NOT EXISTS` DDL for all 6 tables (`users`, `categories`, `activities`, `offline_sessions`, `daily_challenges`, `user_challenge_completions`)
   - `seed_db()` inserting idempotent defaults (6 categories, 18 offline activities, and a pool of rotating daily challenges matching the Step 3 sample library)
   - Flask CLI command `flask --app run init-db` (plus automatic/safe initialization helper)
2. Create starter data-access modules in `app/models/`:
   - `app/models/user.py` (create user, get by id/email/username)
   - `app/models/activity.py` (list categories, list/filter activities, get by id)
   - `app/models/session.py` (basic CRUD scaffolding for offline sessions)
   - `app/models/challenge.py` (get daily challenge, record completion)
3. Wire `init_app(app)` into `app/__init__.py` without breaking any existing Step 4 routes.
4. Write verification checks proving foreign keys, unique constraints, seed idempotency, and CRUD queries work cleanly against a temporary test database (leaving production/dev state clean).
5. Update `PROJECT_PROGRESS.md` and `PROJECT_HANDOFF.md` after testing.

---

## Instructions for Future AI Coding Assistants

Before making any code changes, read this entire PROJECT_HANDOFF.md file and inspect the relevant existing source files.

Continue development from the current implementation. Do not rebuild the project from scratch.

Do not replace working code unnecessarily.

Do not assume that a feature is implemented merely because it appears in the roadmap.

Follow the development phases in order.

For every new feature:
1. Explain what needs to be implemented.
2. Identify the relevant existing files.
3. Explain the proposed changes.
4. Implement the feature.
5. Test it.
6. Report modified files.
7. Update PROJECT_PROGRESS.md and PROJECT_HANDOFF.md when appropriate.

Preserve existing functionality and maintain compatibility with the current architecture.

If any implementation decision is unclear, inspect the code before making assumptions.
