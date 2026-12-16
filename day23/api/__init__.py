from flask import Flask
from api.extensions import db, migrate


def create_app(config_object: str = "config.DevelopmentConfig") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)

    # Register models with SQLAlchemy metadata
    from api.models import Author, Book, Review  # noqa: F401

    return app
