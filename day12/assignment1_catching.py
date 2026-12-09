from collections.abc import Callable
from functools import wraps
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ParamSpec, TypeVar


P = ParamSpec("P")
R = TypeVar("R")


def retry(times: int) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Retry a function up to ``times`` more times when it returns an empty list."""
    if times < 0:
        raise ValueError("times must be non-negative")

    def decorate(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(times + 1):
                result = func(*args, **kwargs)
                if result != [] or attempt == times:
                    return result
                print(f"Retrying after empty result ({attempt + 1}/{times})")
            raise RuntimeError("unreachable retry state")

        return wrapped

    return decorate


@retry(times=3)
def safe_load(path: str) -> list[int]:
    """Read integer values from a file, reporting invalid contents as an empty list."""
    try:
        with open(path, encoding="utf-8") as file:
            values = [int(line.strip()) for line in file if line.strip()]
    except ValueError as e:
        print(f"Invalid integer: {e}")
        return []
    else:
        print(f"Loaded {len(values)} values from {path}")
        return values
    finally:
        print("closed")


def read_missing_key() -> object:
    """Raise KeyError for the shared LookupError demonstration."""
    return {"present": 1}["missing"]


def read_missing_index() -> object:
    """Raise IndexError for the shared LookupError demonstration."""
    return [][0]


def main() -> None:
    """Run focused examples of catching and cleaning up exceptions."""
    try:
        int("not-an-integer")
    except ValueError as e:
        print(f"ValueError: {e}")

    try:
        len(5)  # type: ignore[arg-type]
    except TypeError as e:
        print(f"TypeError: {e}")

    try:
        {"present": 1}["missing"]
    except KeyError as e:
        print(f"KeyError: {e}")

    try:
        [][0]
    except IndexError as e:
        print(f"IndexError: {e}")

    try:
        getattr(None, "name")
    except AttributeError as e:
        print(f"AttributeError: {e}")

    try:
        open("definitely-missing-day12-file.txt", encoding="utf-8")
    except FileNotFoundError as e:
        print(f"FileNotFoundError: {e}")

    # KeyError and IndexError both inherit from LookupError, so one handler covers both.
    lookup_operations: list[Callable[[], object]] = [
        read_missing_key,
        read_missing_index,
    ]
    for operation in lookup_operations:
        try:
            operation()
        except LookupError as e:
            print(f"LookupError: {type(e).__name__}: {e}")

    with TemporaryDirectory() as temp_dir:
        good_path = Path(temp_dir) / "good.txt"
        corrupt_path = Path(temp_dir) / "corrupt.txt"
        missing_path = Path(temp_dir) / "missing.txt"
        good_path.write_text("12\n34\n", encoding="utf-8")
        corrupt_path.write_text("12\nnot-a-number\n", encoding="utf-8")

        print("Good file result:", safe_load(str(good_path)))
        print("Corrupt file result:", safe_load(str(corrupt_path)))

        try:
            safe_load(str(missing_path))
        except FileNotFoundError as e:
            # safe_load intentionally does not catch this: callers decide how to handle
            # an absent file, while its finally block still reports cleanup.
            print(f"Missing file propagated: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()


# REFLECTION
# If a database lookup and its success-path update both sit inside one try, a bug such
# as KeyError from a misspelled result field can be mistaken for an expected lookup
# failure and handled as "not found." Keeping only risky work in try and putting normal
# success logic in else makes exception ownership clear: only errors from the guarded
# operation reach its handlers, else bugs surface naturally, and finally cleanup runs
# after success, a handled failure, or a propagated exception.
