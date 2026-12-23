from flask import Flask
from flask_cors import CORS
from api.errors import register_error_handlers
from api.extensions import db, migrate


def create_app(config_object: str = "config.DevelopmentConfig") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)

    # Explicit origins only (never '*' on APIs serving real user data).
    # Stretch: DELETE is omitted from Access-Control-Allow-Methods so browsers block
    # cross-origin DELETE even from the allowed frontend origin.
    CORS(
        app,
        resources={
            r"/api/v1/.*": {
                "origins": app.config["CORS_ORIGINS"],
                "methods": ["GET", "POST", "PUT", "PATCH", "OPTIONS"],
                "allow_headers": ["Content-Type"],
            }
        },
    )

    from api.models import Batch, Trainee  # noqa: F401
    from api.routes.batches import batches_bp
    from api.routes.trainees import trainees_bp

    app.register_blueprint(trainees_bp, url_prefix="/api/v1/trainees")
    app.register_blueprint(batches_bp, url_prefix="/api/v1/batches")
    register_error_handlers(app)

    return app


# ============================================================================
# CORS Verification Notes (Day 24 Assignment 3):
#
# 1. Before Flask-CORS (browser console on http://localhost:5001 calling :5000):
#    Access to fetch at 'http://localhost:5000/api/v1/trainees' from origin
#    'http://localhost:5001' has been blocked by CORS policy: No
#    'Access-Control-Allow-Origin' header is present on the requested resource.
#
# 2. After Flask-CORS:
#    `fetch('http://localhost:5000/api/v1/trainees').then(r => r.json())` succeeds
#    with header `Access-Control-Allow-Origin: http://localhost:5001`.
#
# 3. Allowed origin justification:
#    - `http://localhost:5001`: dedicated local origin for the Sprint 4 Flask web
#      client. Wildcard '*' is avoided so arbitrary third-party websites cannot
#      read API responses through a user's browser session.
#
# 4. Stretch (method restriction):
#    OPTIONS preflight for POST includes POST in `Access-Control-Allow-Methods`,
#    while OPTIONS preflight for DELETE omits DELETE (verified in pytest).
#
# Reflection (Why Python `requests` never hit CORS while browsers did):
# CORS is enforced solely by web browsers implementing the Same-Origin Policy to
# protect users from malicious tabs making unauthorized cross-origin calls. A
# Python `requests.post()` script runs outside a browser sandbox, so it reads
# HTTP responses directly regardless of `Access-Control-Allow-Origin` headers.
# ============================================================================
