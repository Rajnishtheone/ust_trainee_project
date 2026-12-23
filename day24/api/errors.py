import logging
from flask import jsonify
from sqlalchemy.exc import IntegrityError
from api.exceptions import (
    RecordFormatError,
    ScoreRangeError,
    TraineeError,
    TraineeNotFoundError,
)
from api.extensions import db

log = logging.getLogger(__name__)


def _error_response(message: str, code: int):
    return jsonify({"status": "error", "data": None, "message": message}), code


def register_error_handlers(app) -> None:
    # Most specific custom exception handlers first
    @app.errorhandler(RecordFormatError)
    def handle_format_error(e):
        return _error_response(str(e), 400)

    @app.errorhandler(ScoreRangeError)
    def handle_score_range(e):
        return _error_response(str(e), 422)

    @app.errorhandler(TraineeNotFoundError)
    def handle_not_found_error(e):
        return _error_response(str(e), 404)

    # Stretch: SQLAlchemy IntegrityError -> 409 Conflict instead of 500
    @app.errorhandler(IntegrityError)
    def handle_integrity_error(e):
        db.session.rollback()
        log.warning("Database integrity conflict: %s", e.orig)
        return _error_response("resource conflict (duplicate or invalid reference)", 409)

    # Catch-all for any other TraineeError subclass
    @app.errorhandler(TraineeError)
    def handle_trainee_error(e):
        log.exception("Unhandled TraineeError subtype")
        return _error_response(str(e), 500)

    # Global HTTP handlers (JSON only, no HTML pages)
    @app.errorhandler(404)
    def not_found(e):
        return _error_response("resource not found", 404)

    @app.errorhandler(405)
    def method_not_allowed(e):
        return _error_response("method not allowed", 405)

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        log.exception("Unhandled server error")
        return _error_response("internal server error", 500)


# Sample triggered JSON responses (verified via pytest in tests/test_trainees.py):
# GET /api/v1/nonexistent-route -> 404:
#   {"data": null, "message": "resource not found", "status": "error"}
# Unhandled RuntimeError -> 500:
#   {"data": null, "message": "internal server error", "status": "error"}
#
# Reflection (What non-human API clients experience without global error handlers):
# Automated clients (Python `requests`, browser `fetch()`, mobile apps) call `response.json()`
# on every response. Without `@app.errorhandler`, Flask emits an HTML error page starting
# with `<!DOCTYPE html>`, crashing the caller with a JSON decode exception (and potentially
# exposing stack-trace internals in debug mode). Global handlers keep every error path in
# the standard JSON envelope while logging detailed tracebacks safely on the server.
