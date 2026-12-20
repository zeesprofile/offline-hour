"""SQLite database helpers for Offline Hour.

Contains the connection helper, schema creation, seed data and the
`flask init-db` command. Uses Python's built-in sqlite3 module only.
"""

import sqlite3
from datetime import datetime, timezone

import click
from flask import current_app, g
from flask.cli import with_appcontext


# ---------------------------------------------------------------------------
# Connection helpers
# ---------------------------------------------------------------------------

def get_db():
    """Return this request's database connection, creating it if needed."""
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE_PATH"])
        # Rows behave like dictionaries: row["title"]
        connection.row_factory = sqlite3.Row
        # SQLite does NOT enforce foreign keys unless this is switched on.
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(e=None):
    """Close the connection at the end of the request / app context."""
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def utc_now():
    """Return the current UTC time as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# Schema (follows REQUIREMENTS.md Section 11)
# ---------------------------------------------------------------------------

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    daily_goal_minutes INTEGER NOT NULL DEFAULT 60,
    current_streak INTEGER NOT NULL DEFAULT 0,
    longest_streak INTEGER NOT NULL DEFAULT 0,
    last_active_date TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL,
    color_hex TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    estimated_minutes INTEGER NOT NULL,
    is_default INTEGER NOT NULL DEFAULT 1,
    created_by_user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS offline_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    activity_id INTEGER REFERENCES activities(id) ON DELETE SET NULL,
    custom_activity_name TEXT,
    target_minutes INTEGER,
    duration_seconds INTEGER NOT NULL DEFAULT 0,
    paused_seconds INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL
        CHECK (status IN ('active', 'paused', 'completed', 'cancelled')),
    notes TEXT,
    started_at TEXT NOT NULL,
    paused_at TEXT,
    ended_at TEXT,
    session_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS daily_challenges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    suggested_minutes INTEGER NOT NULL DEFAULT 20,
    rotation_order INTEGER NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS user_challenge_completions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    challenge_id INTEGER NOT NULL
        REFERENCES daily_challenges(id) ON DELETE CASCADE,
    completed_date TEXT NOT NULL,
    completed_at TEXT NOT NULL,
    UNIQUE (user_id, challenge_id, completed_date)
);

-- Indexes: speed up the lookups the app will do most often.
CREATE INDEX IF NOT EXISTS idx_activities_category
    ON activities (category_id);
CREATE INDEX IF NOT EXISTS idx_activities_created_by
    ON activities (created_by_user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_user_date
    ON offline_sessions (user_id, session_date);
CREATE INDEX IF NOT EXISTS idx_sessions_user_status
    ON offline_sessions (user_id, status);
CREATE INDEX IF NOT EXISTS idx_completions_user_date
    ON user_challenge_completions (user_id, completed_date);

-- A user may have at most ONE active or paused session at a time.
CREATE UNIQUE INDEX IF NOT EXISTS idx_one_open_session_per_user
    ON offline_sessions (user_id)
    WHERE status IN ('active', 'paused');
"""


def init_db():
    """Create all tables and indexes (safe to run many times)."""
    db = get_db()
    db.executescript(SCHEMA_SQL)
    db.commit()


# ---------------------------------------------------------------------------
# Seed data (matches app/static/js/sample-data.js)
# ---------------------------------------------------------------------------

# (slug, name, description, color_hex)
DEFAULT_CATEGORIES = [
    ("reading", "Reading", "Screen-free reading with books, articles and poetry.", "#3B82F6"),
    ("creativity", "Creativity", "Drawing, writing and making music away from screens.", "#A855F7"),
    ("exercise", "Exercise", "Walking, stretching and movement without your phone.", "#22C55E"),
    ("learning", "Learning", "Studying on paper with active-recall techniques.", "#F59E0B"),
    ("relaxation", "Relaxation", "Quiet breaks that help you rest and reset.", "#14B8A6"),
    ("productivity", "Productivity", "Planning and organizing your space and your day.", "#6366F1"),
]

# (category_slug, title, description, estimated_minutes)
# Order matters: on a fresh database these get ids 1-18 like the frontend.
DEFAULT_ACTIVITIES = [
    ("reading", "Read 20 Pages of a Physical Book",
     "Pick up a paperback novel or non-fiction book, leave your phone in another room, and read uninterrupted.", 25),
    ("reading", "Printed Article & Highlighter Session",
     "Read a printed essay, magazine piece, or textbook chapter while annotating key ideas with a pen.", 20),
    ("reading", "Poetry or Short Story Quiet Break",
     "Read two short stories or a handful of poems slowly at your desk or near a window.", 15),
    ("creativity", "Pen & Paper Free Sketching",
     "Draw objects around your room, geometric patterns, or quick visual notes without looking at references online.", 30),
    ("creativity", "Handwritten Brain-Dump Journal",
     "Fill two notebook pages with thoughts, ideas, or reflections on how your week is going.", 15),
    ("creativity", "Acoustic Instrument or Rhythm Practice",
     "Practice scales, chords, or a piece from sheet music without using phone metronome apps.", 30),
    ("exercise", "Phone-Free Neighborhood Walk",
     "Leave your phone at home or tucked completely away and walk outside noticing your surroundings.", 30),
    ("exercise", "Full-Body Mobility & Stretching",
     "Follow a self-guided stretch routine for neck, shoulders, hips, and back after studying.", 15),
    ("exercise", "Bodyweight Strength Circuit",
     "Cycle through push-ups, squats, planks, and lunges at your own pace with zero screen breaks.", 25),
    ("learning", "Paper Flashcard Active Recall",
     "Quiz yourself using handwritten index cards on key formulas, definitions, or vocabulary.", 25),
    ("learning", "Textbook Practice Problem Set",
     "Solve practice exercises strictly on paper from a physical textbook or printed worksheet.", 45),
    ("learning", "Mind-Map a Tough Topic From Memory",
     "Take a blank A4 sheet and diagram everything you remember about one lecture topic before checking notes.", 20),
    ("relaxation", "Screen-Free Tea or Coffee Pause",
     "Brew a warm drink and sit quietly for 15 minutes without scrolling or checking notifications.", 15),
    ("relaxation", "Box Breathing & Quiet Meditation",
     "Sit comfortably and practice 4-4-4-4 breathing cycles to reset attention between classes.", 10),
    ("relaxation", "Evening Wind-Down Before Sleep",
     "Put your phone on charge across the room an hour before bed and unwind quietly.", 40),
    ("productivity", "Reset & Organize Study Desk",
     "Clear clutter, stack textbooks, sharpen pencils, and prepare a fresh workspace for tomorrow.", 20),
    ("productivity", "Handwrite Tomorrow's Top 3 Priorities",
     "Plan tomorrow's study blocks and errands on paper so your morning starts intentionally.", 15),
    ("productivity", "Backpack & Folder Tidy-Up",
     "Sort loose handouts into class folders and clear old receipts or scraps from your bag.", 20),
]

