import logging

from gradebook import grade, parse_line, passing

log = logging.getLogger(__name__)


def main() -> None:
    """Run the full gradebook demo when executed as `python -m gradebook`."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    raw_lines = ["alice:92", "bob:55"]n                       
    records = [parse_line(line) for line in raw_lines]

    summary = " | ".join(
        f"{name}: {score} ({grade(score)})" for name, score in records
    )
    log.info("%s", summary)
    log.info("Passing: %s", passing(records))


# Running `python -m gradebook` executes this file: gradebook/__main__.py.
if __name__ == "__main__":
    main()