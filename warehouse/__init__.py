from pathlib import Path
from typing import Any

from flask import Flask

from .api import api_bp
from .cli import register_cli
from .config import Config
from .extensions import db, migrate
from .views import views_bp


def create_app(test_config: dict[str, Any] | type | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    app.config.from_object(Config)
    app.config.from_prefixed_env()

    if test_config is not None:
        if isinstance(test_config, dict):
            app.config.from_mapping(test_config)
        else:
            app.config.from_object(test_config)

    app.json.ensure_ascii = False

    from . import models  # noqa: F401

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(views_bp)
    app.register_blueprint(api_bp)
    register_cli(app)

    return app
