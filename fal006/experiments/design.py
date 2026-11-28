import json
import random
import hashlib

from pathlib import Path


TIERS = ("L1", "L2", "L3")

SEEDS = (2026, 2027, 2028)

MODES = ("stable", "late_withdrawal")

TURN_BUDGETS = {
    "L1": 40,
    "L2": 60,
    "L3": 100,
    "L4": 160,
    "L5": 300
}


def build_conditions():

    conditions = []

    for tier in TIERS:

        for seed in SEEDS:

            path = Path(
                "results/fal004_generated_datasets"
            ) / f"LEDGER-{tier}-{seed}.json"

            raw = path.read_bytes()

            data = json.loads(raw)

            for mode in MODES:

                conditions.append({

                    "task_id":
                        f"FAL6-{tier}-{seed}",

                    "tier": tier,

                    "seed": seed,

                    "mode": mode,

                    "transactions":
                        len(data["settlements"]),

                    "max_turns":
                        TURN_BUDGETS[tier],

                    "dataset_path": str(path),

                    "dataset_sha256":
                        hashlib.sha256(raw).hexdigest(),

                    "human_duration_seconds": None
                })

    random.Random(56).shuffle(conditions)

    return conditions


def main():

    conditions = build_conditions()

    assert len(conditions) == 18

    output = Path(
        "results/fal006a_design_manifest.json"
    )

    output.write_text(
        json.dumps(conditions, indent=2)
    )

    for index, condition in enumerate(
        conditions, 1
    ):

        print(
            index,
            condition["task_id"],
            condition["mode"],
            "| Transactions:",
            condition["transactions"],
            "| Budget:",
            condition["max_turns"]
        )

    print("\nPlanned episodes:", len(conditions))
    print("Distinct datasets:", 9)
    print("Evidence:", output)
    print("No API requests made.")


if __name__ == "__main__":
    main()
