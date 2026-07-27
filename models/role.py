"""
models/role.py
---------------
Small lookup helper for the `roles` table (admin / user).
"""

from database import get_cursor


def get_role_id_by_name(role_name):
    cur = get_cursor()
    cur.execute("SELECT role_id FROM roles WHERE role_name = %s", (role_name,))
    row = cur.fetchone()
    cur.close()
    return row["role_id"] if row else None
