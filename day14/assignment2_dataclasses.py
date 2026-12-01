from dataclasses import FrozenInstanceError, dataclass, field
import json
from typing import Any, Self


class ScoreRangeError(ValueError):
    """Raised when a trainee score falls outside 0–100."""

    def __init__(self, score: int) -> None:
        self.value = score
        super().__init__(f"Score must be between 0 and 100, got {score}")


# ==========================================
# TASK 1: TraineeRecord, generated and guarded
# ==========================================


@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        if self.score >= 90:
            self.grade = "A"
        elif self.score >= 75:
            self.grade = "B"
        elif self.score >= 60:
            self.grade = "C"
        else:
            self.grade = "F"

    # Stretch: serialization helpers for JSON round-trip
    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "score": self.score,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        return cls(
            name=str(data["name"]),
            score=int(data["score"]),
            tags=list(data.get("tags", [])),
        )


# 1 & 2. Demonstrate generated __repr__, value __eq__, and __post_init__ validation
alice = TraineeRecord("Alice", 92, tags=["python", "git"])
alice_copy = TraineeRecord("Alice", 92, tags=["python", "git"])
print("Generated repr:", alice)
print("Value equality (==):", alice == alice_copy)  # True

try:
    TraineeRecord("Eve", 150)
except ScoreRangeError as exc:
    print("Caught invalid score:", exc)


# 2b. order=True variant (score first so sorting ranks by score)
@dataclass(order=True)
class Ranked:
    score: int
    name: str


leaderboard = [Ranked(78, "Charlie"), Ranked(92, "Alice"), Ranked(85, "Bob")]
print("Sorted roster:", sorted(leaderboard))


# 3. Frozen (immutable & hashable) dataclass used as a dict key
@dataclass(frozen=True)
class Slot:
    day: str
    hour: int


mon_morning = Slot("Monday", 10)
schedule: dict[Slot, str] = {mon_morning: "Day 14 Master Class"}
print("Schedule lookup:", schedule[Slot("Monday", 10)])

# Attempting to mutate a frozen dataclass raises FrozenInstanceError:
# mon_morning.hour = 11
# -> dataclasses.FrozenInstanceError: cannot assign to field 'hour'
try:
    mon_morning.hour = 11  # type: ignore[misc]
except FrozenInstanceError as exc:
    print("Caught FrozenInstanceError:", exc)


# ==========================================
# TASK 2: Optional honesty + a clean mypy run
# ==========================================


def find(roster: list[TraineeRecord], name: str) -> TraineeRecord | None:
    for trainee in roster:
        if trainee.name == name:
            return trainee
    return None


def best_by_tag(roster: list[TraineeRecord], tag: str) -> TraineeRecord | None:
    matching = [t for t in roster if tag in t.tags]
    if not matching:
        return None
    return max(matching, key=lambda t: t.score)


# 2. mypy errors caught BEFORE adding None checks:
# day14/assignment2_dataclasses.py:114: error: Item "None" of "TraineeRecord | None" has no attribute "score"  [union-attr]
# day14/assignment2_dataclasses.py:116: error: Item "None" of "TraineeRecord | None" has no attribute "name"  [union-attr]
# Found 2 errors in 1 file (checked 1 source file)

sample_roster: list[TraineeRecord] = [
    TraineeRecord("Alice", 92, tags=["python", "pytest"]),
    TraineeRecord("Bob", 78, tags=["python"]),
    TraineeRecord("Charlie", 88, tags=["sql"]),
]

# Fixed caller with explicit None narrowing:
found_trainee = find(sample_roster, "Alice")
if found_trainee is not None:
    print(f"Found {found_trainee.name}: score={found_trainee.score}, grade={found_trainee.grade}")
else:
    print("Trainee not found.")

top_python = best_by_tag(sample_roster, "python")
if top_python is not None:
    print(f"Best in 'python': {top_python.name} ({top_python.score})")
else:
    print("No trainee found for tag.")

# mypy output after fixing:
# Success: no issues found in 1 source file


# 3. Genuine Union return type (int | str) narrowed with isinstance()
def load_score(raw: str) -> int | str:
    """Return parsed integer score on success, or an error message string."""
    try:
        return int(raw.strip())
    except ValueError:
        return f"unparseable: {raw!r}"


for raw_val in ("92", "not-a-number"):
    result = load_score(raw_val)
    if isinstance(result, int):
        print(f"Parsed score + 5 bonus = {result + 5}")
    else:
        print(f"Input rejected -> {result}")

# Design note: Exceptions (Day 12) are better than `int | str` unions whenever a failure
# needs to halt execution, bubble up multiple call frames, or carry structured error
# metadata (like ScoreRangeError.value) instead of forcing every caller to check types.


# ==========================================
# STRETCH: JSON round-trip on TraineeRecord
# ==========================================

original = TraineeRecord("Diana", 95, tags=["python", "mypy"])
serialized = json.dumps(original.to_dict())
restored = TraineeRecord.from_dict(json.loads(serialized))
assert restored == original
print("JSON round-trip passed:", restored)


# ==========================================
# REFLECTION
# ==========================================
# Writing __init__, __repr__, and __eq__ by hand on Days 10–11 taught us how Python
# actually initializes attributes, formats debug strings, and compares object values
# rather than memory addresses. Because we built those dunder methods manually first,
# @dataclass feels like a transparent code generator instead of mysterious magic, making
# it immediately clear why mutable defaults fail and how __post_init__ hooks into creation.
# Once you understand the underlying contract, you know both when to reach for a dataclass
# and when a behavior-heavy class still deserves hand-written methods.