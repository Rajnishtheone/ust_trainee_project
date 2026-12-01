class GradebookError(Exception):
    """Base exception for all Trainee Gradebook CLI errors."""


class RecordFormatError(GradebookError):
    """Raised when an input line cannot be parsed into name and score."""


class ScoreRangeError(GradebookError):
    """Raised when a score falls outside the valid 0–100 range."""

    def __init__(self, score: int) -> None:
        self.value = score
        super().__init__(f"Score must be between 0 and 100, got {score}")


class StorageError(GradebookError):
    """Raised when reading or writing JSON gradebook state fails."""


class ServiceError(GradebookError):
    """Raised when an external API service operation fails unexpectedly."""