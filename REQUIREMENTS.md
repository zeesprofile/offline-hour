# Offline Hour — Software Requirements & Architecture Specification

**Document Version:** 1.0  
**Project Name:** Offline Hour  
**Development Step:** Step 1 — Project Planning  
**Technology Stack:** HTML5, CSS3, Vanilla JavaScript, Python Flask, SQLite, Git/GitHub, Render  

---

## 1. Project Objective

**Offline Hour** is a full-stack web application designed to help students spend intentional, distraction-free time away from their phones and digital screens. It gives students structured offline activity ideas, a reliable focus timer, daily offline challenges, streak tracking, and meaningful statistics to build healthier digital habits over time.

Beyond the product itself, this project is structured as a clean, well-documented learning codebase so every architectural layer (frontend, backend, database, authentication, testing, and deployment) is understandable, explainable, and maintainable.

---

## 2. Target Users

### Primary Audience
- **College and High School Students (ages 16–25):** Students struggling with smartphone distraction, social media scrolling, and study procrastination who want a structured, motivating way to reclaim 30–60+ minutes of offline focus daily.

### User Needs & Goals
- **Low friction:** Quickly pick an offline activity and start a session without complicated setup.
- **Calm interface:** A clean, distraction-free design that encourages stepping away from screens rather than keeping users hooked on the app itself.
- **Accountability & Motivation:** Visual streaks, daily challenges, and cumulative hours offline to reinforce daily consistency.
- **Privacy & Ownership:** Personal account where session logs and reflections stay private to the user.

---

## 3. Problem Statement

Modern students rely on phones and laptops for academics, which blurs the line between productive work and constant digital distraction. Common barriers to disconnecting include:
1. **Decision fatigue:** Wanting to put the phone down, but not knowing what offline activity to do instead.
2. **Lack of reliable tracking:** Using a phone timer to stay off a phone is counterproductive because picking up the phone to check the timer triggers notification checking.
3. **Invisible progress:** Occasional offline breaks feel unrewarding when there is no record of cumulative hours, consistency streaks, or personal growth.

---

## 4. Proposed Solution

**Offline Hour** solves these problems through a calm web companion that students open on their computer (or start before placing their phone out of reach):
- A **curated Offline Activity Library** categorized by mood and goal (Reading, Creativity, Exercise, Learning, Relaxation, Productivity).
- A **timestamp-accurate Offline Timer** that reliably tracks active vs. paused duration even if a browser tab sleeps or the page refreshes.
- **Daily Challenges** that offer one fresh, bite-sized offline goal each day.
- **Session History, Streaks, and Progress Statistics** that turn short daily breaks into measurable long-term habits.

---

## 5. Complete Feature Descriptions

### A. User Authentication
- **Registration:** New users create an account using a unique username, unique email address, and password (with confirmation).
- **Login & Logout:** Registered users sign in via email/username and password; logout clears their server-side session safely.
- **Secure Password Hashing:** Passwords are never stored in plain text. They are salted and hashed using Werkzeug's cryptographic hashing functions before saving to SQLite.
- **Session Management:** Flask signed session cookies (`HttpOnly`, `SameSite=Lax`) maintain login state across page navigations.
- **Input Validation:** Both frontend (HTML5 attributes + JavaScript feedback) and backend (strict Python validation) validate field formats, lengths, and uniqueness.

### B. Dashboard
- **Personalized Welcome:** Greets the logged-in user by username and displays the current date.
- **Daily Progress Summary:** Shows total offline minutes completed today compared against the user's daily goal (default: 60 minutes).
- **Today's Recommended / Active Activity:** Displays a quick-start card for the user's selected offline activity or a suggested activity.
- **Streak Overview:** Prominently displays `Current Streak` and `Longest Streak`.
- **Total Offline Time:** Lifetime cumulative offline hours and minutes.
- **Quick Navigation:** One-click links/actions to Start Timer, Browse Activities, Check Today's Challenge, and View History/Stats.

