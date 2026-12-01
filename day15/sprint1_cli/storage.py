import json
from pathlib import Path
from typing import Any

from .errors import StorageError
from .models import TraineeRecord


def save_state(path: Path, records: list[TraineeRecord]) -> None:
    """Serialize trainee records as formatted JSON to path."""
    payload = [record.to_dict() for record in records]
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except OSError as exc:
        raise StorageError(f"Failed to save state to {path}: {exc}") from exc


def load_state(path: Path) -> list[TraineeRecord]:
    """Load and validate trainee records from a JSON state file."""
    if not path.exists():
        raise StorageError(f"State file does not exist: {path}")

    try:
        raw_text = path.read_text(encoding="utf-8")
        raw_data: Any = json.loads(raw_text)
    except (OSError, json.JSONDecodeError) as exc:
        raise StorageError(f"Failed to read valid JSON from {path}: {exc}") from exc

    if not isinstance(raw_data, list):
        raise StorageError(f"Expected a JSON list in {path}, got {type(raw_data).__name__}.")

    records: list[TraineeRecord] = []
    for item in raw_data:
        if not isinstance(item, dict):
            raise StorageError(f"Expected JSON object for record, got {type(item).__name__}.")
        records.append(TraineeRecord.from_dict(item))

    return records