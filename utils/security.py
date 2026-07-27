"""
utils/security.py
------------------
Password hashing helpers built on Werkzeug's security module.

We NEVER store plain-text passwords. generate_password_hash salts
and hashes the password using PBKDF2 by default; check_password_hash
re-derives the hash from the candidate password and the stored salt
and compares them in constant time (protects against timing attacks).
"""

from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(plain_password: str) -> str:
    """Hash a plain-text password for storage."""
    return generate_password_hash(plain_password)


def verify_password(stored_hash: str, candidate_password: str) -> bool:
    """Check a login attempt's password against the stored hash."""
    return check_password_hash(stored_hash, candidate_password)
