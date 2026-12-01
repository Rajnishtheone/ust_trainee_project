from dataclasses import dataclass, field
from typing import Any, Self

from .errors import RecordFormatError, ScoreRangeError, StorageError

PASS_MARK: int = 60


@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        cleaned_name = self.name.strip()
        if not cleaned_name:
            raise RecordFormatError("Trainee name cannot be empty.")
        self.name = cleaned_name

        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)

        if self.score >= 90:
            self.grade = "A"
        elif self.score >= 75:
            self.grade = "B"
        elif self.score >= PASS_MARK:
            self.grade = "C"
        else:
            self.grade = "F"

    @property
    def is_passing(self) -> bool:
        return self.score >= PASS_MARK

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "score": self.score,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        try:
            name = str(data["name"])
            score = int(data["score"])
            raw_tags = data.get("tags", [])
            if not isinstance(raw_tags, list):
                raise StorageError("Invalid 'tags' field in stored record; expected a list.")
            tags = [str(tag) for tag in raw_tags]
        except (KeyError, TypeError, ValueError) as exc:
            raise StorageError(f"Malformed stored trainee record: {data!r}") from exc

        return cls(name=name, score=score, tags=tags)
    