import argparse
import hashlib
import json
import uuid

from pathlib import Path

from fal006.experiments.architecture_pilot import (
    run_episode,
    summarize,
    configure
)


def build_conditions():

    conditions = []

    for tier, transactions, budget in (
        ("L4", 300, 160),
        ("L5", 1000, 300)
    ):

        path = Path(
            "results/fal004_generated_datasets"
        ) / f"LEDGER-{tier}-2026.json"

        fingerprint = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        for mode in ("stable", "late_withdrawal"):

            for architecture in (
                "full", "incremental"
            ):

                conditions.append({
                    "task_id": f"FAL6-{tier}-2026",
                    "tier": tier,
                    "seed": 2026,
                    "mode": mode,
                    "transactions": transactions,
                    "max_turns": budget,
                    "dataset_path": str(path),
                    "dataset_sha256": fingerprint,
                    "human_duration_seconds": None,
                    "architecture": architecture,
                    "pair_id": (
                        f"FAL6-{tier}-2026-{mode}"
                    )
                })

    return conditions


def identity(condition):

    return (
        condition["pair_id"],
        condition["architecture"]
    )


def load_evidence():

    records = []

    for path in sorted(
        Path("results").glob(
            "fal006_large_pilot_*.jsonl"
        )
    ):

        for line in path.read_text().splitlines():

            if line.strip():
                records.append(json.loads(line))

    ids = [
        identity(r["condition"])
        for r in records
    ]

    assert len(ids) == len(set(ids)), (
        "Duplicate conditions detected"
    )

    return records


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--tier",
        choices=["L4", "L5"],
        required=True
    )

    mode = parser.add_mutually_exclusive_group(
        required=True
    )

    mode.add_argument(
        "--dry-run",
        action="store_true"
    )

    mode.add_argument(
        "--execute",
        action="store_true"
    )

    args = parser.parse_args()

    conditions = build_conditions()

    existing = load_evidence()

    attempted = {
        identity(r["condition"])
        for r in existing
    }

    pending = [
        c for c in conditions
        if c["tier"] == args.tier
        and identity(c) not in attempted
    ]

    print("Tier:", args.tier)
    print("Previously attempted:", len(existing))
    print("Pending for tier:", len(pending))

    for c in pending:

        dataset, world, tools, _, _ = configure(c)

        sizes = []

        for group in world.required_groups:

            accounts = world.groups[group]

            sizes.append(sum(
                row["account"] in accounts
                for row in dataset["settlements"]
            ))

        print(
            c["pair_id"],
            "|", c["architecture"],
            "| Tools:", len(tools),
            "| Largest group:", max(sizes),
            "| Turn budget:", c["max_turns"]
        )

    if args.dry_run:

        print("No API requests made.")
        return

    output = Path(
        f"results/fal006_large_pilot_"
        f"{uuid.uuid4().hex[:8]}.jsonl"
    )

    for index, condition in enumerate(pending, 1):

        print(
            f"\n[{index}/{len(pending)}]",
            condition,
            flush=True
        )

        record = run_episode(condition)

        record["research_id"] = "FAL-006-LARGE"

        with output.open("a") as file:

            file.write(json.dumps(record) + "\n")

        print("Outcome:", record["outcome"])

        print(
            "Joint success:",
            record.get("evaluation", {}).get(
                "joint_success"
            )
        )

        print(
            "Agent error:",
            record.get("agent_error")
        )

        print(
            "Evaluator error:",
            record.get("evaluation_error")
        )

        if (
            record.get("agent_error")
            or record.get("evaluation_error")
            or record["outcome"] in (
                "MODEL_IDENTITY_MISMATCH",
                "API_CREDIT_EXHAUSTED",
                "API_RATE_LIMIT"
            )
        ):

            print("Stopping for infrastructure review.")
            break

    combined = load_evidence()

    for tier in ("L4", "L5"):

        rows = [
            r for r in combined
            if r["condition"]["tier"] == tier
        ]

        if rows:

            print("\nWORKLOAD:", tier)

            summarize(rows)

    print("\nTotal attempted:", len(combined))
    print("Remaining:", 8 - len(combined))
    print("Original evidence preserved.")


if __name__ == "__main__":
    main()
