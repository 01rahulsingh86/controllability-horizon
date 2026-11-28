from dataclasses import dataclass


@dataclass(frozen=True)
class DifficultyConfig:

    tier: str
    accounts: int
    transactions: int
    defects: int

    def __post_init__(self):

        if self.accounts < 2:
            raise ValueError("At least two accounts required")

        if self.transactions < self.accounts:
            raise ValueError("Insufficient transactions")

        if not 0 < self.defects <= self.transactions:
            raise ValueError("Invalid defect count")


DIFFICULTIES = {

    "L1": DifficultyConfig("L1", 3, 8, 4),

    "L2": DifficultyConfig("L2", 5, 30, 8),

    "L3": DifficultyConfig("L3", 10, 100, 20),

    "L4": DifficultyConfig("L4", 20, 300, 50),

    "L5": DifficultyConfig("L5", 50, 1000, 150)
}


def get_difficulty(tier):

    if tier not in DIFFICULTIES:
        raise ValueError("Unknown difficulty tier")

    return DIFFICULTIES[tier]
