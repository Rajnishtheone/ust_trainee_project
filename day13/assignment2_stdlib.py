from datetime import date, datetime, timedelta
import json
import logging
from pathlib import Path

from gradebook import grade, parse_line

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)


def run_results_pipeline(data_dir: Path) -> Path:
    """Write scores.txt, parse with gradebook, save results.json, and verify round trip."""
    data_dir.mkdir(exist_ok=True)

    scores_file = data_dir / "scores.txt"
    sample_lines = [
        "alice:92",
        "bob:55",
        "charlie:78",
        "diana:64",
        "evan:88",
    ]
    scores_file.write_text("\n".join(sample_lines) + "\n", encoding="utf-8")

    raw_lines = scores_file.read_text(encoding="utf-8").splitlines()
    parsed_records = [parse_line(line) for line in raw_lines]

    payload: dict[str, object] = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "count": len(parsed_records),
        "records": [
            {"name": name, "score": score, "grade": grade(score)}
            for name, score in parsed_records
        ],
    }

    results_file = data_dir / "results.json"
    with results_file.open("w", encoding="utf-8") as file_handle:
        json.dump(payload, file_handle, indent=2)

    with results_file.open("r", encoding="utf-8") as file_handle:
        loaded = json.load(file_handle)

    round_trip_ok = loaded["count"] == len(loaded["records"])
    log.info("Round-trip count verified: %s (%d records)", round_trip_ok, loaded["count"])

    parsed_ts = datetime.strptime(loaded["generated"], "%Y-%m-%dT%H:%M:%S")
    human_ts = parsed_ts.strftime("%d %b %Y, %H:%M")
    log.info("Generated timestamp (human): %s", human_ts)

    return results_file


def days_until(deadline_iso: str) -> int:
    """Return the number of days from today until an ISO 8601 date string."""
    deadline = date.fromisoformat(deadline_iso)
    delta: timedelta = deadline - date.today()
    return delta.days


def test_bad_json(broken_text: str) -> None:
    """Attempt to parse invalid JSON and log the exact error position."""
    try:
        json.loads(broken_text)
    except json.JSONDecodeError as exc:
        log.error(
            "JSON decode failed: %s (line %d, col %d, char %d)",
            exc.msg,
            exc.lineno,
            exc.colno,
            exc.pos,
        )


def scan_json_files(data_dir: Path) -> None:
    """Stretch: list every *.json file in data_dir with its 'generated' timestamp."""
    for json_path in sorted(data_dir.glob("*.json")):
        try:
            with json_path.open("r", encoding="utf-8") as file_handle:
                content = json.load(file_handle)
            log.info("Found %s -> generated: %s", json_path.name, content.get("generated"))
        except (OSError, json.JSONDecodeError) as exc:
            log.warning("Skipping unreadable JSON file %s: %s", json_path.name, exc)


def main() -> None:
    """Run Tasks 1, 2, and Stretch for Assignment 2."""
    data_dir = Path("data")
    run_results_pipeline(data_dir)

    next_month_deadline = "2026-12-30"
    log.info("Days until %s: %d", next_month_deadline, days_until(next_month_deadline))

    test_bad_json('{"name": "Alice", "score": }')

    scan_json_files(data_dir)


if __name__ == "__main__":
    main()


# Reflection — Why store ISO 8601 in files and APIs, and strftime only at the display edge?
# ISO 8601 (YYYY-MM-DDTHH:MM:SS) is unambiguous worldwide, sorts chronologically as plain text,
# and parses reliably across Python, JavaScript, SQL, and every API.
# Exchanging locale-specific strings like '29/07/26' breaks when another system expects US order
# (MM/DD/YY), misreads two-digit years, or fails to sort dates alphabetically.
# Formatting with strftime only at the display edge keeps stored data universal while still
# showing humans a friendly format.