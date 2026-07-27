"""
controllers/auth_controller.py
-------------------------------
Business logic for registration and login. Keeping this out of
routes/auth.py means the route function just handles HTTP concerns
(reading the form, redirecting) while this module handles the rules.
"""

from models import user as user_model
from models import role as role_model
from utils.security import hash_password, verify_password
from utils.validators import is_valid_email, is_valid_username


def register_user(full_name, username, email, password, confirm_password):
    """
    Validate registration input and create the user.
    Returns (success: bool, message: str).
    """
    if not all([full_name, username, email, password, confirm_password]):
        return False, "All fields are required."

    if not is_valid_username(username):
        return False, "Username must be 3-30 characters (letters, numbers, underscore)."

    if not is_valid_email(email):
        return False, "Please enter a valid email address."

    if len(password) < 8:
        return False, "Password must be at least 8 characters long."

    if password != confirm_password:
        return False, "Passwords do not match."

    if user_model.get_user_by_username(username):
        return False, "That username is already taken."

    if user_model.get_user_by_email(email):
        return False, "An account with that email already exists."

    role_id = role_model.get_role_id_by_name("user") or 2
    pw_hash = hash_password(password)
    user_model.create_user(full_name, username, email, pw_hash, role_id)
    return True, "Account created successfully. You can now log in."


def authenticate_user(username, password):
    """
    Verify credentials. Returns (user_row_or_None, message).
    """
    user_row = user_model.get_user_by_username(username)
    if not user_row:
        return None, "Invalid username or password."

    if not verify_password(user_row["password_hash"], password):
        return None, "Invalid username or password."

    return user_row, "Login successful."
