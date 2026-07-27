"""
config.py
---------
Central place for all configuration values. Everything sensitive
(DB password, secret key) is read from environment variables so it
never ends up hard-coded in source control. Copy .env.example to
.env and fill in real values before running the app.
"""

import os
from dotenv import load_dotenv

# Load variables from a local .env file (if present) into os.environ
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Flask session signing key. Sessions are how we track logged-in
    # users, so this MUST be a long random value in production.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-key")

    # MySQL connection details
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_DB = os.environ.get("MYSQL_DB", "mini_cloud_storage")

    # File uploads
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    ALLOWED_EXTENSIONS = {"pdf", "docx", "png", "jpg", "jpeg", "zip"}

    # Map extension -> subfolder so files are organised on disk
    EXTENSION_FOLDERS = {
        "pdf": "documents",
        "docx": "documents",
        "png": "images",
        "jpg": "images",
        "jpeg": "images",
        "zip": "archives",
    }

    # 20 MB upload limit (Flask reads this in bytes)
    MAX_CONTENT_LENGTH_MB = int(os.environ.get("MAX_CONTENT_LENGTH_MB", 20))
    MAX_CONTENT_LENGTH = MAX_CONTENT_LENGTH_MB * 1024 * 1024

    # Logging
    LOG_FILE = os.path.join(BASE_DIR, "app.log")
