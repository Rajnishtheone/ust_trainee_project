import logging

PASS_MARK: int = 60
log = logging.getLogger(__name__)


def parse_line(raw: str) -> tuple[str, int]:
    """Parse and validate a 'name:score' string into (Name, score)."""
    parts = raw.strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"Expected 'name:score' format, got: {raw!r}")

    name_part, score_part = parts[0].strip(), parts[1].strip()
    if not name_part:
        raise ValueError("Name cannot be empty.")

    try:
        score = int(score_part)
    except ValueError as exc:
        raise ValueError(f"Score must be an integer, got: {score_part!r}") from exc

    if not 0 <= score <= 100:
        raise ValueError(f"Score must be between 0 and 100, got: {score}")

    return name_part.title(), score


# Proof of __main__ guard:
# 1. `python -m gradebook.parsing` -> __name__ is '__main__' -> demo runs and logs ('Demo', 75).
# 2. `from gradebook import parse_line` -> __name__ is 'gradebook.parsing' -> demo stays silent.
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    log.info("%s", parse_line("demo:75"))