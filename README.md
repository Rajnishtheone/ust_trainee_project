# UST Pre-Onboarding 2026 — Python Full-Stack (Sprint 1)

**Trainee:** Rajnish Kumar (Pod 15)  
**Program:** UST Pre-Onboarding 2026 — G A Menon Academy  
**Focus:** Modular Python Architecture, Type Safety (`mypy`), Automated Testing (`pytest`), and CLI Engineering

---

## Repository Structure

```text
ust_trainee_project/
├── day13/                  # Modular packages, stdlib, dotenv config, logging & requests
│   ├── gradebook/          # Reusable grading and line-parsing package
│   └── assignment*.py      # Config, logging, and HTTP client exercises
├── day14/                  # Iterators, lazy generators, dataclasses, mypy & mocked pytest
│   ├── assignment1_generators.py
│   ├── assignment2_dataclasses.py
│   ├── test_gradebook.py
│   └── test_services.py
└── day15/                  # Sprint 1 Capstone — Trainee Gradebook CLI
    ├── sprint1_cli/        # Modular CLI package (errors, models, parsing, reports, storage, services, cli)
    ├── tests/              # Offline pytest suite (31 tests, 95% coverage)
    └── RETRO.md            # Sprint 1 Start / Stop / Continue retrospective
```

---

## Quick Setup

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install required tools and libraries:**
   ```powershell
   pip install requests python-dotenv mypy pytest pytest-cov
   ```

---

## Running the Day 15 Capstone CLI (`sprint1_cli`)

Run all commands from the `ust_trainee_project` root directory:

```powershell
# View all 6 subcommands and options
python -m day15.sprint1_cli.cli --help

# Add trainee records with optional tags
python -m day15.sprint1_cli.cli add Alice 92 --tags python git
python -m day15.sprint1_cli.cli add Bob 55

# Bulk-load records from a name:score text file
python -m day15.sprint1_cli.cli load day13/data/scores.txt

# List all trainees or filter to passing scores (>= 60)
python -m day15.sprint1_cli.cli list
python -m day15.sprint1_cli.cli list --passing

# View summary statistics (total, pass/fail counts, average, top scorer)
python -m day15.sprint1_cli.cli report

# Fetch a trainee profile from the remote API (JSONPlaceholder)
python -m day15.sprint1_cli.cli fetch 1

# Export or restore gradebook JSON state
python -m day15.sprint1_cli.cli save backup_state.json
python -m day15.sprint1_cli.cli load-state backup_state.json
```

---

## Verification & Quality Gates

All tests run **100% offline** using `unittest.mock` and `pytest` `tmp_path` fixtures:

```powershell
# Static type-checking across the Sprint 1 CLI and tests
mypy --ignore-missing-imports day15/

# Run Day 15 test suite with branch/line coverage
python -m pytest -v --cov=day15.sprint1_cli --cov-report=term-missing day15/tests/

# Run all 52 tests across Day 14 and Day 15
python -m pytest -v day14/ day15/tests/
```

### Verification Results
* **`mypy`:** `Success: no issues found in 14 source files`
* **`pytest` (Day 15):** `31 passed` — **95% total coverage** across `day15/sprint1_cli`
* **`pytest` (Combined Day 14 + Day 15):** `52 passed` in ~1.1s

---

