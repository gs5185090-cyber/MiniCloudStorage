"""
routes/file.py
---------------
Everything a logged-in user does with their own files: upload,
list/view, download, delete, search, and filter by type.
"""

from flask import (
    Blueprint, render_template, request, redirect, url_for,
    session, flash, send_file, current_app,
)

from controllers import file_controller
from models import file as file_model
from utils.helpers import login_required, format_size

file_bp = Blueprint("file", __name__)


@file_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        user_id = session["user_id"]
        uploaded = request.files.get("file")

        success, message, file_id = file_controller.save_uploaded_file(
            uploaded_file=uploaded,
            user_id=user_id,
            upload_folder=current_app.config["UPLOAD_FOLDER"],
            allowed_extensions=current_app.config["ALLOWED_EXTENSIONS"],
            extension_folders=current_app.config["EXTENSION_FOLDERS"],
            max_bytes=current_app.config["MAX_CONTENT_LENGTH"],
        )

        if success:
            current_app.logger.info(
                f"UPLOAD: user '{session['username']}' uploaded file_id={file_id}."
            )
            flash(message, "success")
            return redirect(url_for("file.list_files"))
        else:
            flash(message, "danger")
            return redirect(url_for("file.upload"))

    return render_template("upload.html")


@file_bp.route("/files")
@login_required
def list_files():
    user_id = session["user_id"]
    query = request.args.get("q", "").strip()
    file_type = request.args.get("type", "").strip()

    if query:
        files = file_model.search_files(user_id, query)
    elif file_type:
        files = file_model.filter_files_by_type(user_id, file_type)
    else:
        files = file_model.get_files_by_user(user_id)

    return render_template(
        "files.html", files=files, format_size=format_size,
        query=query, active_type=file_type,
    )


@file_bp.route("/download/<int:file_id>")
@login_required
def download(file_id):
    user_id = session["user_id"]
    is_admin = session.get("role") == "admin"

    success, path_or_msg, original_name = file_controller.get_download_path(
        file_id, user_id, current_app.config["UPLOAD_FOLDER"], is_admin=is_admin
    )

    if not success:
        flash(path_or_msg, "danger")
        return redirect(url_for("file.list_files"))

    current_app.logger.info(
        f"DOWNLOAD: user '{session['username']}' downloaded file_id={file_id}."
    )
    return send_file(path_or_msg, as_attachment=True, download_name=original_name)


@file_bp.route("/delete/<int:file_id>", methods=["POST"])
@login_required
def delete(file_id):
    user_id = session["user_id"]
    is_admin = session.get("role") == "admin"

    success, message = file_controller.delete_file(
        file_id, user_id, current_app.config["UPLOAD_FOLDER"], is_admin=is_admin
    )

    if success:
        current_app.logger.info(
            f"DELETE: user '{session['username']}' deleted file_id={file_id}."
        )
        flash(message, "success")
    else:
        flash(message, "danger")

    return redirect(request.referrer or url_for("file.list_files"))
