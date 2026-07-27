"""
routes/auth.py
---------------
Registration, login, and logout. Uses Flask's `session` object to
track who's logged in. Sessions are signed cookies (using SECRET_KEY)
so the client can't tamper with them, but they still only store the
user_id and role — never the password.
"""

from flask import (
    Blueprint, render_template, request, redirect, url_for,
    session, flash, current_app,
)

from controllers import auth_controller
from utils.helpers import guest_only

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
@guest_only
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        success, message = auth_controller.register_user(
            full_name, username, email, password, confirm_password
        )

        if success:
            current_app.logger.info(f"REGISTER: new account '{username}' created.")
            flash(message, "success")
            return redirect(url_for("auth.login"))
        else:
            flash(message, "danger")
            return render_template(
                "register.html",
                full_name=full_name, username=username, email=email,
            )

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
@guest_only
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user_row, message = auth_controller.authenticate_user(username, password)

        if user_row:
            # Only the minimum needed to identify the user goes in
            # the session — never the password hash.
            session["user_id"] = user_row["user_id"]
            session["username"] = user_row["username"]
            session["role"] = user_row["role_name"]
            current_app.logger.info(f"LOGIN: user '{username}' logged in.")
            flash(f"Welcome back, {user_row['full_name']}!", "success")

            next_url = request.args.get("next")
            if user_row["role_name"] == "admin":
                return redirect(next_url or url_for("admin.dashboard"))
            return redirect(next_url or url_for("user.dashboard"))
        else:
            flash(message, "danger")
            return render_template("login.html", username=username)

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    username = session.get("username")
    session.clear()
    if username:
        current_app.logger.info(f"LOGOUT: user '{username}' logged out.")
        flash("You've been logged out.", "info")
    return redirect(url_for("auth.login"))
