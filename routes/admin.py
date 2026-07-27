"""
routes/admin.py
----------------
Admin-only dashboard: platform stats, user management, and file
management across all users.
"""

from flask import (
    Blueprint, render_template, request, redirect, url_for,
    flash, current_app, session,
)

from controllers import admin_controller, file_controller
from models import user as user_model
from models import file as file_model
from utils.helpers import admin_required, format_size

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin/dashboard")
@admin_required
def dashboard():
    stats = admin_controller.get_dashboard_stats()
    recent_files = file_model.get_all_files()[:5]
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_files=recent_files,
        format_size=format_size,
        storage_used_fmt=format_size(stats["total_storage"]),
    )


@admin_bp.route("/admin/users")
@admin_required
def users():
    all_users = user_model.get_all_users()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/admin/users/delete/<int:user_id>", methods=["POST"])
@admin_required
def delete_user(user_id):
    success, message = admin_controller.delete_user_and_files(
        user_id, current_app.config["UPLOAD_FOLDER"]
    )
    if success:
        current_app.logger.info(
            f"ADMIN: '{session['username']}' deleted user_id={user_id}."
        )
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for("admin.users"))


@admin_bp.route("/admin/files")
@admin_required
def files():
    query = request.args.get("q", "").strip()
    file_type = request.args.get("type", "").strip()

    if query:
        all_files = file_model.search_files(None, query, admin=True)
    elif file_type:
        all_files = file_model.filter_files_by_type(None, file_type, admin=True)
    else:
        all_files = file_model.get_all_files()

    return render_template(
        "admin/files.html", files=all_files, format_size=format_size,
        query=query, active_type=file_type,
    )


@admin_bp.route("/admin/files/delete/<int:file_id>", methods=["POST"])
@admin_required
def delete_file(file_id):
    success, message = file_controller.delete_file(
        file_id, session["user_id"], current_app.config["UPLOAD_FOLDER"], is_admin=True
    )
    if success:
        current_app.logger.info(
            f"ADMIN: '{session['username']}' deleted file_id={file_id}."
        )
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(request.referrer or url_for("admin.files"))
