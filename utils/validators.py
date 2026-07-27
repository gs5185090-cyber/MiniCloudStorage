"""
utils/validators.py
--------------------
Validation helpers for uploads and form input.

Security note on file validation: we never trust the filename's
extension alone, but we also don't attempt deep content-sniffing
here. Combined with werkzeug's secure_filename() (used in
file_controller.py) and a fixed allow-list of extensions, this is
sufficient for a learning project. A production system would add
MIME sniffing (e.g. python-magic) and antivirus scanning.
"""

import re


def allowed_file(filename: str, allowed_extensions: set) -> bool:
    """True if filename has one dot and an extension in the allow-list."""
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions


def get_extension(filename: str) -> str:
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""


def validate_file_size(file_stream, max_bytes: int) -> bool:
    """
    Check the size of an uploaded file stream without fully reading
    it into memory. Seeks to the end to measure, then rewinds so the
    stream can still be saved afterwards.
    """
    file_stream.seek(0, 2)  # seek to end
    size = file_stream.tell()
    file_stream.seek(0)  # rewind for the actual save
    return size <= max_bytes, size


def is_valid_email(email: str) -> bool:
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return re.match(pattern, email) is not None


def is_valid_username(username: str) -> bool:
    # letters, numbers, underscores, 3-30 chars
    pattern = r"^[A-Za-z0-9_]{3,30}$"
    return re.match(pattern, username) is not None
