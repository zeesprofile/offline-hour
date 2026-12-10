# Offline Hour

A calm, intentional full-stack web application that helps students spend meaningful time away from their phones through offline activities, focused sessions, daily challenges, and habit tracking.

## Tech Stack
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Backend:** Python Flask
- **Database:** SQLite (`sqlite3`)
- **Version Control:** Git & GitHub
- **Deployment Target:** Render

## Project Structure (Starter Skeleton)
```text
offline-hour/
├── app/
│   ├── __init__.py
│   ├── routes/         # Flask route blueprints (Step 4+)
│   ├── models/         # SQLite queries & data models (Step 5+)
│   ├── services/       # Business logic (Step 6+)
│   ├── templates/      # Jinja2 HTML templates (Step 3+)
│   └── static/         # CSS, JS, and images (Step 3+)
├── instance/           # Local SQLite database file (gitignored)
├── tests/              # Automated tests (Step 11)
├── config.py           # Environment configurations
├── run.py              # Application entry point
├── requirements.txt    # Python package dependencies
├── .env.example        # Sample environment variables
├── .gitignore          # Files excluded from Git tracking
├── REQUIREMENTS.md     # Full requirements & architecture specification
└── PROJECT_PROGRESS.md # Step-by-step build log
```

## Local Setup (Windows PowerShell)
1. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies (if not already installed):
   ```powershell
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` when ready to customize local environment variables.
4. Run the skeleton verification:
   ```powershell
   python run.py
   ```

## Git & GitHub Workflow
- **Local repository:** Initialized on branch `main` with `.gitignore` excluding `.venv/`, `.env`, `__pycache__/`, and `instance/*.db`.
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
