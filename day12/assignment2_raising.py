from collections.abc import Callable
from functools import wraps
import traceback
from typing import ParamSpec, TypeVar


P = ParamSpec("P")
R = TypeVar("R")


def set_percentage(value: float) -> float:
    """Return a valid percentage or raise ValueError with the rejected value."""
    if not 0 <= value <= 100:
        raise ValueError(f"percentage must be between 0 and 100; got {value}")
    return value


def withdraw(balance: float, amount: float) -> float:
    """Return the remaining balance or explain why the withdrawal is invalid."""
    if amount < 0:
        raise ValueError(f"withdrawal amount cannot be negative; got {amount}")
    if amount > balance:
        raise ValueError(
            f"insufficient funds: balance is {balance}, requested {amount}"
        )
    return balance - amount


def parse_config(text: str) -> dict[str, str]:
    """Parse key=value lines, preserving the parsing failure as the cause."""
    config: dict[str, str] = {}
    for line in text.splitlines():
        try:
            key, value = line.split("=", maxsplit=1)
        except ValueError as e:
            raise RuntimeError(f"config line invalid: {line}") from e
        config[key.strip()] = value.strip()
    return config


def parse_config_quiet(text: str) -> dict[str, str]:
    """Parse key=value lines while hiding the lower-level parsing traceback."""
    config: dict[str, str] = {}
    for line in text.splitlines():
        try:
            key, value = line.split("=", maxsplit=1)
        except ValueError:
            raise RuntimeError(f"config line invalid: {line}") from None
        config[key.strip()] = value.strip()
    return config


def audit(func: Callable[P, R]) -> Callable[P, R]:
    """Log the failing function name and preserve its original exception."""
    @wraps(func)
    def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return func(*args, **kwargs)
        except Exception:
            print(f"FAILED in {func.__name__}")
            raise

    return wrapped


@audit
def audited_operation() -> None:
    """Raise a representative error through the audit decorator."""
    raise ValueError("invalid audited input")


def main() -> None:
    """Run validation, exception chaining, and auditing examples."""
    print("Valid percentage:", set_percentage(82.5))
    for invalid_percentage in (-2.0, 105.0):
        try:
            set_percentage(invalid_percentage)
        except ValueError as e:
            print(f"Rejected percentage: {e}")

    print("Balance after withdrawal:", withdraw(100.0, 35.0))
    for amount in (-5.0, 150.0):
        try:
            withdraw(100.0, amount)
        except ValueError as e:
            print(f"Rejected withdrawal: {e}")

    try:
        parse_config("valid=yes\nbroken-line")
    except RuntimeError as e:
        print("Chained parse_config traceback:")
        traceback.print_exception(e)

    try:
        parse_config_quiet("broken-line")
    except RuntimeError as e:
        print("Suppressed parse_config_quiet traceback:")
        traceback.print_exception(e)

    try:
        audited_operation()
    except ValueError as e:
        print("Audited exception traceback (original error preserved):")
        traceback.print_exception(e)

    # Correct ordering: the specific handler runs before the broad fallback.
    try:
        int("bad")
    except ValueError as e:
        print(f"Specific handler ran first: {type(e).__name__}")
    except Exception as e:
        print(f"Fallback handler: {type(e).__name__}")


if __name__ == "__main__":
    main()


# STRETCH: Handler ordering
# Wrong: `except Exception` before `except ValueError` catches ValueError first, making
# the specific handler unreachable. Correct: put `except ValueError` before `except
# Exception`; Python selects the first matching handler.


# Representative chained traceback from parse_config("valid=yes\nbroken-line"):
# Traceback (most recent call last):
#   File "assignment2_raising.py", line 34, in parse_config
#     key, value = line.split("=", maxsplit=1)
# ValueError: not enough values to unpack (expected 2, got 1)
#
# The above exception was the direct cause of the following exception:
#
# Traceback (most recent call last):
#   File "assignment2_raising.py", line 89, in main
#     parse_config("valid=yes\nbroken-line")
#   File "assignment2_raising.py", line 36, in parse_config
#     raise RuntimeError(f"config line invalid: {line}") from e
# RuntimeError: config line invalid: broken-line
#
# Representative single traceback from parse_config_quiet("broken-line"):
# Traceback (most recent call last):
#   File "assignment2_raising.py", line 95, in main
#     parse_config_quiet("broken-line")
#   File "assignment2_raising.py", line 48, in parse_config_quiet
#     raise RuntimeError(f"config line invalid: {line}") from None
# RuntimeError: config line invalid: broken-line
#
# Use `from e` when the low-level cause (for example a bad split) will help diagnose
# the failure; use `from None` when that implementation detail is distracting and the
# higher-level error is sufficient. Hiding a chain can waste time when a production
# config line is rejected: without the original ValueError, a maintainer may inspect
# the config parser's wrapper instead of immediately seeing that the delimiter is absent.
