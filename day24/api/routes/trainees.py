from flask import Blueprint, jsonify, request
from sqlalchemy import select
from api.exceptions import (
    RecordFormatError,
    ScoreRangeError,
    TraineeNotFoundError,
)
from api.extensions import db
from api.models import Batch, Trainee

trainees_bp = Blueprint("trainees", __name__)


def success(data=None, message: str = "ok", code: int = 200):
    return jsonify({"status": "success", "data": data, "message": message}), code


def _validate_trainee_payload(data, partial: bool = False) -> dict:
    if not isinstance(data, dict):
        raise RecordFormatError("request body must be a valid JSON object")

    required_fields = ("name", "email", "score", "batch_id")
    if not partial:
        missing = [field for field in required_fields if field not in data]
        if missing:
            raise RecordFormatError(f"missing required field(s): {', '.join(missing)}")
    elif not any(field in data for field in required_fields):
        raise RecordFormatError("provide at least one field to update")

    cleaned: dict = {}

    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            raise RecordFormatError("name must be a non-empty string")
        cleaned["name"] = data["name"].strip()

    if "email" in data:
        if not isinstance(data["email"], str) or "@" not in data["email"] or not data["email"].strip():
            raise RecordFormatError("email must be a valid non-empty email string")
        cleaned["email"] = data["email"].strip().lower()

    if "score" in data:
        if isinstance(data["score"], bool) or not isinstance(data["score"], int):
            raise RecordFormatError("score must be an integer")
        if not (0 <= data["score"] <= 100):
            raise ScoreRangeError(data["score"])
        cleaned["score"] = data["score"]

    if "batch_id" in data:
        if isinstance(data["batch_id"], bool) or not isinstance(data["batch_id"], int):
            raise RecordFormatError("batch_id must be an integer")
        cleaned["batch_id"] = data["batch_id"]

    return cleaned


@trainees_bp.route("", methods=["GET"])
def list_trainees():
    stmt = select(Trainee)
    if request.args.get("status") == "passing":
        stmt = stmt.where(Trainee.score >= 60)

    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)
    if page is None or page < 1 or per_page is None or not (1 <= per_page <= 100):
        raise RecordFormatError("page must be >= 1 and per_page must be between 1 and 100")

    stmt = stmt.order_by(Trainee.id.asc()).limit(per_page).offset((page - 1) * per_page)
    trainees = db.session.execute(stmt).scalars().all()
    return (
        jsonify(
            {
                "status": "success",
                "data": [t.to_dict() for t in trainees],
                "page": page,
                "per_page": per_page,
            }
        ),
        200,
    )


@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id: int):
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f"no trainee with id {trainee_id}")
    return success(data=trainee.to_dict())


@trainees_bp.route("", methods=["POST"])
def create_trainee():
    cleaned = _validate_trainee_payload(request.get_json(silent=True), partial=False)

    if db.session.get(Batch, cleaned["batch_id"]) is None:
        raise TraineeNotFoundError(f"no batch with id {cleaned['batch_id']}")

    new_trainee = Trainee(**cleaned)
    db.session.add(new_trainee)
    db.session.commit()
    return success(data=new_trainee.to_dict(), message="created", code=201)


@trainees_bp.route("/<int:trainee_id>", methods=["PUT", "PATCH"])
def update_trainee(trainee_id: int):
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f"no trainee with id {trainee_id}")

    is_partial = request.method == "PATCH"
    cleaned = _validate_trainee_payload(request.get_json(silent=True), partial=is_partial)

    if "batch_id" in cleaned and db.session.get(Batch, cleaned["batch_id"]) is None:
        raise TraineeNotFoundError(f"no batch with id {cleaned['batch_id']}")

    for key, value in cleaned.items():
        setattr(trainee, key, value)
    db.session.commit()
    return success(data=trainee.to_dict(), message="updated", code=200)


@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id: int):
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f"no trainee with id {trainee_id}")

    db.session.delete(trainee)
    db.session.commit()
    return "", 204


# Persistence check across server restart (contrasted with Day 18 in-memory list):
# Day 18: POST Alice -> stop/restart `python run.py` -> GET /api/v1/trainees returned []
# Day 24: POST Alice -> stop/restart `python run.py` -> GET /api/v1/trainees still returns Alice
#         because rows are committed to MySQL (`sprint2_db.trainees`).
#
# Reflection (What did NOT need to change during ORM wiring):
# Route URLs, HTTP verbs, payload validation rules, JSON response envelopes (`status`,
# `data`, `message`), and HTTP status codes (200/201/204/400/404/422) stayed the same.
# Only the persistence calls swapped from Python list operations to SQLAlchemy `db.session`
# and `select()`, confirming Day 18 cleanly separated HTTP contract logic from storage.