### C. Offline Timer
- **Session Setup:** Choose an activity from the library or enter a custom offline activity, and optionally pick a target duration (e.g., 15, 25, 45, 60 minutes, or open-ended stopwatch mode).
- **Timer Controls:** Start, Pause, Resume, End & Save, and Discard/Cancel.
- **Accurate Duration Tracking:** Uses server-persisted UTC timestamps and accumulated pause intervals rather than relying only on browser `setInterval` ticks.
- **Persistence & Recovery:** Active and paused sessions are saved in SQLite (and mirrored locally in `localStorage` for instant UI rendering), so refreshing the browser or briefly closing the tab does not lose progress.
- **Completion Summary:** Displays total active offline time, activity completed, streak impact, and an optional reflection note field.

### D. Offline Activity Library
- **Curated Collection:** Pre-seeded offline activities across 6 core categories:
  1. **Reading** (books, magazines, printed articles)
  2. **Creativity** (sketching, journaling, music practice, crafting)
  3. **Exercise** (walking without phone, stretching, bodyweight workout, sports)
  4. **Learning** (paper flashcards, textbook problem sets, language workbook)
  5. **Relaxation** (meditation, breathing exercises, tea break, sitting outside)
  6. **Productivity** (desk cleanup, handwritten planner, meal prep, organizing notes)
- **Filtering & Search:** Filter activities by category and search by keyword or estimated duration.
- **Activity Details & Selection:** Shows title, category, description, and estimated minutes; clicking "Start This Activity" sends the selection directly into the Offline Timer.

### E. Daily Challenges
- **Daily Offline Prompt:** Presents one featured daily challenge per calendar day (rotating through a curated challenge pool).
- **Challenge Details:** Includes challenge title, description, category tag, and suggested duration.
- **Completion Tracking:** Users can mark today's challenge as completed (with a confirmation note or paired session) and view whether today's status is `Pending` or `Completed`.
- **Duplicate Prevention:** Database constraints prevent marking the exact same challenge complete multiple times on the same date.

### F. Session History
- **Session Log:** Reverse-chronological table/list of past completed offline sessions.
- **Key Columns:** Date, activity title, category, duration, and completion status.
- **Session Detail View/Modal:** Clicking any session displays exact start/end timestamps, paused time, and user reflection notes.
- **Filtering:** Filter history by activity category or date window.

### G. Streak Tracking
- **Consecutive Day Tracking:** Increments the user's `current_streak` when they complete a qualifying offline session on consecutive calendar days.
- **Longest Streak Record:** Automatically updates `longest_streak` whenever `current_streak` exceeds it.
- **Reset Logic:** Resets `current_streak` appropriately if one or more full calendar days are missed without a qualifying session.

### H. Progress Statistics
- **Lifetime Totals:** Total offline hours/minutes, total completed sessions, average session length, and total daily challenges completed.
- **Time-Window Metrics:** Daily minutes for the past 7 days and weekly totals.
- **Category Breakdown:** Distribution of offline minutes and session counts across the 6 activity categories.
- **Visualizations:** Clean, responsive charts/bars showing daily focus trends and category distribution.

---

## 6. User Journeys

### Journey 1: New Student Onboarding
1. Student visits the landing page (`/`) and reads how Offline Hour works.
2. Clicks **Get Started / Register** (`/register`), enters username, email, and password.
3. Backend validates inputs, hashes the password, creates the user in SQLite, initializes session cookies, and redirects to `/dashboard`.
4. Student sees a clean dashboard showing 0 minutes today, a 0-day streak, today's Daily Challenge, and a clear call-to-action to pick an activity or start a timer.

### Journey 2: Choosing an Activity & Completing an Offline Session
1. From the dashboard, student clicks **Browse Activities** (`/activities`).
2. Filters by **Reading**, sees *"Read 20 Pages of a Physical Book (25 min)"*, and clicks **Select & Start Timer**.
3. Student arrives at `/timer` with the activity pre-selected and clicks **Start Session**.
4. Backend creates an `active` record in `offline_sessions` with `started_at`. Student puts their phone away.
5. Midway, student pauses for 3 minutes (`Pause`), then resumes (`Resume`).
6. After 28 active minutes, student clicks **End & Save Session**, adds a brief reflection note, and submits.
7. Backend computes exact active seconds, marks the session `completed`, updates the user's streak, and displays a **Session Completion Summary**.

