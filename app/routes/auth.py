"""Authentication routes (login, registration, logout)."""

from flask import Blueprint, redirect, render_template, url_for

auth_bp = Blueprint("auth", __name__)


@auth_bp.get("/login")
def login_page():
    """Render the user login page."""
    return render_template("login.html")


@auth_bp.get("/register")
def register_page():
    """Render the account registration page."""
    return render_template("register.html")


@auth_bp.get("/logout")
def logout():
    """Log out placeholder route (real session clearing added in Step 6)."""
    return redirect(url_for("main.landing"))
