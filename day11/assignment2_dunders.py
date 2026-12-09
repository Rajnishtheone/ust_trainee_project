from functools import total_ordering
import sys

sys.stdout.reconfigure(encoding="utf-8")


@total_ordering
class Money:
    """Represent an amount in one currency."""

    def __init__(self, amount: float, currency: str = "INR") -> None:
        self.amount = amount
        self.currency = currency

    def __repr__(self) -> str:
        return f"Money({self.amount}, {self.currency!r})"

    def __str__(self) -> str:
        symbol = "₹" if self.currency == "INR" else ""
        return f"{symbol}{self.amount:.2f}" if symbol else f"{self.amount:.2f} {self.currency}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("cannot compare different currencies")
        return self.amount < other.amount

    def __add__(self, other: object) -> "Money":
        """Add same-currency money; Python invokes __add__ for the left + right."""
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("cannot add different currencies")
        return Money(self.amount + other.amount, self.currency)


class Wallet:
    """Hold Money objects and query or sum a currency."""

    def __init__(self) -> None:
        self.notes: list[Money] = []

    def add(self, money: Money) -> None:
        """Add one Money object."""
        self.notes.append(money)

    def __len__(self) -> int:
        return len(self.notes)

    def __contains__(self, currency: object) -> bool:
        if not isinstance(currency, str):
            return False
        return any(note.currency == currency for note in self.notes)

    def __call__(self, currency: str) -> float:
        return sum(
            note.amount for note in self.notes if note.currency == currency
        )

    def __repr__(self) -> str:
        return f"Wallet(notes={self.notes!r})"


values = [Money(250), Money(99.5), Money(1200)]
print("Repr list:", values)
print("Lowest:", sorted(values)[0])
print("Maximum:", max(values))
print("String:", str(Money(250)))

wallet = Wallet()
wallet.add(Money(250))
wallet.add(Money(99.5))
wallet.add(Money(1200))
wallet.add(Money(300, "USD"))
print(
    f"len(wallet) --> {len(wallet)} | "
    f"'INR' in wallet --> {'INR' in wallet} | "
    f"wallet('INR') --> {wallet('INR')}"
)
print("'USD' in wallet:", "USD" in wallet)

print("Money addition:", Money(100) + Money(50))
print("Wallet repr:", wallet)


# REFLECTION
# __eq__ returns NotImplemented for a foreign object so Python can try the foreign
# object's reverse/equality hook instead of permanently deciding "not equal". If both
# paths decline or have no meaningful implementation, Python then finishes with False.