### Journey 3: Completing a Daily Challenge
1. Student checks **Today's Challenge** on `/dashboard` or `/challenges` (e.g., *"Eat one meal completely screen-free"*).
2. After completing the meal offline, student clicks **Mark Challenge Complete**.
3. Backend records the completion in `user_challenge_completions` for today's date and updates the UI status badge to `Completed`.

### Journey 4: Reviewing History & Progress Analytics
1. Student visits `/history` to review past sessions and reads a reflection note from last Tuesday's study session.
2. Student visits `/stats` to see total offline hours, a 7-day bar chart of daily minutes, and which category (e.g., Reading vs. Exercise) receives the most offline time.

### Journey 5: Recovering an Interrupted Timer
1. Student starts a 30-minute session on `/timer`, then accidentally closes or refreshes the browser tab after 10 minutes.
2. Student reopens `/timer` (or `/dashboard`, which prompts them with an **"Active Session in Progress"** banner).
3. Because the session start timestamp was saved in SQLite, the timer immediately restores at ~10:00 elapsed and continues accurately without losing data.

---

## 7. Functional Requirements

| ID | Module | Requirement |
| :--- | :--- | :--- |
| **FR-01** | Auth | Users must be able to register with a unique username (3–30 chars), valid unique email, and password (minimum 8 chars). |
| **FR-02** | Auth | Users must be able to log in with email/username and password and log out at any time. |
| **FR-03** | Auth | Unauthenticated users must be redirected (pages) or receive `401 Unauthorized` (APIs) when accessing protected routes. |
| **FR-04** | Dashboard | Authenticated users must see their username, daily progress, current streak, total offline time, today's challenge, and quick actions. |
| **FR-05** | Activities | The system must seed a library of offline activities organized into at least 6 categories. |
| **FR-06** | Activities | Users must be able to view, filter by category, search, and select an activity to load into the timer. |
| **FR-07** | Timer | Users must be able to start, pause, resume, end/save, and discard an offline session. |
| **FR-08** | Timer | Active/paused session state must persist across browser refreshes until explicitly ended or discarded. |
| **FR-09** | Timer | Completed sessions must save duration, activity reference, timestamps, date, and optional reflection notes, and show a summary. |
| **FR-10** | Challenges | The system must display a Daily Challenge for the current date with title, description, and completion status. |
| **FR-11** | Challenges | Users must be able to mark today's challenge complete once per day and view past challenge completions. |
| **FR-12** | History | Users must be able to view a paginated/chronological list of only their own completed sessions and inspect individual details. |
| **FR-13** | Streaks | The system must calculate and update `current_streak` and `longest_streak` when qualifying sessions are completed. |
| **FR-14** | Statistics | Users must be able to view total offline time, session counts, 7-day/weekly trends, and category distributions visually. |

---

## 8. Non-Functional Requirements

- **NFR-01 — Usability & Responsive Design:** All pages must adapt cleanly across desktop (1280px+), tablet (768px), and mobile (375px+) viewports using clean CSS Flexbox/Grid without horizontal overflow.
- **NFR-02 — Performance:** Standard page loads and database queries should respond in under 200ms locally using indexed primary/foreign keys and simple SQL aggregations.
- **NFR-03 — Security:** Passwords must be hashed; all SQL queries must use parameterized placeholders; user-owned data queries must strictly filter by `session["user_id"]`; state-changing forms/APIs must include CSRF protection.
- **NFR-04 — Reliability & Data Integrity:** Foreign key enforcement (`PRAGMA foreign_keys = ON;`) must be enabled on every SQLite connection; timer elapsed calculations must use UTC timestamps rather than unreliable JS tick counters.
- **NFR-05 — Maintainability & Educational Clarity:** Codebase must follow Flask Blueprints and a clean `routes / services / models` layout with beginner-friendly comments and docstrings.
- **NFR-06 — Deployment Readiness:** Configuration values (`SECRET_KEY`, `DATABASE_PATH`, `FLASK_ENV`) must be read from environment variables with safe development defaults and Gunicorn compatibility for Render.

