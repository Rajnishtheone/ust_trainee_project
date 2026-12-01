from pathlib import Path
import pytest

from day13.gradebook import grade, parse_line
from day14.assignment2_dataclasses import ScoreRangeError, TraineeRecord

try:
    from day13.gradebook.parsing import RecordFormatError  # type: ignore[attr-defined]
except ImportError:
    RecordFormatError = ValueError  # type: ignore[misc, assignment]


# ==========================================
# TASK 1: The suite for your gradebook (AAA & Fixtures)
# ==========================================


def test_parse_line_valid() -> None:
    # Arrange
    raw = " alice :92"

    # Act
    name, score = parse_line(raw)

    # Assert
    assert name == "Alice"
    assert score == 92


def test_grade_boundaries() -> None:
    # Arrange
    high_score = 92
    failing_score = 55

    # Act
    high_grade = grade(high_score)
    low_grade = grade(failing_score)

    # Assert
    assert high_grade == "A"
    assert low_grade == "F"


@pytest.fixture
def roster() -> list[TraineeRecord]:
    return [
        TraineeRecord("Alice", 92),
        TraineeRecord("Bob", 55),
        TraineeRecord("Charlie", 78),
    ]


@pytest.fixture
def scores_file(tmp_path: Path) -> Path:
    file_path = tmp_path / "scores.txt"
    file_path.write_text("alice:92\nbob:55\ncharlie:78\n", encoding="utf-8")
    return file_path


def test_roster_grades(roster: list[TraineeRecord]) -> None:
    # Arrange
    expected_grades = ["A", "F", "B"]

    # Act
    actual_grades = [grade(trainee.score) for trainee in roster]

    # Assert
    assert actual_grades == expected_grades


def test_scores_file_parsing(scores_file: Path) -> None:
    # Arrange
    lines = scores_file.read_text(encoding="utf-8").strip().splitlines()

    # Act
    parsed = [parse_line(line) for line in lines]

    # Assert
    assert parsed == [("Alice", 92), ("Bob", 55), ("Charlie", 78)]


# Sample pytest -v green output:
# day14/test_gradebook.py::test_parse_line_valid PASSED
# day14/test_gradebook.py::test_grade_boundaries PASSED
# day14/test_gradebook.py::test_roster_grades PASSED
# day14/test_gradebook.py::test_scores_file_parsing PASSED

# Deliberate break & diff-style failure output (before reverting):
# >       assert name == "alice"
# E       AssertionError: assert 'Alice' == 'alice'
# E         - alice
# E         + Alice


# ==========================================
# TASK 2: Parametrize + raises
# ==========================================


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("alice:92", ("Alice", 92)),
        (" BOB : 55 ", ("Bob", 55)),
        ("zero:0", ("Zero", 0)),
        ("max:100", ("Max", 100)),
        ("  diana : 88  ", ("Diana", 88)),
    ],
)
def test_parse_line_parametrized(raw: str, expected: tuple[str, int]) -> None:
    assert parse_line(raw) == expected


@pytest.mark.parametrize(
    "bad_raw",
    [
        "alice-92",
        "x:",
        ":55",
        "no-colon",
        "alice:abc",
    ],
)
def test_parse_line_malformed_raises(bad_raw: str) -> None:
    with pytest.raises(RecordFormatError):
        parse_line(bad_raw)


def test_score_range_error_payload() -> None:
    # Arrange
    invalid_score = 150

    # Act & Assert
    with pytest.raises(ScoreRangeError) as exc:
        TraineeRecord("Eve", invalid_score)

    assert exc.value.value == 150


# ==========================================
# STRETCH NOTE (conftest.py)
# ==========================================
# If `roster` and `scores_file` are moved into `day14/conftest.py`, any test file
# in `day14/` can accept `roster` or `scores_file` as a function parameter with zero
# imports. Pytest automatically loads `conftest.py` before test collection and builds
# a dependency-injection registry of fixtures by parameter name for that directory tree.


# ==========================================
# REFLECTION
# ==========================================
# 1. Before touching any grading logic, I run `pytest -v` to confirm a clean green
#    baseline across all existing behaviors.
# 2. Next, I update the boundary condition in `grade()` (for example, changing the 'A'
#    threshold from 90 to 85) and update the corresponding boundary test case.
# 3. Running `pytest -v` again immediately proves two things in under a second: the new
#    threshold behaves as requested, and none of the other grade boundaries, parsers,
#    or error paths were accidentally broken by the live edit.