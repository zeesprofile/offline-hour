"""Registration and login logic (validation, hashing, lookups)."""

import re
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from app.models import user as user_model

USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_.-]{3,30}")
EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
ALLOWED_GOALS = (30, 45, 60, 90)
DEFAULT_GOAL = 60
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


def validate_registration(form):
    """Check the registration form. Returns (clean_values, errors)."""
    username = form.get("username", "").strip()
    email = form.get("email", "").strip().lower()
    password = form.get("password", "")
    confirm = form.get("confirm_password", "")

    try:
        goal = int(form.get("daily_goal_minutes", DEFAULT_GOAL))
    except ValueError:
        goal = None

    errors = {}

    if not USERNAME_PATTERN.fullmatch(username):
        errors["username"] = "Username must be 3-30 characters (letters, numbers, _ . -)."
    elif user_model.get_user_by_username(username):
        errors["username"] = "That username is already taken."

    if len(email) > 254 or not EMAIL_PATTERN.fullmatch(email):
        errors["email"] = "Please enter a valid email address."
    elif user_model.get_user_by_email(email):
        errors["email"] = "An account with that email already exists."

    if len(password) < MIN_PASSWORD_LENGTH:
        errors["password"] = f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."
    elif len(password) > MAX_PASSWORD_LENGTH:
        errors["password"] = f"Password must be at most {MAX_PASSWORD_LENGTH} characters long."
    elif confirm != password:
        errors["confirm_password"] = "Passwords do not match."

    if goal not in ALLOWED_GOALS:
        errors["form"] = "Please choose a valid daily goal."
        goal = DEFAULT_GOAL

    # The password is deliberately NOT returned, so it is never shown again.
    values = {"username": username, "email": email, "daily_goal_minutes": goal}
    return values, errors


def register_user(form):
    """Validate, hash the password and create the user.

    Returns (user_id, values, errors). user_id is None if anything failed.
    """
    values, errors = validate_registration(form)
    if errors:
        return None, values, errors

    password_hash = generate_password_hash(form["password"])
    try:
        user_id = user_model.create_user(
            values["username"], values["email"], password_hash
        )
    except sqlite3.IntegrityError:
        # Two people registered the same name at the same moment.
        return None, values, {"form": "That username or email is already registered."}

    user_model.update_daily_goal(user_id, values["daily_goal_minutes"])
    return user_id, values, {}


def authenticate(identity, password):
    """Return the user row if the email/username and password match, else None."""
    identity = identity.strip()
    if not identity or not password or len(password) > MAX_PASSWORD_LENGTH:
        return None

    # Usernames cannot contain "@", so "@" means the person typed an email.
    if "@" in identity:
        user = user_model.get_user_by_email(identity)
    else:
        user = user_model.get_user_by_username(identity)

    if user is None or not check_password_hash(user["password_hash"], password):
        return None
    return user