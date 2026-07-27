"""
app.py
------
Application entry point. Creates the Flask app, loads config,
registers blueprints (route groups), sets up logging, and defines
the error handlers for 404/500 and other common failures.

Run with:  python app.py
"""

from flask import Flask, render_template, session, redirect, url_for
from werkzeug.exceptions import RequestEntityTooLarge

from config import Config
import database
from utils.helpers import format_size, setup_logging

from routes.auth import auth_bp
from routes.user import user_bp
from routes.file import file_bp
from routes.admin import admin_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # DB connection lifecycle (open per-request, close on teardown)
    database.init_app(app)

    # Logging: login/logout/upload/download/delete/errors -> app.log
    setup_logging(app)

    # Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(file_bp)
    app.register_blueprint(admin_bp)

    # Make format_size available inside every template without
    # having to pass it from every single view function.
    app.jinja_env.globals.update(format_size=format_size)

    @app.route("/")
    def index():
        return render_template("index.html")

    # ---------------- Error handlers ----------------
    # Centralising these means every unhandled exception path shows
    # the user a friendly page instead of a raw traceback, while the
    # real details still go to app.log for debugging.

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.error(f"SERVER ERROR: {e}")
        return render_template("500.html"), 500

    @app.errorhandler(RequestEntityTooLarge)
    def file_too_large(e):
        app.logger.warning("UPLOAD ERROR: file exceeded max size.")
        return render_template(
            "500.html",
            message=f"File exceeds the {app.config['MAX_CONTENT_LENGTH_MB']} MB upload limit.",
        ), 413

    @app.errorhandler(Exception)
    def unhandled_exception(e):
        # Catch-all so raw stack traces never reach the browser.
        # Flask's own HTTPExceptions (404, 413, etc.) are handled by
        # the more specific handlers above and won't reach here.
        from werkzeug.exceptions import HTTPException
        if isinstance(e, HTTPException):
            return e
        app.logger.error(f"UNHANDLED EXCEPTION: {e}")
        return render_template("500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    # debug=True is for local development only — turn it off in production.
    app.run(debug=True, host="0.0.0.0", port=5000)
