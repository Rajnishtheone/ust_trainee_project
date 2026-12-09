from flask import Blueprint, request

trainees_bp = Blueprint('trainees', __name__)


def validate_trainee_payload(data: dict | None) -> str | None:
    """Return a specific error message, or None if the payload is valid."""
    if data is None or not isinstance(data, dict):
        return 'request body must be valid JSON'
    if 'name' not in data or 'score' not in data:
        return 'name and score are required fields'
    if not isinstance(data['name'], str) or not data['name'].strip():
        return 'name must be a non-empty string'
    if len(data['name'].strip()) > 50:  # Stretch
        return 'name must be 50 characters or fewer'
    if isinstance(data['score'], str):  # Stretch
        return 'score must be an integer, not a string'
    if not isinstance(data['score'], int) or isinstance(data['score'], bool):
        return 'score must be an integer'
    if not 0 <= data['score'] <= 100:
        return f"score must be 0-100, got {data['score']}"
    return None


@trainees_bp.route('', methods=['GET'])
def list_trainees():
    return {'trainees': []}, 200


@trainees_bp.route('', methods=['POST'])
def create_trainee():
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return {'error': error}, 400
    return {'received': data}, 201


# Assignment 1 - Task 1 (get_json):
#   POST with json={'name': 'Alice', 'score': 92} -> 200 {'received': {'name': 'Alice', 'score': 92}}
#   POST without body -> 200 {'received': None}
#
# Assignment 1 - Task 2 (4 distinct validation failures):
#   1. POST (no body) -> 400 {'error': 'request body must be valid JSON'}
#   2. POST {} -> 400 {'error': 'name and score are required fields'}
#   3. POST {'name': '', 'score': 80} -> 400 {'error': 'name must be a non-empty string'}
#   4. POST {'name': 'Alice', 'score': 200} -> 400 {'error': 'score must be 0-100, got 200'}
#
# Assignment 1 Reflection:
#   At an HTTP boundary, invalid client payloads are expected control flow rather than
#   exceptional runtime crashes. Returning `str | None` keeps validation pure and decoupled
#   from Flask's request context, avoids try/except overhead, and ensures the route
#   maps bad input cleanly to a 400 response instead of risking an unhandled 500.
