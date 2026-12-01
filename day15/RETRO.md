# Sprint 1 Retrospective — Python Full-Stack Pre-Onboarding

## Start
- **Running `mypy` before every commit:** Catching `None`-handling bugs and mismatched types statically before running code prevents runtime crashes during live demos.
- **Designing custom exception hierarchies early:** Separating domain errors (`RecordFormatError`, `ScoreRangeError`, `StorageError`) makes CLI exit codes and `pytest.raises` tests explicit and readable.
- **Using dataclasses for domain records:** Replacing raw tuples and dictionaries with validated `@dataclass` models keeps business rules centralized in `__post_init__`.

## Stop
- **Hardcoding cross-package imports without package context:** Using relative imports (`from .models import ...`) inside packages avoids path-dependent `ModuleNotFoundError` issues across different working directories.
- **Leaving external HTTP calls unmocked in tests:** Patching `requests` where it is used ensures the entire test suite runs deterministically offline in under two seconds.

## Continue
- **Incremental task-by-task commits:** Building and verifying small layers (models -> parser -> storage/services -> CLI -> tests) keeps Git history clean and makes live edits safe.
- **Streaming large files with generators:** Using `yield` pipelines keeps memory usage constant and avoids reading entire files when only partial results are needed.

## Final Verification Summary
- **Static Type Checking (`mypy --ignore-missing-imports day15/`):** `Success: no issues found in 14 source files`
- **Offline Test Suite (`pytest -v --cov=day15.sprint1_cli --cov-report=term-missing day15/tests/`):** `31 passed`, **95% total coverage** across `day15/sprint1_cli` (`100%` on `errors.py`, `parsing.py`, and `reports.py`; `99%` on `cli.py`; `90%` on `models.py`; `89%` on `storage.py`; `84%` on `services.py`)