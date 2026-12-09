import traceback


class BankError(Exception):
    """Base class for errors raised by bank operations."""

    def to_response(self) -> dict[str, str]:
        """Return a small, transport-neutral error response."""
        return {"error": type(self).__name__, "message": str(self)}


class InsufficientFundsError(BankError):
    """Raised when an account cannot cover a requested transfer."""

    def __init__(self, balance: float, requested: float) -> None:
        self.balance = balance
        self.requested = requested
        super().__init__(
            f"insufficient funds: balance is {balance}, requested {requested}"
        )


class InvalidAccountError(BankError):
    """Raised when a transfer references an unknown account."""

    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f"unknown account: {account_id}")


class DailyLimitError(BankError):
    """Raised when a transfer exceeds the maximum permitted amount."""

    def __init__(self, limit: float) -> None:
        self.limit = limit
        super().__init__(f"transfer exceeds daily limit of {limit}")


class AccountDataError(BankError):
    """Raised when an account-data line cannot be parsed."""


def transfer(
    accounts: dict[str, float], src: str, dst: str, amount: float
) -> None:
    """Transfer funds after validating account IDs, limit, and available balance."""
    if src not in accounts:
        raise InvalidAccountError(src)
    if dst not in accounts:
        raise InvalidAccountError(dst)
    if amount > 25_000:
        raise DailyLimitError(25_000)
    if accounts[src] < amount:
        raise InsufficientFundsError(accounts[src], amount)

    accounts[src] -= amount
    accounts[dst] += amount


def load_accounts(text: str) -> dict[str, float]:
    """Parse id:balance lines and chain malformed-row errors."""
    accounts: dict[str, float] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            fields = line.split(":")
            account_id = fields[0].strip()
            balance = float(fields[1].strip())
        except (ValueError, IndexError) as e:
            raise AccountDataError(f"account data line invalid: {line}") from e
        accounts[account_id] = balance
    return accounts


def main() -> None:
    """Run transfer handling and account-file parsing examples."""
    accounts = {"checking": 500.0, "savings": 100.0}
    try:
        transfer(accounts, "checking", "savings", 700.0)
    except InsufficientFundsError as e:
        print(f"InsufficientFundsError: balance={e.balance}, requested={e.requested}")

    for src, dst, amount in (
        ("unknown", "savings", 10.0),
        ("checking", "unknown", 10.0),
        ("checking", "savings", 25_001.0),
    ):
        try:
            transfer(accounts, src, dst, amount)
        except BankError as e:
            print("Bank error response:", e.to_response())

    print("Good accounts:", load_accounts("checking:500.0\nsavings:100.0"))
    try:
        load_accounts("checking:500.0\ncorrupt-row")
    except BankError as e:
        print("Caught malformed account data:", e)
        print("Chained account-data traceback:")
        traceback.print_exception(e)


if __name__ == "__main__":
    main()


# STRETCH: Suggested HTTP mapping: InvalidAccountError -> 404, DailyLimitError -> 400,
# InsufficientFundsError -> 422, and AccountDataError -> 400. Each exception still
# inherits `to_response()` from BankError for a consistent JSON-shaped body.
#
# Representative chained traceback from load_accounts("corrupt-row"):
# Traceback (most recent call last):
#   File "assignment3_hierarchy.py", line 69, in load_accounts
#     balance = float(fields[1].strip())
# IndexError: list index out of range
#
# The above exception was the direct cause of the following exception:
#
# Traceback (most recent call last):
#   File "assignment3_hierarchy.py", line 96, in main
#     load_accounts("checking:500.0\ncorrupt-row")
#   File "assignment3_hierarchy.py", line 71, in load_accounts
#     raise AccountDataError(f"account data line invalid: {line}") from e
# AccountDataError: account data line invalid: corrupt-row
#
# One shared BankError base class lets future handlers catch every bank-domain failure
# consistently without knowing each current or future subclass. Other developers can
# add a new specific exception next month without forcing every caller to change.
