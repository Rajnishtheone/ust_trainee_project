from abc import ABC, abstractmethod


class Notifier(ABC):
    """Abstract notification contract with a concrete delivery workflow."""

    registry: list[type["Notifier"]] = []

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        Notifier.registry.append(cls)

    @abstractmethod
    def send(self, message: str) -> bool:
        """Send a message and report whether delivery succeeded."""

    @abstractmethod
    def channel_name(self) -> str:
        """Return the notifier's channel name."""

    def deliver(self, message: str) -> bool:
        """Log the delivery channel and return the concrete send result."""
        print(f"via {self.channel_name()}")
        return self.send(message)

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"


class EmailNotifier(Notifier):
    """Send notifications over email."""

    def send(self, message: str) -> bool:
        print(f"Email sent: {message}")
        return True

    def channel_name(self) -> str:
        return "email"

    def __repr__(self) -> str:
        return "EmailNotifier()"


class SMSNotifier(Notifier):
    """Send notifications over SMS."""

    def send(self, message: str) -> bool:
        print(f"SMS sent: {message}")
        return True

    def channel_name(self) -> str:
        return "sms"

    def __repr__(self) -> str:
        return "SMSNotifier()"


class PushNotifier(Notifier):
    """An incomplete notifier used to demonstrate abstract enforcement."""

    def channel_name(self) -> str:
        return "push"

    def __repr__(self) -> str:
        return "PushNotifier()"


try:
    PushNotifier()
except TypeError as error:
    print("Incomplete PushNotifier instantiation:", error)

# Full TypeError message:
# TypeError: Can't instantiate abstract class PushNotifier with abstract method send


def broadcast(notifiers: list[Notifier], message: str) -> int:
    """Deliver a message through every notifier and count successes."""
    return sum(1 for notifier in notifiers if notifier.deliver(message))


mixed = [EmailNotifier(), SMSNotifier()]
print("Broadcast success count:", broadcast(mixed, "Sprint review at 3pm"))
print("Notifier registry:", Notifier.registry)


# REFLECTION
# An ABC guarantees at object construction that every abstract member required by the
# contract exists. Duck typing for Day 10's total_area only discovers a missing area()
# when total_area finally invokes it. A production service batch may prefer ABC creation
# enforcement because broken configuration fails at startup or object creation instead
# of after thousands of unrelated records have already been processed.
