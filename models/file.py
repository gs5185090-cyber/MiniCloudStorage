"""
models/file.py
---------------
All database access for the `files` table.
"""

from database import get_cursor, get_db


def create_file(user_id, original_filename, stored_filename, file_type, file_size):
    db = get_db()
    cur = get_cursor()
    cur.execute(
        """INSERT INTO files (user_id, original_filename, stored_filename,
                               file_type, file_size)
           VALUES (%s, %s, %s, %s, %s)""",
        (user_id, original_filename, stored_filename, file_type, file_size),
    )
    db.commit()
    new_id = cur.lastrowid
    cur.close()
    return new_id


def get_files_by_user(user_id):
    cur = get_cursor()
    cur.execute(
        """SELECT * FROM files WHERE user_id = %s ORDER BY upload_date DESC""",
        (user_id,),
    )
    rows = cur.fetchall()
    cur.close()
    return rows


def get_file_by_id(file_id):
    cur = get_cursor()
    cur.execute("SELECT * FROM files WHERE file_id = %s", (file_id,))
    row = cur.fetchone()
    cur.close()
    return row


def delete_file_record(file_id):
    db = get_db()
    cur = get_cursor()
    cur.execute("DELETE FROM files WHERE file_id = %s", (file_id,))
    db.commit()
    cur.close()


def get_all_files():
    cur = get_cursor()
    cur.execute(
        """SELECT f.*, u.username AS owner_username
           FROM files f
           JOIN users u ON f.user_id = u.user_id
           ORDER BY f.upload_date DESC"""
    )
    rows = cur.fetchall()
    cur.close()
    return rows


def search_files(user_id, keyword, admin=False):
    """
    Search by filename, file type, or (if admin) owner username.
    user_id is ignored when admin=True, since admins search across
    everyone's files.
    """
    cur = get_cursor()
    like = f"%{keyword}%"
    if admin:
        cur.execute(
            """SELECT f.*, u.username AS owner_username
               FROM files f JOIN users u ON f.user_id = u.user_id
               WHERE f.original_filename LIKE %s
                  OR f.file_type LIKE %s
                  OR u.username LIKE %s
               ORDER BY f.upload_date DESC""",
            (like, like, like),
        )
    else:
        cur.execute(
            """SELECT * FROM files
               WHERE user_id = %s
                 AND (original_filename LIKE %s OR file_type LIKE %s)
               ORDER BY upload_date DESC""",
            (user_id, like, like),
        )
    rows = cur.fetchall()
    cur.close()
    return rows


def filter_files_by_type(user_id, file_type, admin=False):
    cur = get_cursor()
    if admin:
        cur.execute(
            """SELECT f.*, u.username AS owner_username
               FROM files f JOIN users u ON f.user_id = u.user_id
               WHERE f.file_type = %s
               ORDER BY f.upload_date DESC""",
            (file_type,),
        )
    else:
        cur.execute(
            """SELECT * FROM files WHERE user_id = %s AND file_type = %s
               ORDER BY upload_date DESC""",
            (user_id, file_type),
        )
    rows = cur.fetchall()
    cur.close()
    return rows


def get_storage_used(user_id):
    cur = get_cursor()
    cur.execute(
        "SELECT COALESCE(SUM(file_size), 0) AS used, COUNT(*) AS total "
        "FROM files WHERE user_id = %s",
        (user_id,),
    )
    row = cur.fetchone()
    cur.close()
    return row


def get_platform_totals():
    cur = get_cursor()
    cur.execute(
        "SELECT COUNT(*) AS total_files, COALESCE(SUM(file_size),0) AS total_storage "
        "FROM files"
    )
    row = cur.fetchone()
    cur.close()
    return row