# (rotation_order, category_slug, title, description, suggested_minutes)
DEFAULT_CHALLENGES = [
    (1, "relaxation", "Eat One Meal Completely Screen-Free",
     "Leave your phone in another room or inside your bag during lunch or dinner. Focus on the meal or real-world conversation.", 25),
    (2, "exercise", "Take a 20-Minute Walk Without Earbuds",
     "Walk outside with no music or podcasts and simply notice the sounds and sights around you.", 20),
    (3, "productivity", "Handwrite Tomorrow's Study Plan",
     "Write down tomorrow's classes, deadlines and study blocks on paper before you go to bed.", 15),
    (4, "reading", "Read 15 Pages Before Checking Socials",
     "Start your day or your break with a physical book instead of your feed.", 20),
    (5, "creativity", "Sketch or Doodle for 15 Minutes",
     "Grab a pen and paper and draw anything you like. It does not need to be good.", 15),
    (6, "learning", "Review Flashcards Without Your Phone",
     "Use paper flashcards to test yourself on one subject with your phone out of reach.", 20),
    (7, "relaxation", "Keep Phone Outside Bedroom at Night",
     "Charge your phone in another room tonight and use a plain alarm clock instead.", 30),
    (8, "exercise", "Do a 10-Minute Stretch Routine",
     "Stretch your neck, shoulders, back and legs slowly with no screen guiding you.", 10),
    (9, "reading", "Read a Printed Article Start to Finish",
     "Choose a printed magazine or newspaper article and read it without interruptions.", 20),
    (10, "creativity", "Write a Handwritten Letter or Postcard",
     "Write a short note to a friend or family member and plan to send it.", 20),
    (11, "learning", "Explain One Concept Out Loud",
     "Pick a topic from class and explain it aloud as if teaching a friend, no notes or phone.", 15),
    (12, "relaxation", "Sit Quietly by a Window for 10 Minutes",
     "Do nothing except watch the world outside and let your mind settle.", 10),
    (13, "productivity", "Clean and Reset One Small Space",
     "Tidy a single shelf, drawer or corner so it feels fresh and ready to use.", 15),
    (14, "exercise", "Take the Long Way, Phone Left Behind",
     "Walk to your next destination by a longer route and leave your phone at home or in your bag.", 25),
]


def _seed_categories(db):
    for slug, name, description, color_hex in DEFAULT_CATEGORIES:
        # INSERT OR IGNORE skips rows that would break a UNIQUE rule.
        db.execute(
            "INSERT OR IGNORE INTO categories (name, slug, description, color_hex) "
            "VALUES (?, ?, ?, ?)",
            (name, slug, description, color_hex),
        )


def _seed_activities(db):
    category_ids = {
        row["slug"]: row["id"]
        for row in db.execute("SELECT id, slug FROM categories")
    }
    for slug, title, description, minutes in DEFAULT_ACTIVITIES:
        already_there = db.execute(
            "SELECT 1 FROM activities WHERE title = ? AND is_default = 1",
            (title,),
        ).fetchone()
        if already_there is None:
            db.execute(
                "INSERT INTO activities "
                "(category_id, title, description, estimated_minutes, is_default, created_at) "
                "VALUES (?, ?, ?, ?, 1, ?)",
                (category_ids[slug], title, description, minutes, utc_now()),
            )


def _seed_challenges(db):
    category_ids = {
        row["slug"]: row["id"]
        for row in db.execute("SELECT id, slug FROM categories")
    }
    for order, slug, title, description, minutes in DEFAULT_CHALLENGES:
        db.execute(
            "INSERT OR IGNORE INTO daily_challenges "
            "(category_id, title, description, suggested_minutes, rotation_order) "
            "VALUES (?, ?, ?, ?, ?)",
            (category_ids[slug], title, description, minutes, order),
        )


def seed_db():
    """Insert default categories, activities and challenges (idempotent)."""
    db = get_db()
    _seed_categories(db)
    _seed_activities(db)
    _seed_challenges(db)
    db.commit()


# ---------------------------------------------------------------------------
# Flask integration
# ---------------------------------------------------------------------------

@click.command("init-db")
@with_appcontext
def init_db_command():
    """Create the tables and insert the default data."""
    init_db()
    seed_db()
    click.echo(f"Database ready: {current_app.config['DATABASE_PATH']}")


def init_app(app):
    """Hook the database helpers into the Flask app."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)