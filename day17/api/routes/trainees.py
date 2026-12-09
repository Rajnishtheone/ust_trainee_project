from dataclasses import dataclass, field
from datetime import datetime
from flask import Blueprint, jsonify, request

trainees_bp = Blueprint('trainees', __name__)


@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'score': self.score,
            'joined': self.joined.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Trainee':
        return cls(
            id=data.get('id', 0),
            name=data['name'].strip(),
            score=data['score'],
        )


TRAINEES: list[Trainee] = [
    Trainee(1, 'Alice', 92),
    Trainee(2, 'Bob', 55),
]
_next_id = 3


def success(data=None, message: str | None = None, code: int = 200):
    return jsonify({'status': 'success', 'data': data, 'message': message}), code


def failure(message: str, code: int = 400):
    return jsonify({'status': 'error', 'data': None, 'message': message}), code


def validate_trainee_payload(data: dict | None) -> str | None:
    """Return a specific error message, or None if the payload is valid."""
    if data is None or not isinstance(data, dict):
        return 'request body must be valid JSON'
    if 'name' not in data or 'score' not in data:
        return 'name and score are required fields'
    if not isinstance(data['name'], str) or not data['name'].strip():
        return 'name must be a non-empty string'
    if len(data['name'].strip()) > 50:
        return 'name must be 50 characters or fewer'
    if isinstance(data['score'], str):
        return 'score must be an integer, not a string'
    if not isinstance(data['score'], int) or isinstance(data['score'], bool):
        return 'score must be an integer'
    if not 0 <= data['score'] <= 100:
        return f"score must be 0-100, got {data['score']}"
    return None


def find_trainee(trainee_id: int) -> Trainee | None:
    return next((t for t in TRAINEES if t.id == trainee_id), None)


@trainees_bp.route('', methods=['GET'])
def list_trainees():
    return success(data=[t.to_dict() for t in TRAINEES])


@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', code=404)
    return success(data=trainee.to_dict())


@trainees_bp.route('', methods=['POST'])
def create_trainee():
    global _next_id
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, code=400)

    # Stretch: 409 Conflict if name already exists (case-insensitive)
    clean_name = data['name'].strip().lower()
    if any(t.name.lower() == clean_name for t in TRAINEES):
        return failure('trainee with this name already exists', code=409)

    new_trainee = Trainee.from_dict({**data, 'id': _next_id})
    TRAINEES.append(new_trainee)
    _next_id += 1
    return success(data=new_trainee.to_dict(), message='trainee created', code=201)


@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', code=404)

    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, code=400)

    trainee.name = data['name'].strip()
    trainee.score = data['score']
    return success(data=trainee.to_dict(), message='trainee replaced')


@trainees_bp.route('/<int:trainee_id>', methods=['PATCH'])
def update_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', code=404)

    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return failure('request body must be valid JSON', code=400)

    if 'name' in data:
        if not isinstance(data['name'], str) or not data['name'].strip():
            return failure('name must be a non-empty string', code=400)
        if len(data['name'].strip()) > 50:
            return failure('name must be 50 characters or fewer', code=400)
        trainee.name = data['name'].strip()

    if 'score' in data:
        if isinstance(data['score'], str):
            return failure('score must be an integer, not a string', code=400)
        if not isinstance(data['score'], int) or isinstance(data['score'], bool):
            return failure('score must be an integer', code=400)
        if not 0 <= data['score'] <= 100:
            return failure(f"score must be 0-100, got {data['score']}", code=400)
        trainee.score = data['score']

    return success(data=trainee.to_dict(), message='trainee updated')


@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', code=404)
    TRAINEES.remove(trainee)
    return '', 204


# Assignment 3 - PUT vs PATCH with {'score': 85}:
#   PUT /api/v1/trainees/1 {'score': 85} -> 400 {'status': 'error', 'data': None, 'message': 'name and score are required fields'}
#   PATCH /api/v1/trainees/1 {'score': 85} -> 200 {'status': 'success', 'data': {'id': 1, 'name': 'Alice', 'score': 85, ...}, 'message': 'trainee updated'}
#
# Assignment 3 Stretch (409 vs 400):
#   400 Bad Request means the payload itself is malformed or violates field/type rules.
#   409 Conflict fits duplicate names because the JSON payload is valid on its own, but
#   creating it conflicts with the current state of existing server resources.
#
# Assignment 3 Reflection:
#   Duplicating the lookup across routes means updating four separate places next week
#   when `next(...)` becomes `db.session.get(Trainee, trainee_id)`—risking inconsistent
#   404 responses, differing error messages, or missed database query changes.