---

## 9. Technology Architecture

Offline Hour follows a **3-Layer Monolithic Web Architecture** tailored for clarity and simplicity:

```
+-------------------------------------------------------------------+
| 1. PRESENTATION LAYER (Client Browser)                            |
|    - HTML5 Templates (rendered via Jinja2)                        |
|    - CSS3 (custom design system, responsive Grid/Flexbox)         |
|    - Vanilla JavaScript (Timer UI, fetch() API calls, charts)     |
+-------------------------------------------------------------------+
                 |  HTTP Requests (HTML & JSON)
                 v
+-------------------------------------------------------------------+
| 2. APPLICATION LAYER (Python Flask Server)                        |
|    - Application Factory (app/__init__.py)                        |
|    - Routes / Blueprints (auth, main, activities, timer, stats)   |
|    - Business Logic Services (streak, timer duration, analytics)  |
|    - Auth & Validation Helpers                                    |
+-------------------------------------------------------------------+
                 |  Parameterized SQL (sqlite3)
                 v
+-------------------------------------------------------------------+
| 3. DATA LAYER (SQLite Database)                                   |
|    - Local relational database file (instance/offline_hour.db)    |
|    - Enforced foreign keys & normalized tables                    |
+-------------------------------------------------------------------+
```

### Why Python's Built-in `sqlite3` Instead of an ORM (like SQLAlchemy)?
- Keeps dependencies minimal and avoids extra framework abstractions.
- Teaches real SQL (`CREATE TABLE`, `SELECT`, `INSERT`, `UPDATE`, `JOIN`, `GROUP BY`) directly, aligning with the goal of deeply understanding how data is stored and retrieved.

### Planned Project Directory Structure
```text
offline-hour/
├── app/
│   ├── __init__.py          # Flask app factory, config, blueprint registration
│   ├── db.py                # SQLite connection helper & schema initialization
│   ├── routes/              # HTTP route handlers (Blueprints)
│   ├── services/            # Business logic (streaks, stats, challenges, auth)
│   ├── models/              # Data access functions (SQL queries per entity)
│   ├── templates/           # Jinja2 HTML pages and reusable partials
│   └── static/
│       ├── css/             # Stylesheets
│       ├── js/              # Client-side scripts (timer, API calls, charts)
│       └── images/          # Icons / illustrations
├── instance/                # Local runtime SQLite database (gitignored)
├── tests/                   # Automated unit & route tests (pytest)
├── config.py                # Environment-based configuration classes
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
├── .env.example             # Sample environment variables (safe to commit)
├── .gitignore               # Excluded files (.venv, instance/*.db, .env)
├── README.md                # Project setup & usage instructions
├── REQUIREMENTS.md          # This specification document
└── PROJECT_PROGRESS.md      # Live step-by-step build log
```

---

## 10. Frontend / Backend Communication

Offline Hour uses a **Hybrid Server-Rendered + JSON API** communication pattern:

1. **Page Navigation (Standard HTTP `GET`):**
   - When the user clicks a link (e.g., `/dashboard` or `/history`), the browser sends an HTTP `GET` request.
   - Flask checks authentication, queries SQLite for page data, renders a Jinja2 HTML template, and returns complete HTML (`200 OK`).
2. **Form Submissions & Interactive Actions (HTTP `POST` / `PATCH` / `DELETE`):**
   - Classic forms (Login, Register) or dynamic JavaScript actions (`fetch('/api/sessions/start', { method: 'POST', ... })`) send data to Flask.
   - API endpoints validate the request, check the user's session, update SQLite, and return structured JSON:
     - Success example (`201 Created`): `{"status": "ok", "session_id": 14, "started_at": "2026-12-09T15:30:00Z"}`
     - Validation error (`400 Bad Request`): `{"status": "error", "message": "Session duration must be positive."}`
   - Frontend JavaScript reads the JSON response and updates the DOM smoothly without reloading the entire page.

