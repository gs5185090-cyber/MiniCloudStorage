"""
utils/helpers.py
-----------------
Small shared utilities: human-readable file sizes, logging setup,
and the login/role-required decorators used across routes.
"""

import logging
from functools import wraps
from flask import session, redirect, url_for, flash, request


def format_size(num_bytes: int) -> str:
    """Convert a byte count into a human-readable string (KB/MB/GB)."""
    if num_bytes is None:
        return "0 B"
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def setup_logging(app):
    """
    Configure the Python logging module to write to app.log.
    We log key security-relevant events: login, logout, upload,
    download, delete, and unhandled errors.
    """
    handler = logging.FileHandler(app.config["LOG_FILE"])
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)


def login_required(view):
    """Redirect guests to the login page for any protected route."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    """
    Only allow admins through. Assumes login_required has already
    verified the user is authenticated (stack them: login_required
    first, admin_required second) — or use this alone since it also
    checks session presence below.
    """
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        if session.get("role") != "admin":
            flash("You don't have permission to view that page.", "danger")
            return redirect(url_for("user.dashboard"))
        return view(*args, **kwargs)
    return wrapped


def guest_only(view):
    """
    Used on login/register pages: if you're already logged in,
    bounce to your dashboard instead of showing the form again.
    """
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" in session:
            if session.get("role") == "admin":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("user.dashboard"))
        return view(*args, **kwargs)
    return wrapped
