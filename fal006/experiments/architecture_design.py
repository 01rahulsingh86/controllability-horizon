import json
import random

from pathlib import Path

from fal006.experiments.workload_pilot import (
    load_conditions,
    load_dataset
)


def build_conditions():

    conditions = []

    for condition in load_conditions():

        if condition["tier"] != "L3":
            continue

        load_dataset(condition)

        for architecture in (
            "full",
            "incremental"
        ):

            conditions.append({

                **condition,

                "architecture": architecture,

                "max_turns": 100,

                "pair_id": (
                    condition["task_id"]
                    + "-"
                    + condition["mode"]
                )
            })

    random.Random(57).shuffle(conditions)

    return conditions


def main():

    conditions = build_conditions()

    assert len(conditions) == 12

    output = Path(
        "results/fal006b_design_manifest.json"
    )

    output.write_text(
        json.dumps(conditions, indent=2)
    )

    for condition in conditions:

        print(
            condition["task_id"],
            "|", condition["mode"],
            "|", condition["architecture"],
            "| Budget:", condition["max_turns"]
        )

    print("\nPlanned episodes:", len(conditions))
    print("Matched pairs:", 6)
    print("Evidence:", output)
    print("No API requests made.")


if __name__ == "__main__":
    main()
