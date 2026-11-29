import logging

from gradebook.parsing import PASS_MARK

log = logging.getLogger(__name__)


def grade(score: int) -> str:
    """Return a letter grade for a score from 0 to 100."""
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= PASS_MARK:
        return "C"
    return "F"


def passing(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Return only the student records that meet or exceed PASS_MARK."""
    return [record for record in records if record[1] >= PASS_MARK]


# Proof of __main__ guard:
# 1. `python -m gradebook.grading` -> __name__ is '__main__' -> demo runs and logs grades + passing list.
# 2. `from gradebook import grade, passing` -> __name__ is 'gradebook.grading' -> demo stays silent.
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    sample = [("Alice", 92), ("Bob", 55)]
    for student, score in sample:
        log.info("%s: %d (%s)", student, score, grade(score))
    log.info("Passing: %s", passing(sample)) 

        