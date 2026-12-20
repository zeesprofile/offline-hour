"""Offline Hour Flask application package.

Defines the create_app() application factory so the app can be created cleanly
with different configurations (development, testing, production).
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from app import db, security
from app.routes import register_blueprints
from app.routes.errors import register_error_handlers
from config import CONFIG_BY_NAME


def create_app(config_name=None):
    """Create, configure, and return the Offline Hour Flask application."""
    # Load local .env variables when available (ignored in Git)
    load_dotenv()

    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    # Select configuration class based on parameter or FLASK_ENV variable
    env_name = config_name or os.environ.get("FLASK_ENV", "development")
    config_cls = CONFIG_BY_NAME.get(env_name, CONFIG_BY_NAME["development"])
    app.config.from_object(config_cls)

    # Ensure the directory for the SQLite database exists locally
    db_path = Path(app.config["DATABASE_PATH"])
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # Connect the database helpers (teardown + `init-db` command)
    db.init_app(app)

    # CSRF protection, current-user loading and the {{ csrf_token() }} helper
    security.init_app(app)

    # Register all route blueprints and HTTP error handlers
    register_blueprints(app)
    register_error_handlers(app)

    return app