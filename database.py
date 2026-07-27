"""
database.py
-----------
Reusable database connection module.

Flask apps get a fresh request for every HTTP call, so instead of
opening one global connection (which can go stale or be shared
unsafely across requests), we open a connection per-request and
store it on Flask's `g` object. `g` is a per-request namespace that
Flask clears automatically, so `teardown_db` runs at the end of
every request to close the connection cleanly.
"""

import mysql.connector
from mysql.connector import Error
from flask import g, current_app


def get_db():
    """
    Return a MySQL connection for the current request.

    If one doesn't exist yet on `g`, open it using the credentials
    from the app's config. Subsequent calls within the same request
    reuse the same connection instead of opening a new one each time.
    """
    if "db" not in g:
        try:
            g.db = mysql.connector.connect(
                host=current_app.config["MYSQL_HOST"],
                user=current_app.config["MYSQL_USER"],
                password=current_app.config["MYSQL_PASSWORD"],
                database=current_app.config["MYSQL_DB"],
                autocommit=False,
            )
        except Error as e:
            current_app.logger.error(f"Database connection failed: {e}")
            raise
    return g.db


def get_cursor(dictionary=True):
    """
    Convenience helper: returns a cursor on the current request's
    connection. dictionary=True makes rows come back as dicts
    (e.g. row['username']) instead of plain tuples, which keeps
    template code and controller code easier to read.
    """
    return get_db().cursor(dictionary=dictionary)


def teardown_db(exception=None):
    """
    Close the request's DB connection, if one was opened.
    Registered in app.py via app.teardown_appcontext(teardown_db).
    """
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    """Register the teardown handler with the Flask app."""
    app.teardown_appcontext(teardown_db)
