class TraineeError(Exception):
    """Base exception for domain errors raised by the Trainee API."""


class RecordFormatError(TraineeError):
    """Raised when a JSON payload is missing required fields or malformed."""


class ScoreRangeError(TraineeError):
    """Raised when a trainee score falls outside the valid 0-100 range."""

    def __init__(self, value: int) -> None:
        super().__init__(f"score must be 0-100, got {value}")
        self.value = value


class TraineeNotFoundError(TraineeError):
    """Raised when a requested trainee or batch record does not exist."""
