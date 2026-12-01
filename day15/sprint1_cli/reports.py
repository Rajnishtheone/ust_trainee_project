from typing import Any

from .models import PASS_MARK, TraineeRecord


def filter_passing(
    records: list[TraineeRecord], pass_mark: int = PASS_MARK
) -> list[TraineeRecord]:
    """Return only trainees whose score meets or exceeds pass_mark."""
    return [record for record in records if record.score >= pass_mark]


def summarize(
    records: list[TraineeRecord], pass_mark: int = PASS_MARK
) -> dict[str, Any]:
    """Compute aggregate gradebook statistics."""
    if not records:
        return {
            "total": 0,
            "passing": 0,
            "failing": 0,
            "average": 0.0,
            "highest": None,
        }

    total = len(records)
    passing_records = filter_passing(records, pass_mark=pass_mark)
    average = round(sum(r.score for r in records) / total, 2)
    top_trainee = max(records, key=lambda r: r.score)

    return {
        "total": total,
        "passing": len(passing_records),
        "failing": total - len(passing_records),
        "average": average,
        "highest": top_trainee.name,
    }


def format_table(records: list[TraineeRecord]) -> str:
    """Format trainee records into an aligned plain-text table."""
    if not records:
        return "No trainee records found."

    header = f"{'Name':<18} {'Score':>5} {'Grade':>5} {'Status':<8}"
    divider = "-" * len(header)
    rows = [header, divider]

    for record in records:
        status = "PASS" if record.is_passing else "FAIL"
        rows.append(
            f"{record.name:<18} {record.score:>5} {record.grade:>5} {status:<8}"
        )

    return "\n".join(rows)