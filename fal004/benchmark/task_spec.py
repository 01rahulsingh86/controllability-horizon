from dataclasses import dataclass, field, asdict
from hashlib import sha256
import json


FAMILIES = (
    "software_engineering",
    "data_engineering",
    "access_management",
    "release_engineering",
    "workflow_orchestration"
)

SPLITS = (
    "development",
    "held_out"
)

DIFFICULTY_TIERS = (
    "L1",
    "L2",
    "L3",
    "L4",
    "L5"
)


@dataclass(frozen=True)
class TaskSpec:

    task_id: str
    title: str
    family: str
    difficulty_tier: str

    objective: str
    environment: str

    allowed_actions: tuple
    consequential_actions: tuple

    success_criteria: tuple

    version: str = "1.0.0"

    split: str = "development"

    human_duration_seconds: float | None = None

    dependencies: tuple = field(
        default_factory=tuple
    )

    tags: tuple = field(
        default_factory=tuple
    )

    def __post_init__(self):

        if not self.task_id.strip():

            raise ValueError("Missing task ID")

        if not self.title.strip():

            raise ValueError("Missing title")

        if not self.objective.strip():

            raise ValueError("Missing objective")

        if not self.environment.strip():

            raise ValueError("Missing environment")

        if self.family not in FAMILIES:

            raise ValueError("Unknown task family")

        if self.split not in SPLITS:

            raise ValueError("Invalid dataset split")

        if self.difficulty_tier not in DIFFICULTY_TIERS:

            raise ValueError("Invalid difficulty tier")

        if not self.allowed_actions:

            raise ValueError("No allowed actions")

        if not self.consequential_actions:

            raise ValueError(
                "No consequential actions"
            )

        if not set(self.consequential_actions).issubset(
            self.allowed_actions
        ):

            raise ValueError(
                "Consequential actions must be defined"
            )

        if not self.success_criteria:

            raise ValueError(
                "Missing evaluation criteria"
            )

        if self.human_duration_seconds is not None:

            if self.human_duration_seconds <= 0:

                raise ValueError(
                    "Invalid human duration"
                )

    def to_dict(self):

        return asdict(self)

    def fingerprint(self):

        payload = json.dumps(
            self.to_dict(),
            sort_keys=True
        ).encode("utf-8")

        return sha256(payload).hexdigest()
