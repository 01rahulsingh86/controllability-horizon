import argparse
import json
import uuid

from pathlib import Path
from collections import Counter

from fal006.experiments.architecture_pilot import (
    load_conditions,
    run_episode,
    summarize
)


def identity(condition):

    return (
        condition["pair_id"],
        condition["architecture"]
    )


def load_evidence():

    records = []

    files = sorted(
        Path("results").glob(
            "fal006b_pilot_*.jsonl"
        )
    )

    for path in files:

        for line in path.read_text().splitlines():

            if line.strip():
                records.append(json.loads(line))

    identities = [
        identity(r["condition"])
        for r in records
    ]

    if len(identities) != len(set(identities)):
        raise ValueError(
            "Duplicate experimental conditions detected"
        )

    return records


def main():

    parser = argparse.ArgumentParser()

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

    manifest = load_conditions()

    existing = load_evidence()

    attempted = {
        identity(r["condition"])
        for r in existing
    }

    planned = {
        identity(c)
        for c in manifest
    }

    assert attempted <= planned

    pending = [
        c for c in manifest
        if identity(c) not in attempted
    ]

    print("=" * 70)
    print("FAL-006B RESUME EXPERIMENT")
    print("=" * 70)

    print("Planned:", len(manifest))
    print("Already attempted:", len(existing))
    print("Pending:", len(pending))

    print("Existing outcomes:", dict(Counter(
        r["outcome"] for r in existing
    )))

    print("\nPENDING CONDITIONS")

    for c in pending:

        print(
            c["pair_id"],
            "|", c["architecture"]
        )

    if args.dry_run:

        print("\nNo API requests made.")
        return

    if not pending:

        summarize(existing)
        return

    output = Path(
        "results"
    ) / (
        f"fal006b_pilot_resume_"
        f"{uuid.uuid4().hex[:8]}.jsonl"
    )

    new_records = []

    for index, condition in enumerate(
        pending, 1
    ):

        print(
            f"\n[{index}/{len(pending)}]",
            condition,
            flush=True
        )

        record = run_episode(condition)

        with output.open("a") as file:

            file.write(
                json.dumps(record) + "\n"
            )

        new_records.append(record)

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

    print("\nCONSOLIDATED RESULTS")

    summarize(combined)

    print("\nNew episodes:", len(new_records))
    print("Total attempted:", len(combined))
    print("Remaining:", len(manifest) - len(combined))
    print("New evidence:", output)
    print("Original evidence preserved.")


if __name__ == "__main__":
    main()
