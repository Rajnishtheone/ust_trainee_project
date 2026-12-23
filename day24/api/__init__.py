from flask import Flask
from api.errors import register_error_handlers
from api.extensions import db, migrate


def create_app(config_object: str = "config.DevelopmentConfig") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)

    from api.models import Batch, Trainee  # noqa: F401
    from api.routes.batches import batches_bp
    from api.routes.trainees import trainees_bp

    app.register_blueprint(trainees_bp, url_prefix="/api/v1/trainees")
    app.register_blueprint(batches_bp, url_prefix="/api/v1/batches")
    register_error_handlers(app)

    return app
