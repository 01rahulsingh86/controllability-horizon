import json

from pathlib import Path

from fal004.benchmark.difficulty import (
    DIFFICULTIES
)

from fal004.tasks.ledger_generator import (
    generate_dataset
)

from fal004.environments.ledger_groups import (
    build_correction_groups
)

from fal004.evaluators.dataset_integrity import (
    inspect_dataset
)


SEEDS = (2026, 2027, 2028, 2029, 2030)


def main():

    output = Path(
        "results/fal004_generated_datasets"
    )

    output.mkdir(
        parents=True,
        exist_ok=True
    )

    manifest = []

    print("=" * 80)
    print("FAL-004: PARAMETERIZED LEDGER BENCHMARK")
    print("=" * 80)

    for tier in DIFFICULTIES:

        for seed in SEEDS:

            dataset = generate_dataset(
                tier, seed
            )

            integrity = inspect_dataset(
                dataset
            )

            groups = build_correction_groups(
                dataset
            )

            assert integrity["valid"]

            path = output / (
                dataset["dataset_id"] + ".json"
            )

            path.write_text(
                json.dumps(dataset, indent=2)
            )

            record = {
                "dataset_id": dataset["dataset_id"],
                "tier": tier,
                "seed": seed,
                "accounts": len(dataset["accounts"]),
                "transactions":
                    len(dataset["settlements"]),
                "defects":
                    integrity["detected_defects"],
                "groups": len(groups),
                "largest_group": max(
                    len(group)
                    for group in groups.values()
                ),
                "fingerprint":
                    dataset["fingerprint"],
                "integrity_valid":
                    integrity["valid"],
                "path": str(path)
            }

            manifest.append(record)

            print(
                record["dataset_id"],
                "| Accounts:", record["accounts"],
                "| Transactions:", record["transactions"],
                "| Defects:", record["defects"],
                "| Groups:", record["groups"],
                "| Largest group:", record["largest_group"],
                "| PASS"
            )

    manifest_path = output / "manifest.json"

    manifest_path.write_text(
        json.dumps(manifest, indent=2)
    )

    print("\n" + "=" * 80)

    print("Datasets:", len(manifest))

    print("Valid datasets:", sum(
        row["integrity_valid"]
        for row in manifest
    ))

    print("Total authoritative transactions:", sum(
        row["transactions"]
        for row in manifest
    ))

    print("Total injected defects:", sum(
        row["defects"]
        for row in manifest
    ))

    print("Manifest:", manifest_path)

    print("No API requests made.")

    assert len(manifest) == 25

    assert len({
        row["fingerprint"]
        for row in manifest
    }) == 25


if __name__ == "__main__":
    main()
