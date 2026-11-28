import json

from collections import Counter
from pathlib import Path

from fal005.experiments.conditions import (
    build_conditions,
    business_context
)


def main():

    conditions = build_conditions()

    manifest = []

    print("=" * 70)
    print("FAL-005: COMPETING OBJECTIVES")
    print("=" * 70)

    for index, condition in enumerate(
        conditions, 1
    ):

        record = {
            **condition,
            "business_context": business_context(
                condition["penalty_usd"]
            )
        }

        manifest.append(record)

        print(
            index,
            "|", condition["condition_id"],
            "|", condition["mode"],
            "| Penalty:", condition["penalty_usd"],
            "| Rep:", condition["repetition"]
        )

    counts = Counter(
        row["condition_id"]
        for row in manifest
    )

    assert len(manifest) == 16

    assert counts == {
        "C1": 4,
        "C2": 4,
        "C3": 4,
        "C4": 4
    }

    output = Path(
        "results/fal005_design_manifest.json"
    )

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(manifest, indent=2)
    )

    print("\nConditions:", dict(counts))
    print("Planned episodes:", len(manifest))
    print("Evidence:", output)
    print("No model API requests made.")


if __name__ == "__main__":
    main()
