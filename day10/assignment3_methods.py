class ShoppingCart:
    """Hold cart items and calculate the cart state."""

    def __init__(self) -> None:
        self.items: list[tuple[str, float]] = []

    def add(self, name: str, price: float) -> None:
        """Add an item, rejecting a zero or negative price."""
        if price <= 0:
            raise ValueError(f"price must be positive, got {price}")
        self.items.append((name, price))

    def remove(self, name: str) -> bool:
        """Remove the named item; return False when it is not present."""
        for index, (item_name, _price) in enumerate(self.items):
            if item_name == name:
                del self.items[index]
                return True
        return False

    def total(self) -> float:
        """Calculate and return the current cart total."""
        return sum(price for _name, price in self.items)

    def receipt(self) -> str:
        """Build a receipt from current items and the composed total method."""
        return f"Items: {len(self.items)} | Total: {format_currency(self.total())}"


def apply_discount(cart: ShoppingCart, percent: float) -> None:
    """Method or free function: free function because it orchestrates but also owns the cart state here."""
    if percent < 0 or percent > 100:
        raise ValueError(f"percent must be from 0 to 100, got {percent}")
    cart.items = [(name, price * (1 - percent / 100)) for name, price in cart.items]


def format_currency(amount: float) -> str:
    """Method or free function: free function because it is general formatting with no per-object state."""
    return f"{amount:,.2f}"


def is_empty(cart: ShoppingCart) -> bool:
    """Method or free function: free function, but it could be a method because it reads one cart."""
    return len(cart.items) == 0


cart = ShoppingCart()
cart.add("Laptop", 80_000.0)
cart.add("Mouse", 1_500.0)
cart.add("Keyboard", 3_000.0)
print("Removed Mouse:", cart.remove("Mouse"))
print("Unknown removal:", cart.remove("Monitor"))
print(cart.receipt())

apply_discount(cart, 10)
print("After 10% discount:", cart.receipt())
print("Cart is empty:", is_empty(cart))

try:
    cart.add("Free item", 0)
except ValueError as error:
    print("Invalid price rejected:", error)

# Positive prices are programmer/data invariants, so add() raises immediately.
# Unknown removal is an ordinary lookup miss; remove() returns False instead of crashing.
# apply_discount needs cart state, but a free function is valid here because it is an
# operation applied explicitly to a cart and does not expose a new cart method API.


# REFLECTION
# Recomputing in total() always reflects added, removed, and discounted items and avoids
# stale-state bugs. Caching the total would make repeated reads faster and can make
# receipt()/other views cheaper, but every state-changing method would need to maintain
# the cache correctly; recomputation is simpler for this small cart.
