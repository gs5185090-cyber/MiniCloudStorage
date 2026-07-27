"""
controllers/file_controller.py
-------------------------------
Business logic for uploading, downloading, and deleting files.
Handles saving to disk (in the correct subfolder by type) and
keeping the database record in sync with what's actually on disk.
"""

import os
import uuid
from werkzeug.utils import secure_filename

from models import file as file_model
from utils.validators import allowed_file, get_extension, validate_file_size


def save_uploaded_file(uploaded_file, user_id, upload_folder,
                        allowed_extensions, extension_folders, max_bytes):
    """
    Validate + save an uploaded werkzeug FileStorage object.
    Returns (success: bool, message: str, file_id_or_None).
    """
    if uploaded_file is None or uploaded_file.filename == "":
        return False, "No file selected.", None

    filename = secure_filename(uploaded_file.filename)

    if not allowed_file(filename, allowed_extensions):
        return False, "That file type isn't supported. Allowed: PDF, DOCX, PNG, JPG, ZIP.", None

    ok_size, size = validate_file_size(uploaded_file.stream, max_bytes)
    if not ok_size:
        return False, f"File is too large (max {max_bytes // (1024*1024)} MB).", None

    ext = get_extension(filename)
    subfolder = extension_folders.get(ext, "documents")

    # Prefix with user_id + a random token so two users' files with
    # the same original name never collide on disk.
    stored_filename = f"{user_id}_{uuid.uuid4().hex[:8]}_{filename}"
    dest_dir = os.path.join(upload_folder, subfolder)
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, stored_filename)

    uploaded_file.save(dest_path)

    # Store subfolder/stored_filename so download/delete can find it later
    relative_stored_name = f"{subfolder}/{stored_filename}"
    file_id = file_model.create_file(
        user_id=user_id,
        original_filename=filename,
        stored_filename=relative_stored_name,
        file_type=ext,
        file_size=size,
    )
    return True, "File uploaded successfully.", file_id


def delete_file(file_id, requesting_user_id, upload_folder, is_admin=False):
    """
    Delete both the DB record and the file on disk.
    Regular users may only delete their own files; admins may
    delete any file.
    Returns (success: bool, message: str).
    """
    file_row = file_model.get_file_by_id(file_id)
    if not file_row:
        return False, "File not found."

    if not is_admin and file_row["user_id"] != requesting_user_id:
        return False, "You don't have permission to delete this file."

    disk_path = os.path.join(upload_folder, file_row["stored_filename"])
    if os.path.exists(disk_path):
        os.remove(disk_path)

    file_model.delete_file_record(file_id)
    return True, f"Deleted {file_row['original_filename']}."


def get_download_path(file_id, requesting_user_id, upload_folder, is_admin=False):
    """
    Resolve the on-disk path for a download, enforcing ownership.
    Returns (success, path_or_message, original_filename).
    """
    file_row = file_model.get_file_by_id(file_id)
    if not file_row:
        return False, "File not found.", None

    if not is_admin and file_row["user_id"] != requesting_user_id:
        return False, "You don't have permission to download this file.", None

    disk_path = os.path.join(upload_folder, file_row["stored_filename"])
    if not os.path.exists(disk_path):
        return False, "File is missing from storage.", None

    return True, disk_path, file_row["original_filename"]
