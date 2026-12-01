from pathlib import Path
import pytest

from day15.sprint1_cli.errors import StorageError
from day15.sprint1_cli.models import TraineeRecord
from day15.sprint1_cli.reports import filter_passing, format_table, summarize
from day15.sprint1_cli.storage import load_state, save_state


def test_save_and_load_state_roundtrip(
    state_file: Path, sample_roster: list[TraineeRecord]
) -> None:
    save_state(state_file, sample_roster)
    restored = load_state(state_file)
    assert restored == sample_roster


def test_load_state_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(StorageError):
        load_state(tmp_path / "does_not_exist.json")


def test_load_state_corrupt_json_raises(state_file: Path) -> None:
    state_file.write_text("{bad-json", encoding="utf-8")
    with pytest.raises(StorageError):
        load_state(state_file)


def test_load_state_non_list_raises(state_file: Path) -> None:
    state_file.write_text('{"name": "Alice"}', encoding="utf-8")
    with pytest.raises(StorageError):
        load_state(state_file)


def test_filter_passing(sample_roster: list[TraineeRecord]) -> None:
    passing = filter_passing(sample_roster)
    assert [r.name for r in passing] == ["Alice", "Charlie"]


def test_summarize_populated_and_empty(sample_roster: list[TraineeRecord]) -> None:
    stats = summarize(sample_roster)
    assert stats == {
        "total": 3,
        "passing": 2,
        "failing": 1,
        "average": 75.0,
        "highest": "Alice",
    }

    empty_stats = summarize([])
    assert empty_stats["total"] == 0
    assert empty_stats["highest"] is None


def test_format_table(sample_roster: list[TraineeRecord]) -> None:
    table = format_table(sample_roster)
    assert "Alice" in table
    assert "PASS" in table
    assert "FAIL" in table
    assert format_table([]) == "No trainee records found."