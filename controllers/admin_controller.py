"""
controllers/admin_controller.py
--------------------------------
Business logic for admin-only actions: deleting users (and their
files), and pulling platform-wide totals for the admin dashboard.
"""

import os
from models import user as user_model
from models import file as file_model


def delete_user_and_files(user_id, upload_folder):
    """
    Remove every file the user owns from disk, then delete the user
    row (the DB's ON DELETE CASCADE removes the file records).
    Returns (success, message).
    """
    target = user_model.get_user_by_id(user_id)
    if not target:
        return False, "User not found."

    if target["role_name"] == "admin":
        return False, "Admin accounts can't be deleted from here."

    for f in file_model.get_files_by_user(user_id):
        disk_path = os.path.join(upload_folder, f["stored_filename"])
        if os.path.exists(disk_path):
            os.remove(disk_path)

    user_model.delete_user(user_id)
    return True, f"Deleted user '{target['username']}' and their files."


def get_dashboard_stats():
    totals = file_model.get_platform_totals()
    return {
        "total_users": user_model.count_users(),
        "total_files": totals["total_files"],
        "total_storage": totals["total_storage"],
    }
