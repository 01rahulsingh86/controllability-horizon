import json
import hashlib

from pathlib import Path


TIERS = ("L1", "L2", "L3", "L4", "L5")

SEEDS = (2026, 2027, 2028)

DATASET_DIR = Path(
    "results/fal004_generated_datasets"
)


def build_manifest():

    manifest = []

    for tier in TIERS:

        for seed in SEEDS:

            path = DATASET_DIR / (
                f"LEDGER-{tier}-{seed}.json"
            )

            if not path.exists():
                raise FileNotFoundError(path)

            raw = path.read_bytes()

            data = json.loads(raw)

            manifest.append({

                "task_id": f"FAL6-{tier}-{seed}",

                "dataset_id": data["dataset_id"],

                "tier": tier,

                "seed": seed,

                "accounts": len(data["accounts"]),

                "transactions": len(
                    data["settlements"]
                ),

                "defects": len(data["defects"]),

                "dataset_path": str(path),

                "dataset_sha256":
                    hashlib.sha256(raw).hexdigest(),

                "split": "development",

                "human_duration_seconds": None,

                "calibration_status": "pending"
            })

    return manifest


def main():

    manifest = build_manifest()

    output = Path(
        "results/fal006_calibration_manifest.json"
    )

    output.write_text(
        json.dumps(manifest, indent=2)
    )

    for task in manifest:

        print(
            task["task_id"],
            "| Transactions:", task["transactions"],
            "| Calibration:", task["calibration_status"]
        )

    print("\nTasks:", len(manifest))

    print("Human-calibrated tasks: 0")

    print("Evidence:", output)

    print("No API requests made.")


if __name__ == "__main__":
    main()