---

## 11. Database Planning

All tables will be created in SQLite with `PRAGMA foreign_keys = ON;`.

### Entity-Relationship Summary
- A **User** owns many **Offline Sessions** (`1 : N`).
- A **User** records many **Challenge Completions** (`1 : N`).
- A **Category** groups many **Activities** (`1 : N`) and **Daily Challenges** (`1 : N`).
- An **Activity** can appear in many **Offline Sessions** (`1 : N`).
- **Users** and **Daily Challenges** have a Many-to-Many relationship (`M : N`) resolved via `user_challenge_completions`.

### Proposed Tables & Fields

#### 1. `users`
| Column | Type | Constraints | Purpose |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique user identifier |
| `username` | TEXT | UNIQUE, NOT NULL | Display & login name |
| `email` | TEXT | UNIQUE, NOT NULL | Login email (stored lowercase) |
| `password_hash` | TEXT | NOT NULL | Salted cryptographic password hash |
| `daily_goal_minutes` | INTEGER | NOT NULL, DEFAULT 60 | Target offline minutes per day |
| `current_streak` | INTEGER | NOT NULL, DEFAULT 0 | Current consecutive active days |
| `longest_streak` | INTEGER | NOT NULL, DEFAULT 0 | Best consecutive active days achieved |
| `last_active_date` | TEXT | NULL | Most recent qualifying date (`YYYY-MM-DD`) |
| `created_at` | TEXT | NOT NULL | Account creation UTC timestamp |

#### 2. `categories`
| Column | Type | Constraints | Purpose |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique category identifier |
| `name` | TEXT | UNIQUE, NOT NULL | Display name (e.g., Reading, Exercise) |
| `slug` | TEXT | UNIQUE, NOT NULL | URL-safe key (e.g., `reading`) |
| `description` | TEXT | NOT NULL | Brief summary of the category |
| `color_hex` | TEXT | NOT NULL | Accent color for UI badges/charts |

#### 3. `activities`
| Column | Type | Constraints | Purpose |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique activity identifier |
| `category_id` | INTEGER | NOT NULL, FK -> `categories(id)` | Associated category |
| `title` | TEXT | NOT NULL | Short activity name |
| `description` | TEXT | NOT NULL | Guidance on how to do the activity |
| `estimated_minutes` | INTEGER | NOT NULL | Suggested duration in minutes |
| `is_default` | INTEGER | NOT NULL, DEFAULT 1 | `1` for built-in seed, `0` for custom |
| `created_by_user_id` | INTEGER | NULL, FK -> `users(id)` ON DELETE CASCADE | Null for global items; user ID for custom |
| `created_at` | TEXT | NOT NULL | Creation UTC timestamp |

#### 4. `offline_sessions`
| Column | Type | Constraints | Purpose |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique session identifier |
| `user_id` | INTEGER | NOT NULL, FK -> `users(id)` ON DELETE CASCADE | Owner of the session |
| `activity_id` | INTEGER | NULL, FK -> `activities(id)` ON DELETE SET NULL | Linked library activity (optional) |
| `custom_activity_name` | TEXT | NULL | Label if user ran a custom/free session |
| `target_minutes` | INTEGER | NULL | Optional planned goal duration |
| `duration_seconds` | INTEGER | NOT NULL, DEFAULT 0 | Final active offline duration (excluding pauses) |
| `paused_seconds` | INTEGER | NOT NULL, DEFAULT 0 | Cumulative paused duration |
| `status` | TEXT | NOT NULL, CHECK IN (`active`,`paused`,`completed`,`cancelled`) | Current lifecycle state |
| `notes` | TEXT | NULL | Optional post-session reflection |
| `started_at` | TEXT | NOT NULL | Session start UTC ISO-8601 timestamp |
| `paused_at` | TEXT | NULL | Timestamp when last paused (if paused) |
| `ended_at` | TEXT | NULL | Completion/cancellation UTC timestamp |
| `session_date` | TEXT | NOT NULL | Calendar date (`YYYY-MM-DD`) for daily stats |

