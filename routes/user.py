"""
routes/user.py
---------------
Logged-in user's dashboard and profile management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app

from models import file as file_model
from models import user as user_model
from utils.helpers import login_required, format_size
from utils.security import hash_password, verify_password
from utils.validators import is_valid_email

user_bp = Blueprint("user", __name__)


@user_bp.route("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]
    storage = file_model.get_storage_used(user_id)
    recent_files = file_model.get_files_by_user(user_id)[:5]
    return render_template(
        "dashboard.html",
        storage_used=format_size(storage["used"]),
        total_files=storage["total"],
        recent_files=recent_files,
        format_size=format_size,
    )


@user_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user_id = session["user_id"]
    user_row = user_model.get_user_by_id(user_id)

    if request.method == "POST":
        action = request.form.get("action")

        if action == "update_info":
            full_name = request.form.get("full_name", "").strip()
            email = request.form.get("email", "").strip()

            if not full_name or not is_valid_email(email):
                flash("Please provide a valid name and email.", "danger")
            else:
                existing = user_model.get_user_by_email(email)
                if existing and existing["user_id"] != user_id:
                    flash("That email is already in use by another account.", "danger")
                else:
                    user_model.update_user_profile(user_id, full_name, email)
                    current_app.logger.info(f"PROFILE: user '{session['username']}' updated info.")
                    flash("Profile updated successfully.", "success")
                    return redirect(url_for("user.profile"))

        elif action == "update_password":
            # Secure password update: require the CURRENT password
            # before allowing a change, so a hijacked session alone
            # (e.g. an unlocked browser) can't be used to lock the
            # real owner out permanently.
            current_password = request.form.get("current_password", "")
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_new_password", "")

            if not verify_password(user_row["password_hash"], current_password):
                flash("Current password is incorrect.", "danger")
            elif len(new_password) < 8:
                flash("New password must be at least 8 characters.", "danger")
            elif new_password != confirm_password:
                flash("New passwords do not match.", "danger")
            else:
                user_model.update_user_password(user_id, hash_password(new_password))
                current_app.logger.info(f"PROFILE: user '{session['username']}' changed password.")
                flash("Password changed successfully.", "success")
                return redirect(url_for("user.profile"))

        user_row = user_model.get_user_by_id(user_id)

    return render_template("profile.html", user=user_row)
