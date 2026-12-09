# UST Pre-Onboarding 2026 — Python Full-Stack (Sprint 1 Hands-On)

**Trainee:** Rajnish Kumar (Pod 15)  
**Program:** UST Pre-Onboarding 2026 
**Repository:** `bootcamp-hackerearth/Batch-Nov-2026-15`  
**Branch:** `Rajnish_Pod15_Handon_Sprint1` (Daily Hands-On & Assignments)  
**Focus:** Modular Python Architecture, Type Safety (`mypy`), Automated Testing (`pytest`), and CLI Engineering

## Repository Structure

```text
Batch-Nov-2026-15/          # Branch: Rajnish_Pod15_Handon_Sprint1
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