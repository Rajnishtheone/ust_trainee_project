from datetime import date
from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from api.exceptions import RecordFormatError, TraineeNotFoundError
from api.extensions import db
from api.models import Batch

batches_bp = Blueprint("batches", __name__)


@batches_bp.route("", methods=["GET"])
def list_batches():
    batches = db.session.execute(select(Batch).order_by(Batch.id.asc())).scalars().all()
    return jsonify({"status": "success", "data": [b.to_dict() for b in batches], "message": "ok"}), 200


@batches_bp.route("", methods=["POST"])
def create_batch():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data.get("name") or not data.get("started_on"):
        raise RecordFormatError("name and started_on (YYYY-MM-DD) are required")

    try:
        started_on = date.fromisoformat(str(data["started_on"]))
    except ValueError as exc:
        raise RecordFormatError("started_on must use ISO format YYYY-MM-DD") from exc

    batch = Batch(name=str(data["name"]).strip(), started_on=started_on)
    db.session.add(batch)
    db.session.commit()
    return jsonify({"status": "success", "data": batch.to_dict(), "message": "created"}), 201


@batches_bp.route("/<int:batch_id>/trainees", methods=["GET"])
def list_batch_trainees(batch_id: int):
    stmt = (
        select(Batch)
        .options(joinedload(Batch.trainees))
        .where(Batch.id == batch_id)
    )
    batch = db.session.execute(stmt).unique().scalar_one_or_none()
    if batch is None:
        raise TraineeNotFoundError(f"no batch with id {batch_id}")

    return (
        jsonify(
            {
                "status": "success",
                "data": [t.to_dict() for t in batch.trainees],
                "message": "ok",
            }
        ),
        200,
    )
