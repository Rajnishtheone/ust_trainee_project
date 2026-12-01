from pathlib import Path
import pytest

from day15.sprint1_cli.models import TraineeRecord


@pytest.fixture
def sample_roster() -> list[TraineeRecord]:
    return [
        TraineeRecord("Alice", 92, tags=["python", "git"]),
        TraineeRecord("Bob", 55),
        TraineeRecord("Charlie", 78, tags=["pytest"]),
    ]


@pytest.fixture
def raw_scores_file(tmp_path: Path) -> Path:
    file_path = tmp_path / "scores.txt"
    file_path.write_text(
        "# Sprint 1 sample scores\nalice:92\n\n  BOB : 55  \ncharlie:78\n",
        encoding="utf-8",
    )
    return file_path


@pytest.fixture
def state_file(tmp_path: Path) -> Path:
    return tmp_path / "gradebook_state.json"