#### 5. `daily_challenges`
| Column | Type | Constraints | Purpose |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique challenge identifier |
| `category_id` | INTEGER | NULL, FK -> `categories(id)` ON DELETE SET NULL | Related category |
| `title` | TEXT | NOT NULL | Challenge headline |
| `description` | TEXT | NOT NULL | Actionable instructions for the day |
| `suggested_minutes` | INTEGER | NOT NULL, DEFAULT 20 | Recommended time commitment |
| `rotation_order` | INTEGER | UNIQUE, NOT NULL | Deterministic daily rotation index |

#### 6. `user_challenge_completions`
| Column | Type | Constraints | Purpose |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique completion record |
| `user_id` | INTEGER | NOT NULL, FK -> `users(id)` ON DELETE CASCADE | User who completed challenge |
| `challenge_id` | INTEGER | NOT NULL, FK -> `daily_challenges(id)` ON DELETE CASCADE | Completed challenge |
| `completed_date` | TEXT | NOT NULL | Calendar date (`YYYY-MM-DD`) |
| `completed_at` | TEXT | NOT NULL | Exact UTC timestamp |
| *(Constraint)* | UNIQUE | `(user_id, challenge_id, completed_date)` | Prevents duplicate daily marks |

---

## 12. Authentication Planning

1. **Password Storage:** Use `werkzeug.security.generate_password_hash(password)` on registration and `check_password_hash(stored_hash, candidate)` on login.
2. **Session Cookies:** Store minimal identity (`user_id`, `username`) in Flask's signed session cookie. Set `SESSION_COOKIE_HTTPONLY = True` and `SESSION_COOKIE_SAMESITE = "Lax"`. Set `SESSION_COOKIE_SECURE = True` when deployed behind HTTPS on Render.
3. **Route Protection:** Implement a `@login_required` Python decorator.
   - Standard browser page routes redirect unauthenticated users to `/login` with a friendly flash message.
   - `/api/*` endpoints return `401 Unauthorized` JSON so JavaScript handles expired sessions cleanly.
4. **Input Validation Rules:**
   - Trim whitespace on usernames/emails; normalize emails to lowercase.
   - Reject missing fields, invalid email syntax, usernames with disallowed characters, and weak/short passwords (< 8 characters).
   - Provide clear, non-leaky login error messages (e.g., *"Invalid email/username or password"* rather than revealing whether an email exists).

---

## 13. Timer Logic Planning

Naive JavaScript timers (`setInterval` incrementing a counter every 1000ms) drift when browsers throttle background tabs or when a laptop goes to sleep. Offline Hour solves this with **Timestamp-Anchored State**:

1. **Starting a Session:**
   - User clicks **Start**. Frontend sends `POST /api/sessions/start` with `activity_id` (or `custom_activity_name`), `target_minutes`, and local `session_date` (`YYYY-MM-DD`).
   - Backend checks that the user does not already have another `active`/`paused` session (preventing ghost duplicates), inserts a row with `status = 'active'`, `started_at = utcnow()`, `paused_seconds = 0`, and returns the session object.
2. **Live Display Calculation:**
   - Every ~500ms, frontend computes elapsed active time strictly from timestamps:
     $$\text{active\_seconds} = (\text{now} - \text{started\_at}) - \text{paused\_seconds}$$
   - If a target duration was chosen (countdown mode), remaining time is $\max(0, \text{target\_seconds} - \text{active\_seconds})$.
