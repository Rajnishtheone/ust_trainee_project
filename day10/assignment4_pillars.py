import math
from typing import Any


class Thermostat:
    """Hide target state and a private change history behind a clean interface."""

    def __init__(self, initial_target: float = 20.0) -> None:
        if initial_target < 5 or initial_target > 30:
            raise ValueError(f"target must be from 5 to 30, got {initial_target}")
        self._target = initial_target
        self.__history: list[float] = []

    def set_target(self, celsius: float) -> None:
        """Validate and set a target, recording the successful change."""
        if celsius < 5 or celsius > 30:
            raise ValueError(f"target must be from 5 to 30, got {celsius}")
        self._target = celsius
        self.__history.append(celsius)

    def status(self) -> str:
        """Return a readable summary of target and recorded changes."""
        return f"Target: {self._target}°C ({len(self.__history)} changes recorded)"


thermostat = Thermostat()
try:
    thermostat.set_target(22.5)
    thermostat.set_target(21.0)
    thermostat.set_target(22.5)
except ValueError as error:
    print("Thermostat validation:", error)
print(thermostat.status())

try:
    print(thermostat.__history)
except AttributeError as error:
    print("Private attribute access:", error)
print("Mangled history name:", [name for name in dir(thermostat) if "history" in name])
# Python renames __history to _Thermostat__history. It protects against accidents,
# but it is not a security boundary because another Python caller can still locate it.


class Circle:
    """A circle shape with no shared parent with the other shapes."""

    def __init__(self, radius: float) -> None:
        if radius <= 0:
            raise ValueError(f"radius must be positive, got {radius}")
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius ** 2

    def describe(self) -> str:
        return f"Circle(radius={self.radius})"


class Rectangle:
    """A rectangle shape with no shared parent."""

    def __init__(self, width: float, height: float) -> None:
        if width <= 0 or height <= 0:
            raise ValueError(
                f"width and height must be positive, got {width}, {height}"
            )
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def describe(self) -> str:
        return f"Rectangle(width={self.width}, height={self.height})"


class Triangle:
    """A triangle shape with no shared parent."""

    def __init__(self, base: float, height: float) -> None:
        if base <= 0 or height <= 0:
            raise ValueError(
                f"base and height must be positive, got {base}, {height}"
            )
        self.base = base
        self.height = height

    def area(self) -> float:
        return self.base * self.height / 2

    def describe(self) -> str:
        return f"Triangle(base={self.base}, height={self.height})"


class Square:
    """A square that is independent of Rectangle and follows the same shape protocol."""

    def __init__(self, side: float) -> None:
        if side <= 0:
            raise ValueError(f"side must be positive, got {side}")
        self.side = side

    def area(self) -> float:
        return self.side ** 2

    def describe(self) -> str:
        return f"Square(side={self.side})"


def total_area(shapes: list[Any]) -> float:
    """Sum areas without isinstance checks or a shared shape parent."""
    return sum(shape.area() for shape in shapes)


shapes = [Circle(2), Rectangle(3, 4), Triangle(6, 2)]
for shape in shapes:
    print(shape.describe())
print(f"total_area: {total_area(shapes):.2f}")

square_shapes = [Circle(2), Rectangle(3, 4), Triangle(6, 2), Square(3)]
for shape in square_shapes:
    print(shape.describe())
print(f"total_area with Square: {total_area(square_shapes):.2f}")


# REFLECTION
# Name mangling is enough for ordinary Python teamwork because it advertises internal
# state, reduces accidental coupling, and does not block code that genuinely has a reason
# to inspect it. The risk on a large team is that mangled names can still be accessed,
# conventions can be ignored, and a refactor of private details can silently break external
# or debugging code that reached through the name.
