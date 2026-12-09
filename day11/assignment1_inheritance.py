class Vehicle:
    """A basic vehicle identified by make and model."""

    def __init__(self, make: str, model: str) -> None:
        self.make = make
        self.model = model

    def describe(self) -> str:
        """Return the basic vehicle description."""
        return f"{self.make} {self.model}"

    def __repr__(self) -> str:
        return f"Vehicle(make={self.make!r}, model={self.model!r})"


class TagMixin:
    """Add a simple tag capability without defining an __init__ of its own."""

    def add_tag(self, tag: str) -> None:
        """Create a tag list lazily and add one tag."""
        tags = getattr(self, "_tags", None)
        if tags is None:
            tags = []
            setattr(self, "_tags", tags)
        tags.append(tag)

    def tags(self) -> list[str]:
        """Return the tags currently attached to this object."""
        return getattr(self, "_tags", []).copy()

    def __repr__(self) -> str:
        return f"TagMixin(tags={self.tags()!r})"


class ElectricVehicle(TagMixin, Vehicle):
    """A vehicle with an electric battery."""

    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        super().__init__(make, model)
        self.battery_kwh = battery_kwh

    def describe(self) -> str:
        """Extend the vehicle description with battery size."""
        return f"{super().describe()} | {self.battery_kwh} kWh battery"

    def __repr__(self) -> str:
        return (
            f"ElectricVehicle(make={self.make!r}, model={self.model!r}, "
            f"battery_kwh={self.battery_kwh!r})"
        )


class ElectricScooter(ElectricVehicle):
    """An electric vehicle that also has a maximum speed."""

    def __init__(
        self, make: str, model: str, battery_kwh: int, max_speed: int
    ) -> None:
        super().__init__(make, model, battery_kwh)
        self.max_speed = max_speed

    def describe(self) -> str:
        """Extend the three-level chain with maximum speed."""
        return f"{super().describe()} | max {self.max_speed} km/h"

    def __repr__(self) -> str:
        return (
            f"ElectricScooter(make={self.make!r}, model={self.model!r}, "
            f"battery_kwh={self.battery_kwh!r}, max_speed={self.max_speed!r})"
        )


scooter = ElectricScooter("Ather", "450X", 3, 90)
print(scooter.describe())
print("is Vehicle:", isinstance(scooter, Vehicle))
print("is ElectricVehicle:", isinstance(scooter, ElectricVehicle))
print("is ElectricScooter:", isinstance(scooter, ElectricScooter))
print("MRO:", ElectricScooter.__mro__)

ev = ElectricVehicle("Tata", "Nexon", 40)
ev.add_tag("daily commute")
print("Tagged EV:", ev, ev.tags())

plain_vehicle = Vehicle("Tata", "Nexon")
print("Plain Vehicle repr:", plain_vehicle)
print("Plain Vehicle has add_tag:", hasattr(plain_vehicle, "add_tag"))
print("ElectricVehicle MRO:", ElectricVehicle.__mro__)
# add_tag lookup starts in ElectricVehicle, continues through TagMixin, then Vehicle,
# so the capability comes from the mixin before the normal vehicle methods.


class BrokenElectricVehicle(ElectricVehicle):
    """Stretch example that deliberately omits super().__init__."""

    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        # Stretch: deliberately removed super().__init__(make, model)
        self.battery_kwh = battery_kwh

    def __repr__(self) -> str:
        return (
            f"BrokenElectricVehicle(make={getattr(self, 'make', None)!r}, "
            f"model={getattr(self, 'model', None)!r}, "
            f"battery_kwh={self.battery_kwh!r})"
        )


try:
    BrokenElectricVehicle("Tata", "Nexon", 40).describe()
except AttributeError as error:
    print("Broken stretch error:", error)

# The actual TypeError/AttributeError appears when describe reaches super().describe:
# AttributeError: 'BrokenElectricVehicle' object has no attribute 'make'
# The real missing initialization is far away from the later failed attribute lookup.


class Left:
    """First parent in a small MRO demonstration."""

    def __init__(self) -> None:
        super().__init__()

    def __repr__(self) -> str:
        return "Left()"


class Right:
    """Second parent in a small MRO demonstration."""

    def __init__(self) -> None:
        super().__init__()

    def __repr__(self) -> str:
        return "Right()"


class Both(Left, Right):
    """Both parents illustrate MRO-relative super behavior."""

    def __init__(self) -> None:
        super().__init__()

    def __repr__(self) -> str:
        return "Both()"


print("Two-parent MRO:", Both.__mro__)
# In Both.__init__, super() is Left and super() in Left is Right, so it does not mean
# "call my direct parent" by itself; it means the next implementation after this class
# in Both's MRO.


# REFLECTION
# super() means "continue at the next class in this object's MRO", not "call my
# immediate parent." In Left-Right-Both above, calling super() from Left after Both
# reaches Right, despite Right not being Left's parent. That MRO reading explains
# cooperative constructors and mixins correctly.
