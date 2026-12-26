"""Timer page, timer API and session history page routes."""

import sqlite3

from flask import Blueprint, flash, g, jsonify, render_template, request

from app.db import get_db
from app.models import activity as activity_model
from app.models import session as session_model
from app.security import login_required
from app.services import timer_service as timer

sessions_bp = Blueprint("sessions", __name__)

NOT_FOUND = "Session not found."


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

@sessions_bp.get("/timer")
@login_required
def timer_page():
    """Render the timer. The dropdown holds defaults + this user's own activities."""
    activities = activity_model.list_activities(user_id=g.user["id"])

    # ?activityId=... is only used if it matches an activity this user may use.
    raw = request.args.get("activityId", "").strip()
    selected_value = ""
    if raw == "custom":
        selected_value = "custom"
    elif raw:
        if raw in {str(a["id"]) for a in activities}:
            selected_value = raw
        else:
            flash("That activity is not available, so none was pre-selected.", "error")

    return render_template(
        "timer.html", activities=activities, selected_value=selected_value
    )


@sessions_bp.get("/history")
@login_required
def history_page():
    """Render the session history page (login required)."""
    return render_template("history.html")


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------

def _json_error(message, status, **extra):
    payload = {"status": "error", "message": message}
    payload.update(extra)
    return jsonify(payload), status


def _session_response(session_id, now, status=200):
    """Re-read the session from the database and return it as JSON."""
    row = session_model.get_session(session_id, g.user["id"])
    return jsonify(status="ok", session=timer.session_to_dict(row, now)), status


def _find_session(session_id):
    """The session, but only if it belongs to the logged-in user."""
    if session_id >= timer.MAX_ID:
        return None
    return session_model.get_session(session_id, g.user["id"])


# ---------------------------------------------------------------------------
# Timer API
# ---------------------------------------------------------------------------

@sessions_bp.post("/api/sessions/start")
@login_required
def api_start():
    user_id = g.user["id"]
    values, error = timer.parse_start_request(request.get_json(silent=True), user_id)
    if error:
        return _json_error(*error)

    now = timer.now_utc()
    current = session_model.get_current_session(user_id)
    if current is not None:
        return _json_error("You already have a session in progress.", 409,
                           session=timer.session_to_dict(current, now))

    try:
        new_id = session_model.create_session(
            user_id,
            timer.to_text(now),
            values["session_date"],
            activity_id=values["activity_id"],
            custom_activity_name=values["custom_activity_name"],
            target_minutes=values["target_minutes"],
        )
    except sqlite3.IntegrityError:
        # Two requests raced; the database's one-open-session rule stopped us.
        get_db().rollback()
        current = session_model.get_current_session(user_id)
        if current is None:
            return _json_error("Could not start the session.", 400)
        return _json_error("You already have a session in progress.", 409,
                           session=timer.session_to_dict(current, now))

    return _session_response(new_id, now, 201)


@sessions_bp.get("/api/sessions/current")
@login_required
def api_current():
    row = session_model.get_current_session(g.user["id"])
    now = timer.now_utc()
    session = None if row is None else timer.session_to_dict(row, now)
    return jsonify(status="ok", session=session)


@sessions_bp.post("/api/sessions/<int:session_id>/pause")
@login_required
def api_pause(session_id):
    row = _find_session(session_id)
    if row is None:
        return _json_error(NOT_FOUND, 404)
    if row["status"] != "active":
        return _json_error(
            f"Only an active session can be paused (this one is {row['status']}).", 409)

    now = timer.now_utc()
    if not session_model.pause_session(session_id, g.user["id"], timer.to_text(now)):
        return _json_error("The session changed. Please refresh.", 409)
    return _session_response(session_id, now)


@sessions_bp.post("/api/sessions/<int:session_id>/resume")
@login_required
def api_resume(session_id):
    row = _find_session(session_id)
    if row is None:
        return _json_error(NOT_FOUND, 404)
    if row["status"] != "paused":
        return _json_error(
            f"Only a paused session can be resumed (this one is {row['status']}).", 409)

    now = timer.now_utc()
    pause_length = 0
    if row["paused_at"]:
        try:
            pause_length = timer.seconds_between(now, timer.parse_time(row["paused_at"]))
        except ValueError:
            pause_length = 0
    if not session_model.resume_session(session_id, g.user["id"], pause_length):
        return _json_error("The session changed. Please refresh.", 409)
    return _session_response(session_id, now)


@sessions_bp.post("/api/sessions/<int:session_id>/complete")
@login_required
def api_complete(session_id):
    row = _find_session(session_id)
    if row is None:
        return _json_error(NOT_FOUND, 404)
    if row["status"] not in ("active", "paused"):
        return _json_error(
            f"Only an open session can be completed (this one is {row['status']}).", 409)

    # Only the notes are read from the browser. Times are calculated here.
    notes, error = timer.parse_notes(request.get_json(silent=True))
    if error:
        return _json_error(*error)

    now = timer.now_utc()
    active_seconds, paused_seconds = timer.calculate_times(row, now)
    saved = session_model.complete_session(
        session_id, g.user["id"], active_seconds, paused_seconds,
        timer.to_text(now), notes)
    if not saved:
        return _json_error("The session changed. Please refresh.", 409)
    return _session_response(session_id, now)


@sessions_bp.post("/api/sessions/<int:session_id>/cancel")
@login_required
def api_cancel(session_id):
    row = _find_session(session_id)
    if row is None:
        return _json_error(NOT_FOUND, 404)
    if row["status"] not in ("active", "paused"):
        return _json_error(
            f"Only an open session can be discarded (this one is {row['status']}).", 409)

    now = timer.now_utc()
    if not session_model.cancel_session(session_id, g.user["id"], timer.to_text(now)):
        return _json_error("The session changed. Please refresh.", 409)
    return _session_response(session_id, now)