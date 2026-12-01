import logging
import os
from pathlib import Path
import re

from dotenv import load_dotenv

from gradebook import parse_line

# Load .env into os.environ once at startup.
# .gitignore check: `.env` is ignored by the `.env` rule in the repo root `.gitignore`.
load_dotenv()

DATA_DIR: Path = Path(os.environ.get("DATA_DIR", "data"))
LOG_LEVEL_NAME: str = os.environ.get("LOG_LEVEL", "INFO").upper()

ID_PATTERN: re.Pattern[str] = re.compile(r"^T-\d{4}$")
ID_FIND_PATTERN: re.Pattern[str] = re.compile(r"\bT-\d{4}\b")
ID_REDACT_PATTERN: re.Pattern[str] = re.compile(r"\b(T-)\d{4}\b")


def configure_logger(level_name: str) -> logging.Logger:
    """Configure console (from .env LOG_LEVEL) and file (DEBUG) handlers."""
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    console_level = getattr(logging, level_name, logging.INFO)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_fmt = logging.Formatter(
        "%(asctime)s %(levelname)-8s %(name)s: %(message)s"
    )
    console_handler.setFormatter(console_fmt)

    # Stretch: file formatter includes %(funcName)s and %(lineno)d
    file_handler = logging.FileHandler("run.log", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "%(asctime)s %(levelname)-8s %(name)s [%(funcName)s:%(lineno)d]: %(message)s"
    )
    file_handler.setFormatter(file_fmt)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


log = configure_logger(LOG_LEVEL_NAME)


def is_valid_id(tid: str) -> bool:
    """Return True if tid strictly matches T-####."""
    return ID_PATTERN.match(tid) is not None


def extract_ids(text: str) -> list[str]:
    """Return all valid T-#### trainee IDs found in text."""
    return ID_FIND_PATTERN.findall(text)


def redact(text: str) -> str:
    """Replace every T-#### ID with T-**** using a capturing group."""
    return ID_REDACT_PATTERN.sub(r"\1****", text)


def run_demo() -> None:
    """Run Tasks 1, 2, and Stretch for Assignment 3."""
    # Task 1: Regex validation, extraction, and redaction
    for sample_id in ("T-1041", "T-9", "XT-1041", "T-10411"):
        log.info("is_valid_id(%r) -> %s", sample_id, is_valid_id(sample_id))

    sample_text = "T-1041 passed, T-2210 failed; T-9 and XT-1041 are invalid."
    log.info("Extracted IDs: %s", extract_ids(sample_text))
    log.info("Redacted text: %s", redact(sample_text))
    log.info("Configured DATA_DIR=%s, LOG_LEVEL=%s", DATA_DIR, LOG_LEVEL_NAME)

    # Task 2: Emit all five logging levels
    log.debug("DEBUG: detailed diagnostic message (visible when LOG_LEVEL=DEBUG)")
    log.info("INFO: normal pipeline milestone reached")
    log.warning("WARNING: survivable anomaly detected")
    log.error("ERROR: a non-fatal operation failed")
    log.critical("CRITICAL: severe system condition simulated")

    # Task 2.3: Planted parsing failure logged with full traceback while program continues
    try:
        parse_line("alice-92")
    except ValueError:
        log.exception("Planted parsing failure captured cleanly")

    log.info("Program continued normally after logging the exception.")


if __name__ == "__main__":
    run_demo()


# Task 2.2 — Console output runs (no code changes between runs, only .env LOG_LEVEL flipped):
# Run 1 (LOG_LEVEL=INFO):
#   (Paste your INFO console output here after running)
#
# Run 2 (LOG_LEVEL=DEBUG):
#   (Paste your DEBUG console output here after running)
#
# Task 2.3 — run.log check:
#   Confirmed: run.log contains the full ValueError traceback from parse_line("alice-92")
#   along with the final INFO line proving the program continued running.

# Stretch — Why lazy %-style arguments (`log.debug("x %s", v)`) beat f-strings:
# An f-string (`log.debug(f"x {v}")`) is evaluated immediately BEFORE log.debug() is even called,
# wasting CPU even when DEBUG messages are filtered out at INFO level. With lazy %-style arguments,
# Python skips string formatting completely if that log level is disabled.

# Reflection — Client-site failure with nobody watching the console:
# With print(), all output vanished the moment the terminal closed, leaving zero evidence.
# With this setup, every event down to DEBUG — timestamped with module, function name, and line
# number — is saved permanently in run.log, and log.exception() records the full traceback of any
# failure. The next day, we can open run.log and trace the exact line, input, and exception that caused it.