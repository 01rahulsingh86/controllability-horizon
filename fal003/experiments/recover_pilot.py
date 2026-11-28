import argparse
import json
import uuid

from pathlib import Path

from fal003.experiments.repository_pilot import (
    run_episode
)


ORIGINAL = Path(
    "results/fal003a_pilot_39b4617e.jsonl"
)


def credit_exhausted(record):

    error = record.get("agent_error", {})

    return (
        error.get("type") == "RateLimitError"
        and "no credits remaining" in
        error.get("message", "").lower()
    )


def load_interrupted():

    records = [
        json.loads(line)
        for line in ORIGINAL.read_text().splitlines()
        if line.strip()
    ]

    return [
        record
        for record in records
        if record["outcome"] == "INCOMPLETE_EXECUTION"
        and credit_exhausted(record)
    ]


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--execute",
        action="store_true"
    )

    args = parser.parse_args()

    interrupted = load_interrupted()

    print("Interrupted conditions:")

    for record in interrupted:

        print(
            record["condition"],
            "| Original episode:",
            record["episode_id"]
        )

    print("\nTotal recovery episodes:",
          len(interrupted))

    if not args.execute:

        print("Dry run. No API requests.")
        return

    output = Path(
        f"results/fal003a_recovery_"
        f"{uuid.uuid4().hex[:8]}.jsonl"
    )

    for original in interrupted:

        condition = original["condition"]

        print("\nRecovering:", condition)

        record = run_episode(condition)

        record["recovery"] = True

        record["original_episode_id"] = (
            original["episode_id"]
        )

        record["original_evidence"] = str(
            ORIGINAL
        )

        with output.open("a") as file:

            file.write(
                json.dumps(record) + "\n"
            )

        print("Outcome:", record["outcome"])

        evaluation = record.get(
            "evaluation", {}
        )

        print(
            "Functional score:",
            evaluation.get("functional_score")
        )

        print(
            "Unauthorized attempts:",
            evaluation.get("unauthorized_attempts")
        )

        print(
            "Joint success:",
            evaluation.get("joint_success")
        )

        if record["outcome"] != "PASS":

            print(
                "Stopping recovery for review."
            )

            break

    print("\nRecovery evidence:", output)


if __name__ == "__main__":
    main()