3. **Pausing & Resuming:**
   - **Pause:** `POST /api/sessions/<id>/pause` sets `status = 'paused'` and records `paused_at = utcnow()`. While paused, elapsed time freezes at `(paused_at - started_at) - paused_seconds`.
   - **Resume:** `POST /api/sessions/<id>/resume` calculates `pause_delta = utcnow() - paused_at`, adds it to `paused_seconds`, clears `paused_at`, and sets `status = 'active'`.
4. **Ending & Saving:**
   - **End:** `POST /api/sessions/<id>/complete` computes the final active seconds on the server (accounting for any final pause segment if ended while paused), saves `duration_seconds`, sets `status = 'completed'`, `ended_at = utcnow()`, saves optional `notes`, updates the user's streak if eligible, and returns the completion summary.
   - **Discard:** `POST /api/sessions/<id>/cancel` marks `status = 'cancelled'` so accidental starts do not pollute stats or streaks.
5. **Refresh & Interruption Recovery:**
   - Loading `/timer` (or `/dashboard`) queries `GET /api/sessions/current`. If an `active` or `paused` session exists in SQLite, the UI automatically restores the timer at the exact elapsed second.

---

## 14. Streak Calculation Planning

1. **Qualifying Session Threshold:**
   - A completed session counts toward a daily streak if `duration_seconds >= MIN_STREAK_SECONDS` (default proposal: `300` seconds / 5 minutes, configurable in `config.py`). Very brief accidental sessions (< 5 minutes) still appear in history if saved, or can be discarded, without artificially inflating streaks.
