"""Authentication routes (registration, login, logout)."""

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from app.models import user as user_model
from app.security import log_in_user, log_out_user
from app.services.auth_service import authenticate, register_user

auth_bp = Blueprint("auth", __name__)

LOGIN_ERROR = "Invalid email/username or password."


@auth_bp.route("/register", methods=["GET", "POST"])
def register_page():
    """Show the registration form and create the account on submit."""
    if g.user:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        user_id, values, errors = register_user(request.form)
        if user_id is None:
            return render_template("register.html", form=values, errors=errors), 400
        log_in_user(user_model.get_user_by_id(user_id))
        flash("Account created. Welcome to Offline Hour!", "success")
        return redirect(url_for("dashboard.index"))

    return render_template("register.html", form={}, errors={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login_page():
    """Show the login form and start a session on submit."""
    if g.user:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        identity = request.form.get("identity", "").strip()
        user = authenticate(identity, request.form.get("password", ""))
        if user is None:
            return render_template("login.html", error=LOGIN_ERROR, identity=identity), 401
        log_in_user(user)
        flash(f"Welcome back, {user['username']}!", "success")
        return redirect(url_for("dashboard.index"))

    return render_template("login.html", error="", identity="")


@auth_bp.post("/logout")
def logout():
    """Clear the session. POST-only so other sites cannot log you out."""
    log_out_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.landing"))