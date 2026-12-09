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

    # Stretch: construct a Trainee from a validated payload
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


@trainees_bp.route('', methods=['GET'])
def list_trainees():
    return success(data=[t.to_dict() for t in TRAINEES])


@trainees_bp.route('', methods=['POST'])
def create_trainee():
    global _next_id
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, code=400)

    new_trainee = Trainee.from_dict({**data, 'id': _next_id})
    TRAINEES.append(new_trainee)
    _next_id += 1
    return success(data=new_trainee.to_dict(), message='trainee created', code=201)


# Assignment 2 - Task 1 (Identical envelope shape):
#   Success: {'status': 'success', 'data': [...], 'message': None}
#   Failure: {'status': 'error', 'data': None, 'message': 'name and score are required fields'}
#
# Assignment 2 - Task 2 (Raw dataclass serialisation error):
#   jsonify(TRAINEES[0]) -> TypeError: Object of type Trainee is not JSON serializable
#
# Assignment 2 Reflection:
#   Route handlers never read dataclass internals directly—they only call `t.to_dict()`.
#   Next week, when a SQLAlchemy model replaces the dataclass with the same attributes
#   (`id`, `name`, `score`, `joined`) and the same `to_dict()` method, every route and
#   envelope helper continues working without any changes.
