from pathlib import Path
from unittest.mock import patch

import pytest

from day15.sprint1_cli.cli import main
from day15.sprint1_cli.models import TraineeRecord


def test_cli_load_list_and_report(
    raw_scores_file: Path, state_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_load = main(["load", str(raw_scores_file), "--state", str(state_file)])
    assert exit_load == 0
    assert "Loaded 3 record(s)" in capsys.readouterr().out

    exit_list = main(["list", "--passing", "--state", str(state_file)])
    out_list = capsys.readouterr().out
    assert exit_list == 0
    assert "Alice" in out_list
    assert "Charlie" in out_list
    assert "Bob" not in out_list

    exit_report = main(["report", "--state", str(state_file)])
    out_report = capsys.readouterr().out
    assert exit_report == 0
    assert "Total trainees : 3" in out_report
    assert "Top performer  : Alice" in out_report


def test_cli_add_save_and_load_state(
    state_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    backup_file = tmp_path / "backup.json"

    assert main(["add", "Diana", "95", "--tags", "python", "--state", str(state_file)]) == 0
    assert "Added: Diana" in capsys.readouterr().out

    assert main(["save", str(backup_file), "--state", str(state_file)]) == 0
    assert "Saved 1 record(s)" in capsys.readouterr().out

    state_file.unlink()
    assert main(["load-state", str(backup_file), "--state", str(state_file)]) == 0
    assert "Restored 1 record(s)" in capsys.readouterr().out


def test_cli_fetch_success_and_failure(
    state_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_trainee = TraineeRecord("Clementine Bauch", 84, tags=["remote"])
    with patch("day15.sprint1_cli.cli.fetch_trainee", return_value=fake_trainee):
        code_ok = main(["fetch", "3", "--state", str(state_file)])
    assert code_ok == 0
    assert "Fetched and added: Clementine Bauch" in capsys.readouterr().out

    with patch("day15.sprint1_cli.cli.fetch_trainee", return_value=None):
        code_fail = main(["fetch", "999", "--state", str(state_file)])
    assert code_fail == 1
    assert "Could not fetch trainee" in capsys.readouterr().err


def test_cli_add_invalid_score_returns_nonzero(
    state_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["add", "Eve", "150", "--state", str(state_file)])
    assert exit_code == 1
    assert "Score must be between 0 and 100" in capsys.readouterr().err