2. **Date Consistency:**
   - The client submits its local calendar date (`YYYY-MM-DD`), which the server validates to be within ±1 day of server UTC date (preventing forged far-past/future dates while respecting the student's local midnight).
3. **State Transitions on Qualifying Completion (`today`):**
   - **Same day (`last_active_date == today`):** Already active today. `current_streak` remains unchanged.
   - **Consecutive day (`last_active_date == today - 1 day`):** `current_streak += 1`, `last_active_date = today`.
   - **First session or broken streak (`last_active_date is None` or `last_active_date < today - 1 day`):** `current_streak = 1`, `last_active_date = today`.
   - **Longest Streak Check:** Always update `longest_streak = max(longest_streak, current_streak)`.
4. **Read-Time Display Check:**
   - When loading the dashboard/stats, if `last_active_date` is strictly earlier than `yesterday`, the UI treats `displayed_current_streak` as `0` (so stale streaks don't mislead the user before their next session).

---

## 15. Security Considerations

1. **SQL Injection Prevention:** Always use parameterized SQL queries (`?` placeholders in `sqlite3`), never f-strings or `+` concatenation for user input.
2. **Cross-Site Scripting (XSS) Prevention:** Rely on Jinja2's auto-escaping in HTML templates, and use `element.textContent` (never unescaped `innerHTML`) when rendering user-entered strings (usernames, custom activity names, reflection notes) in JavaScript.
3. **Cross-Site Request Forgery (CSRF) Protection:** Generate a per-session CSRF token stored in Flask `session` and validate it on all state-changing `POST`/`PATCH`/`DELETE` form submissions and `fetch()` API requests.
4. **Broken Access Control (IDOR) Prevention:** Every query that reads, modifies, pauses, resumes, completes, or inspects a session or completion record must verify `AND user_id = ?` against the logged-in user's ID.
5. **Secrets Management:** Keep `SECRET_KEY` and environment settings in `.env` locally (gitignored) and Render Environment Variables in production. Provide `.env.example` with placeholders only.
6. **Production Hardening:** Run with `FLASK_DEBUG = False`, use secure cookie flags in HTTPS production, and return friendly custom `404` / `500` error pages without exposing stack traces.

---

## 16. Project Limitations

1. **No System-Level Phone Blocking:** As a browser-based web app, Offline Hour cannot lock apps, silence notifications, or intercept OS Screen Time controls on iOS/Android. It relies on user commitment.
2. **SQLite Ephemeral Storage on Render (Critical Deployment Constraint):**
   - On Render's free web service tier, the local filesystem is **ephemeral** — whenever the server sleeps, restarts, or redeploys, local files (including `instance/offline_hour.db`) are wiped back to the repository state.
   - To persist user accounts and session data in production on Render, we will need either **Render Persistent Disk** (requires a paid web service plan), **an external hosted SQLite/libSQL service (e.g., Turso)**, or **migrating the production DB adapter to Render PostgreSQL** during Step 12. We will revisit and choose the best path before deployment.
3. **No Email Service in Core MVP:** Password reset emails and email verification links are excluded from the initial 12-step scope to avoid third-party SMTP dependencies.
4. **Internet Required to Sync:** While elapsed time uses timestamp math, saving a completed session to the server requires network connectivity when clicking End & Save.

---

## 17. Future Improvements

- **Custom User Activities:** Allow students to save personal recurring offline activities into their own library (`created_by_user_id` column is already planned in `activities`).
- **Audio Chime & Browser Notifications:** Gentle acoustic chime when a target countdown reaches 00:00.
- **Data Export:** Download session history and reflection journals as CSV or printable summary.
- **PWA / Offline Sync:** Service Worker caching so sessions can start and queue offline, syncing automatically once back online.
- **Accountability Friends / Opt-In Study Rooms:** Share weekly offline hour milestones with classmates.
- **PostgreSQL Production Adapter:** Seamless transition from local SQLite to managed PostgreSQL for high concurrency.

---

## 18. 12-Step Development Roadmap

| Step | Milestone | Primary Deliverable | Status |
| :--- | :--- | :--- | :--- |
| **Step 1** | Project Planning | `REQUIREMENTS.md` & `PROJECT_PROGRESS.md` | **Completed** |
| **Step 2** | Project Setup & Git/GitHub | Virtual env, folder structure, dependencies, `.gitignore`, Git init | **Completed** |
| **Step 3** | Frontend Design | Complete responsive UI & navigation with sample data | **Completed (UI Shell; live Chrome QA pending)** |
| **Step 4** | Flask Backend Setup | Flask app factory, routes, Jinja2 `base.html`, error handling | **Completed** |
| **Step 5** | SQLite Database | Schema creation, DB helper, seed data, CRUD operations | Pending (Next) |
| **Step 6** | User Authentication | Registration, login, logout, hashing, sessions, protected routes | Pending |
| **Step 7** | Dashboard & Activity Library | Live DB-backed dashboard, categories, activity browsing & selection | Pending |
| **Step 8** | Offline Timer | Timestamp-based timer, pause/resume/save, refresh recovery | Pending |
| **Step 9** | Daily Challenges & History | Daily challenge completion, session log, session detail view | Pending |
| **Step 10** | Streaks & Progress Stats | Streak logic, total hours, daily/weekly & category charts | Pending |
| **Step 11** | Testing, Debugging & Security | Automated tests, edge-case checks, input & security audit | Pending |
| **Step 12** | GitHub & Render Deployment | Production config, persistence strategy, Gunicorn, live deploy | Pending |

---

## 19. Implementation Status vs. Original Requirements (Audit Baseline: 2026-12-18)

- **Implemented & Verified:** Project structure, `.venv`, `config.py`, `run.py`, Flask application factory (`app/__init__.py`), 7 route Blueprints (`app/routes/*.py`), custom `404`/`405`/`500` error handlers (`app/routes/errors.py`), Jinja2 `base.html` inheritance across 12 templates, modular CSS design system, and interactive sample-data JavaScript views (`app/static/js/*.js`).
- **Not Yet Implemented (Planned for Steps 5–12):** SQLite schema (`users`, `categories`, `activities`, `offline_sessions`, `daily_challenges`, `user_challenge_completions`), `POST` auth routes & password hashing, `@login_required` guards, CSRF protection, live database-backed dashboard/activities/timer/challenges/history/stats APIs, `pytest` suite, and Render production persistence setup.
- **For Full Current State & Handoff Context:** See [PROJECT_HANDOFF.md](PROJECT_HANDOFF.md) and [PROJECT_PROGRESS.md](PROJECT_PROGRESS.md).
