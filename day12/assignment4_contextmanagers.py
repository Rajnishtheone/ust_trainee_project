from collections.abc import Generator
from contextlib import contextmanager, suppress
from types import TracebackType
import time


class StopwatchCM:
    """Measure a with-block and report whether it completed successfully."""

    def __init__(self, label: str) -> None:
        self.label = label
        self.elapsed = 0.0
        self._start = 0.0

    def __enter__(self) -> "StopwatchCM":
        self._start = time.perf_counter()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        _exc: BaseException | None,
        _traceback: TracebackType | None,
    ) -> bool:
        _ = _exc, _traceback
        self.elapsed = time.perf_counter() - self._start
        status = "ok" if exc_type is None else "FAILED"
        print(f"{self.label}: {self.elapsed:.4f}s [{status}]")
        return False


class TransactionCM:
    """Print transaction lifecycle messages without suppressing failures."""

    def __enter__(self) -> "TransactionCM":
        print("BEGIN")
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        _exc: BaseException | None,
        _traceback: TracebackType | None,
    ) -> bool:
        _ = _exc, _traceback
        if exc_type is None:
            print("COMMIT")
        else:
            print(f"ROLLBACK ({exc_type.__name__})")
        return False


@contextmanager
def stopwatch(label: str) -> Generator[dict[str, float], None, None]:
    """Time a block and expose elapsed time in a mutable result dictionary."""
    results = {"elapsed": 0.0}
    start = time.perf_counter()
    try:
        yield results
    finally:
        results["elapsed"] = time.perf_counter() - start
        print(f"{label}: {results['elapsed']:.4f}s")


def main() -> None:
    """Demonstrate class-based and generator-based context managers."""
    with StopwatchCM("class-clean") as clean_watch:
        sum(range(10_000))
    print(f"Stored clean elapsed: {clean_watch.elapsed:.4f}s")

    try:
        with StopwatchCM("class-failed"):
            raise ValueError("stopwatch failure example")
    except ValueError as e:
        print(f"Outer handler caught: {type(e).__name__}: {e}")

    with TransactionCM():
        print("Working in transaction")

    try:
        with TransactionCM():
            raise RuntimeError("transaction failure example")
    except RuntimeError as e:
        print(f"Outer handler caught: {type(e).__name__}: {e}")

    with stopwatch("generator-clean") as clean_results:
        sum(range(10_000))
    print(f"Readable after with: {clean_results['elapsed']:.4f}s")

    try:
        with stopwatch("generator-failed") as failed_results:
            raise KeyError("generator stopwatch failure example")
    except KeyError as e:
        print(f"Outer handler caught: {type(e).__name__}: {e}")
    print(f"Failed block still recorded: {failed_results['elapsed']:.4f}s")

    settings = {"theme": "dark", "language": "en"}
    contrast_settings = settings.copy()
    for key in ("theme", "language", "timezone"):
        try:
            contrast_settings.pop(key)
        except KeyError:
            pass
    print("try/except/pass settings:", contrast_settings)

    settings = {"theme": "dark", "language": "en"}
    for key in ("theme", "language", "timezone"):
        with suppress(KeyError):
            settings.pop(key)
    print("contextlib.suppress settings:", settings)


if __name__ == "__main__":
    main()


# The statement `with StopwatchCM("t") as s:` expands conceptually to:
# manager = StopwatchCM("t")
# s = manager.__enter__()
# try:
#     ...  # body of the with statement
# finally:
#     manager.__exit__(exc_type, exc, traceback)
#
# In a @contextmanager generator, deleting try/finally around yield means an exception
# raised by the with-block is thrown back into the generator and unwinds it immediately;
# code after yield is skipped, so elapsed-time recording and teardown output are lost.
#
# Returning True from __exit__ is legitimate for a narrowly scoped suppressor such as
# contextlib.suppress(FileNotFoundError) during optional-file cleanup. Suppressing an
# exception from a database transaction manager would be a serious bug because callers
# could proceed as though a failed transaction had succeeded.
