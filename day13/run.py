import logging

# Import form 1 (whole module): Use when you need many items from a module or want its origin to stay clear.
import gradebook.grading

# Import form 2 (from-import): Use when you only need a few well-known functions directly.
from gradebook import grade, parse_line, passing

# Import form 3 (alias): Use when you want to shorten a long module path or avoid a name clash.
import gradebook.grading as gr

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)


def main() -> None:
    """Run the gradebook demo and show all three import forms."""
    raw_lines = ["alice:92", "bob:55"]
    records = [parse_line(line) for line in raw_lines]

    summary = " | ".join(
        f"{name}: {score} ({grade(score)})" for name, score in records
    )
    log.info("%s", summary)
    log.info("Passing students: %s", passing(records))

    # Using Form 1 (module) and Form 3 (alias)
    log.info("Form 1 (module) grade(85): %s", gradebook.grading.grade(85))
    log.info("Form 3 (alias)  grade(95): %s", gr.grade(95))


if __name__ == "__main__":
    main()


# Shadowing trap (do NOT create json.py):
# If a file named json.py sits next to run.py, `import json` loads that local file
# instead of Python's built-in json module. Python searches sys.path in order:
# script directory first -> standard library -> site-packages. Because the script folder
# is checked first, a local json.py shadows the real standard-library module.

# Reflection — Why must __init__.py stay light?
# Python runs __init__.py automatically the first time anything from the package is imported.
# If __init__.py contains slow work or side effects (like file reads, API calls, or DB connections),
# every program that imports even one small helper pays that startup delay and triggers unwanted side effects.
# Keeping __init__.py strictly to simple re-exports makes imports fast and predictable.