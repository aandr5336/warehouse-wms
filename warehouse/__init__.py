from pathlib import Path
from typing import Any

from flask import Flask

from .config import Config
from .extensions import db, migrate


def create_app(test_config: dict[str, Any] | type | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    # Ensure instance folder exists for default SQLite file
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    # 1. Default class configuration
    app.config.from_object(Config)

    # 2. Override with FLASK_* environment variables (FLASK_SECRET_KEY, FLASK_SQLALCHEMY_DATABASE_URI, ...)
    app.config.from_prefixed_env()

    # 3. Explicit test configuration always wins over shell environment variables
    if test_config is not None:
        if isinstance(test_config, dict):
            app.config.from_mapping(test_config)
        else:
            app.config.from_object(test_config)

    # Render Cyrillic characters directly in JSON responses
    app.json.ensure_ascii = False

    # Import models so Alembic (Flask-Migrate) autogenerate detects them
    from . import models  # noqa: F401

    db.init_app(app)
    migrate.init_app(app, db)

    return app
