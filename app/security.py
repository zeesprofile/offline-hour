"""Security helpers: CSRF protection, current user loading, login_required."""

import hmac
import secrets
from functools import wraps

from flask import flash, g, jsonify, redirect, request, session, url_for

from app.models import user as user_model

# Request methods that change data and therefore need a CSRF token.
UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def _is_api_request():
    return request.path.startswith("/api/")


# ---------------------------------------------------------------------------
# CSRF protection
# ---------------------------------------------------------------------------

def csrf_token():
    """Return this session's CSRF token, creating one if needed."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


def protect_from_csrf():
    """Reject unsafe requests that do not carry the correct CSRF token."""
    if request.method not in UNSAFE_METHODS:
        return None

    sent = request.form.get("csrf_token") or request.headers.get("X-CSRFToken", "")
    expected = session.get("csrf_token", "")
    # compare_digest avoids leaking information through timing differences.
    if expected and hmac.compare_digest(sent.encode(), expected.encode()):
        return None

    if _is_api_request():
        return jsonify(status="error", message="Invalid or missing CSRF token."), 400
    flash("Your session expired or the form was invalid. Please try again.", "error")
    return redirect(url_for("auth.login_page"))


# ---------------------------------------------------------------------------
# Current user and login protection
# ---------------------------------------------------------------------------

def load_logged_in_user():
    """Put the logged-in user (or None) on `g.user` for this request."""
    if request.endpoint == "static":
        return
    g.user = None
    user_id = session.get("user_id")
    if user_id is None:
        return
    user = user_model.get_user_by_id(user_id)
    if user is None:
        session.clear()  # the account no longer exists
        return
    g.user = user


def log_in_user(user):
    """Start a fresh session for this user."""
    session.clear()  # drop any old session data (prevents session fixation)
    session["user_id"] = user["id"]
    session["username"] = user["username"]


def log_out_user():
    session.clear()


def login_required(view):
    """Decorator: only logged-in users may open this route.

    Put it BELOW the route decorator:
        @bp.get("/page")
        @login_required
        def page(): ...
    """
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.get("user") is None:
            if _is_api_request():
                return jsonify(status="error", message="Please log in."), 401
            flash("Please log in to continue.", "info")
            return redirect(url_for("auth.login_page"))
        return view(*args, **kwargs)

    return wrapped_view


def init_app(app):
    """Hook the security helpers into the Flask app."""
    app.before_request(protect_from_csrf)
    app.before_request(load_logged_in_user)
    # Lets templates write {{ csrf_token() }}
    app.jinja_env.globals["csrf_token"] = csrf_token