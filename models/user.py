"""
models/user.py
---------------
All database access for the `users` table lives here. Routes and
controllers call these functions instead of writing raw SQL inline,
so the query logic stays in one place.
"""

from database import get_cursor, get_db


def create_user(full_name, username, email, password_hash, role_id=2):
    db = get_db()
    cur = get_cursor()
    cur.execute(
        """INSERT INTO users (full_name, username, email, password_hash, role_id)
           VALUES (%s, %s, %s, %s, %s)""",
        (full_name, username, email, password_hash, role_id),
    )
    db.commit()
    new_id = cur.lastrowid
    cur.close()
    return new_id


def get_user_by_username(username):
    cur = get_cursor()
    cur.execute(
        """SELECT u.*, r.role_name FROM users u
           JOIN roles r ON u.role_id = r.role_id
           WHERE u.username = %s""",
        (username,),
    )
    row = cur.fetchone()
    cur.close()
    return row


def get_user_by_email(email):
    cur = get_cursor()
    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
    row = cur.fetchone()
    cur.close()
    return row


def get_user_by_id(user_id):
    cur = get_cursor()
    cur.execute(
        """SELECT u.*, r.role_name FROM users u
           JOIN roles r ON u.role_id = r.role_id
           WHERE u.user_id = %s""",
        (user_id,),
    )
    row = cur.fetchone()
    cur.close()
    return row


def update_user_profile(user_id, full_name, email):
    db = get_db()
    cur = get_cursor()
    cur.execute(
        "UPDATE users SET full_name = %s, email = %s WHERE user_id = %s",
        (full_name, email, user_id),
    )
    db.commit()
    cur.close()


def update_user_password(user_id, new_password_hash):
    db = get_db()
    cur = get_cursor()
    cur.execute(
        "UPDATE users SET password_hash = %s WHERE user_id = %s",
        (new_password_hash, user_id),
    )
    db.commit()
    cur.close()


def get_all_users():
    cur = get_cursor()
    cur.execute(
        """SELECT u.user_id, u.full_name, u.username, u.email,
                  r.role_name, u.created_at
           FROM users u
           JOIN roles r ON u.role_id = r.role_id
           ORDER BY u.created_at DESC"""
    )
    rows = cur.fetchall()
    cur.close()
    return rows


def delete_user(user_id):
    """
    Deletes the user row. The `files` table has
    ON DELETE CASCADE on user_id, so the user's file records are
    removed automatically — the caller is still responsible for
    deleting the actual files from disk first (see file_controller).
    """
    db = get_db()
    cur = get_cursor()
    cur.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
    db.commit()
    cur.close()


def count_users():
    cur = get_cursor()
    cur.execute("SELECT COUNT(*) AS total FROM users")
    row = cur.fetchone()
    cur.close()
    return row["total"]
