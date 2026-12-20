# Offline Hour

A calm, intentional full-stack web application that helps students spend meaningful time away from their phones through offline activities, focused sessions, daily challenges, and habit tracking.

## Current Development Status
- **Completed:** Step 1 (Planning), Step 2 (Project Setup & Git), Step 3 (Frontend UI with sample data), Step 4 (Flask App Factory, Blueprints, Jinja2 Templates, Error Handlers).
- **Next Step:** Step 5 — SQLite Database (`app/db.py`, 6 relational tables, seed data, and model CRUD operations).
- **Documentation:** See [REQUIREMENTS.md](REQUIREMENTS.md), [PROJECT_PROGRESS.md](PROJECT_PROGRESS.md), and [PROJECT_HANDOFF.md](PROJECT_HANDOFF.md).

## Tech Stack
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Backend:** Python `3.14.6`, Flask `3.1.3`
- **Database (Planned Step 5):** SQLite (`sqlite3`)
- **Testing & Production Dependencies:** `pytest==9.2.0`, `gunicorn==27.0.1`, `python-dotenv==1.2.4`
- **Version Control:** Git & GitHub
- **Deployment Target:** Render

## Project Structure
```text
offline-hour/
├── app/
│   ├── __init__.py          # Flask create_app() factory
│   ├── routes/              # Blueprints (main, auth, dashboard, activities, sessions, challenges, stats, errors)
│   ├── models/              # SQLite queries & data models (Step 5+)
│   ├── services/            # Business logic (Step 6+)
│   ├── templates/           # Jinja2 templates (base.html, 10 pages, 404.html, 500.html)
│   └── static/              # css/, js/, images/
├── instance/                # Local SQLite database directory (gitignored)
├── tests/                   # Automated pytest suite (Step 11)
├── config.py                # Development, Testing, and Production configs
├── run.py                   # Flask entry point (`app = create_app()`)
├── requirements.txt         # Pinned Python package dependencies
├── .env.example             # Sample environment variables
├── .gitignore               # Files excluded from Git tracking
├── REQUIREMENTS.md          # Full requirements & architecture specification
├── PROJECT_PROGRESS.md      # Step-by-step build & verification log
└── PROJECT_HANDOFF.md       # Complete technical audit & AI handoff guide
```

## Local Setup (Windows PowerShell)
1. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   *(If global `python` invokes the Windows Store alias on your system, run `.\.venv\Scripts\python.exe` directly.)*
2. Install dependencies (if setting up fresh):
   ```powershell
   pip install -r requirements.txt
   ```
3. Optional local environment overrides: copy `.env.example` to `.env`.
4. Start the local Flask development server:
   ```powershell
   python run.py
   ```
   Then open `http://127.0.0.1:5000` in your browser. *(Note: Current pages display sample client-side preview data until SQLite and authentication are wired in Steps 5–10.)*

## Git & GitHub Workflow
- **Local repository:** Initialized on branch `main` (`origin` -> `https://github.com/zeesprofile/offline-hour.git`), with `.gitignore` excluding `.venv/`, `.env`, `__pycache__/`, and `instance/*.db`.
- **Save a local milestone (checkpoint):**
  ```powershell
  git status
  git add <files>
  git commit -m "Describe what changed in this milestone"
  ```
- **Sync to GitHub (only when ready and approved):**
  ```powershell
  git push origin main
  ```
