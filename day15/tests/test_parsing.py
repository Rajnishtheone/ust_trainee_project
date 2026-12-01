from pathlib import Path
import pytest

from day15.sprint1_cli.errors import RecordFormatError, ScoreRangeError
from day15.sprint1_cli.parsing import iter_records, parse_line, stream_records_from_file


@pytest.mark.parametrize(
    "raw, expected_name, expected_score, expected_grade",
    [
        ("alice:92", "Alice", 92, "A"),
        ("  BOB : 55  ", "Bob", 55, "F"),
        ("zero:0", "Zero", 0, "F"),
        ("perfect:100", "Perfect", 100, "A"),
        ("passing:60", "Passing", 60, "C"),
    ],
)
def test_parse_line_valid(
    raw: str, expected_name: str, expected_score: int, expected_grade: str
) -> None:
    record = parse_line(raw)
    assert record.name == expected_name
    assert record.score == expected_score
    assert record.grade == expected_grade


@pytest.mark.parametrize(
    "bad_raw",
    [
        "",
        "alice-92",
        ":55",
        "alice:",
        "alice:not-a-number",
    ],
)
def test_parse_line_malformed_raises(bad_raw: str) -> None:
    with pytest.raises(RecordFormatError):
        parse_line(bad_raw)


def test_parse_line_out_of_range_carries_payload() -> None:
    with pytest.raises(ScoreRangeError) as exc:
        parse_line("Eve:150")
    assert exc.value.value == 150


def test_iter_records_is_lazy() -> None:
    consumed = 0

    def source():
        nonlocal consumed
        for item in ["Alice:90", "Bob:80", "Charlie:70", "Diana:60"]:
            consumed += 1
            yield item

    stream = iter_records(source())
    assert consumed == 0
    first = next(stream)
    assert first.name == "Alice"
    assert consumed == 1


def test_stream_records_from_file(raw_scores_file: Path) -> None:
    records = list(stream_records_from_file(raw_scores_file))
    assert [(r.name, r.score) for r in records] == [
        ("Alice", 92),
        ("Bob", 55),
        ("Charlie", 78),
    ]