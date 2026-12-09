class Thermometer:
    """Store a Celsius reading behind a validated property."""

    def __init__(self, celsius: float = 0.0) -> None:
        self.celsius = celsius

    @property
    def celsius(self) -> float:
        """Return the stored Celsius reading."""
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value

    @celsius.deleter
    def celsius(self) -> None:
        self._celsius = 0.0
        print("reading cleared")

    @property
    def fahrenheit(self) -> float:
        """Return Celsius converted to Fahrenheit as a computed read-only value."""
        return self._celsius * 9 / 5 + 32

    @classmethod
    def from_fahrenheit(cls, value: float) -> "Thermometer":
        """Construct from Fahrenheit using cls, preserving subclass type."""
        celsius = (value - 32) * 5 / 9
        return cls(celsius)

    @staticmethod
    def is_freezing(celsius: float) -> bool:
        """Return True at or below the freezing point."""
        return celsius <= 0

    def __repr__(self) -> str:
        return f"Thermometer(celsius={self.celsius!r})"


class LabThermometer(Thermometer):
    """A thermometer type used for laboratory readings."""

    def __repr__(self) -> str:
        return f"LabThermometer(celsius={self.celsius!r})"


thermometer = Thermometer(37)
print("Plain caller syntax:", thermometer.celsius)
thermometer.celsius = 20
print("Fahrenheit:", thermometer.fahrenheit)

try:
    thermometer.celsius = -300
except ValueError as error:
    print("Setter rejection:", error)

try:
    thermometer.fahrenheit = 100
except AttributeError as error:
    print("Read-only Fahrenheit:", error)

print("from_fahrenheit:", Thermometer.from_fahrenheit(212))
print("Class freezing check:", Thermometer.is_freezing(-1))
print("Instance freezing check:", thermometer.is_freezing(-1))

lab = LabThermometer.from_fahrenheit(212)
print("Lab type:", type(lab))
print("Lab repr:", lab)

thermometer.celsius = 37
del thermometer.celsius
print("After deleter:", thermometer.celsius)


# REFLECTION
# Upgrade a plain attribute to a property when caller syntax can stay unchanged but
# assignment/read now needs validation, conversion, or computed derivation. Prefer an
# ordinary method instead when the operation has side effects or arguments and is not
# naturally an attribute value, such as recalibrating or resetting the instrument.
