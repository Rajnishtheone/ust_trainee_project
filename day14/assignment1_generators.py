from collections.abc import Generator, Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path
import time
from typing import TypeVar

from day13.gradebook.parsing import parse_line


# ==========================================
# TASK 1: The protocol by hand — then owned
# ==========================================

# 1. Drive iter()/next() manually until StopIteration
scores: list[int] = [92, 55, 78]
it: Iterator[int] = iter(scores)

try:
    while True:
        value = next(it)
        print("Manual next():", value)
except StopIteration:
    # A normal `for` loop quietly catches StopIteration behind the scenes
    # and exits the loop cleanly instead of crashing.
    print("Caught StopIteration — loop finished.")

# 2. Demonstrate iterator exhaustion
it_once: Iterator[int] = iter(scores)
print("First list(it_once):", list(it_once))   # [92, 55, 78]
print("Second list(it_once):", list(it_once))  # []

# Why the LIST survives: `scores` is an iterable (a container), not an iterator.
# Calling iter(scores) creates a brand-new cursor at index 0 every time, whereas
# `it_once` is a single forward-only cursor that stays permanently at the end.


# 3. Make a custom class iterable with __iter__
class Roster:
    def __init__(self, members: list[str]) -> None:
        self._members = members

    def __iter__(self) -> Iterator[str]:
        return iter(self._members)


batch = Roster(["Alice", "Bob", "Charlie"])

# Prove `for`, `list()`, and unpacking all work:
for member in batch:
    print("Roster loop:", member)

print("Roster as list:", list(batch))
first, second, third = batch
print("Roster unpacked:", first, second, third)


# ==========================================
# TASK 2: A lazy pipeline
# ==========================================

lines_read_count: int = 0


def read_lines(path: Path) -> Iterator[str]:
    """Yield stripped, non-empty lines lazily from a file."""
    global lines_read_count
    with open(path, encoding="utf-8") as f:
        for line in f:
            lines_read_count += 1
            cleaned = line.strip()
            if cleaned:
                yield cleaned


def parse(lines: Iterable[str]) -> Iterator[tuple[str, int]]:
    """Yield (name, score) tuples using Day 13's parser."""
    for line in lines:
        yield parse_line(line)


def top_scorers(
    records: Iterable[tuple[str, int]], mark: int = 75
) -> Generator[tuple[str, int], None, None]:
    """Filter passing records lazily using a generator expression."""
    return (rec for rec in records if rec[1] >= mark)


# Generate a 1,000-line test file
sample_file = Path("day14/sample_scores.txt")
with open(sample_file, "w", encoding="utf-8") as f:
    for i in range(1, 1001):
        score = 80 if i % 2 == 1 else 50
        f.write(f"Student{i}:{score}\n")

# Chain all three stages and consume only the first 5 results
pipeline = top_scorers(parse(read_lines(sample_file)), mark=75)
first_five: list[tuple[str, int]] = []

for record in pipeline:
    first_five.append(record)
    if len(first_five) == 5:
        break

pipeline.close()
print("First 5 top scorers:", first_five)
print(f"Lines read before 5 results: {lines_read_count} (out of 1000)")

# Clean up the temporary generated file
sample_file.unlink(missing_ok=True)


# 3. Flatten multiple iterables lazily using `yield from`
T = TypeVar("T")


def flatten(*iterables: Iterable[T]) -> Iterator[T]:
    for item_group in iterables:
        yield from item_group


print("Flattened lists:", list(flatten([92, 55], [78, 88], [100])))


# ==========================================
# STRETCH: @contextmanager stopwatch phases
# ==========================================


@contextmanager
def stopwatch(label: str) -> Iterator[None]:
    start = time.perf_counter()                # before-yield: runs during __enter__
    try:
        yield                                  # paused: caller's `with` block runs here
    finally:
        elapsed = time.perf_counter() - start  # after-yield: runs during __exit__
        print(f"[{label}] {elapsed:.4f}s")     # after-yield: teardown output


with stopwatch("flatten-test"):
    _ = list(flatten(range(1000), range(1000)))


# ==========================================
# REFLECTION
# ==========================================
# Production scenario: Scanning a 50 GB production server log file (or paginating
# through millions of API records) to find the first 5 critical error entries inside
# a Docker container with a strict 512 MB RAM limit. Loading the entire dataset into
# a list would immediately trigger an Out-Of-Memory (OOM) crash, whereas a lazy
# generator pipeline holds only one line in memory at a time and stops reading the
# moment the 5th match is found.