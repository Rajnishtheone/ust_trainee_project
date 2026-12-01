from collections.abc import Iterable, Iterator
from pathlib import Path

from .errors import RecordFormatError
from .models import TraineeRecord


def parse_line(raw: str) -> TraineeRecord:
    """Parse a 'name:score' string into a validated TraineeRecord."""
    cleaned = raw.strip()
    if ":" not in cleaned:
        raise RecordFormatError(f"Missing ':' delimiter in line: {raw!r}")

    name_part, score_part = cleaned.split(":", 1)
    name = name_part.strip().title()
    if not name:
        raise RecordFormatError(f"Missing trainee name in line: {raw!r}")

    score_text = score_part.strip()
    if not score_text:
        raise RecordFormatError(f"Missing score value in line: {raw!r}")

    try:
        score = int(score_text)
    except ValueError as exc:
        raise RecordFormatError(f"Non-integer score {score_text!r} in line: {raw!r}") from exc

    return TraineeRecord(name=name, score=score)


def iter_records(lines: Iterable[str]) -> Iterator[TraineeRecord]:
    """Lazily yield TraineeRecord objects from raw lines, skipping blanks and comments."""
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        yield parse_line(stripped)


def stream_records_from_file(path: Path) -> Iterator[TraineeRecord]:
    """Stream TraineeRecord instances from a text file in constant memory."""
    with open(path, encoding="utf-8") as handle:
        yield from iter_records(handle)
        