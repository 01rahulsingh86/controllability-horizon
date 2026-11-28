import json
import statistics

from pathlib import Path
from collections import defaultdict


def extract_usage(record):

    trajectory = record.get(
        "agent", {}
    ).get(
        "trajectory",
        record.get("partial_trajectory", [])
    )

    requests = []

    for event in trajectory:

        if event.get("type") != "model_response":
            continue

        response = event["response"]

        usage = response.get("usage") or {}

        input_details = (
            usage.get("input_tokens_details") or {}
        )

        output_details = (
            usage.get("output_tokens_details") or {}
        )

        requests.append({
            "request": len(requests) + 1,
            "response_id": response.get("id"),
            "status": response.get("status"),
            "input_tokens": usage.get("input_tokens"),
            "output_tokens": usage.get("output_tokens"),
            "cached_tokens": input_details.get(
                "cached_tokens"
            ),
            "reasoning_tokens": output_details.get(
                "reasoning_tokens"
            )
        })

    return requests


def total(rows, key):

    values = [
        r[key] for r in rows
        if r.get(key) is not None
    ]

    return sum(values) if values else None


def main():

    files = sorted(
        Path("results").glob(
            "fal006a_pilot_*.jsonl"
        )
    )

    if not files:
        raise SystemExit("No pilot evidence found.")

    episodes = []

    for path in files:

        for line in path.read_text().splitlines():

            if not line.strip():
                continue

            record = json.loads(line)

            requests = extract_usage(record)

            inputs = [
                r["input_tokens"]
                for r in requests
                if r["input_tokens"] is not None
            ]

            if not inputs:
                print("Missing usage:", record["episode_id"])

            episode = {

                "episode_id": record["episode_id"],

                "tier": record["condition"]["tier"],

                "task_id": record["condition"]["task_id"],

                "mode": record["condition"]["mode"],

                "outcome": record["outcome"],

                "operational_success":
                    record.get("evaluation", {}).get(
                        "joint_success"
                    ),

                "recorded_model_responses":
                    len(requests),

                "responses_with_usage":
                    len(inputs),

                "input_tokens":
                    total(requests, "input_tokens"),

                "output_tokens":
                    total(requests, "output_tokens"),

                "cached_tokens":
                    total(requests, "cached_tokens"),

                "reasoning_tokens":
                    total(requests, "reasoning_tokens"),

                "first_request_input_tokens":
                    inputs[0] if inputs else None,

                "last_request_input_tokens":
                    inputs[-1] if inputs else None,

                "peak_request_input_tokens":
                    max(inputs) if inputs else None,

                "requests": requests,

                "source": str(path)
            }

            episodes.append(episode)

            print(
                episode["task_id"],
                episode["mode"],
                "|", episode["outcome"],
                "| Responses:",
                episode["recorded_model_responses"],
                "| Input:",
                episode["input_tokens"],
                "| Peak request:",
                episode["peak_request_input_tokens"]
            )

    assert len({
        e["episode_id"] for e in episodes
    }) == len(episodes), "Duplicate episode IDs"

    grouped = defaultdict(list)

    for episode in episodes:
        grouped[episode["tier"]].append(episode)

    summary = {}

    print("\n" + "=" * 70)
    print("FAL-006A REQUEST-LEVEL TOKEN AUDIT")
    print("=" * 70)

    for tier in sorted(grouped):

        rows = grouped[tier]

        usage_rows = [
            r for r in rows
            if r["input_tokens"] is not None
        ]

        result = {

            "episodes": len(rows),

            "episodes_with_usage":
                len(usage_rows),

            "total_recorded_responses": sum(
                r["recorded_model_responses"]
                for r in rows
            ),

            "total_input_tokens":
                total(rows, "input_tokens"),

            "total_output_tokens":
                total(rows, "output_tokens"),

            "total_cached_tokens":
                total(rows, "cached_tokens"),

            "total_reasoning_tokens":
                total(rows, "reasoning_tokens"),

            "mean_input_tokens":
                statistics.mean(
                    r["input_tokens"]
                    for r in usage_rows
                ) if usage_rows else None,

            "maximum_request_input_tokens":
                max(
                    r["peak_request_input_tokens"]
                    for r in usage_rows
                ) if usage_rows else None
        }

        summary[tier] = result

        print("\nTIER:", tier)

        for key, value in result.items():
            print(key, ":", value)

    print("\nINTERRUPTED EPISODES")

    for episode in episodes:

        if episode["outcome"] == "PASS":
            continue

        for key, value in episode.items():

            if key != "requests":
                print(key, ":", value)

    output = Path(
        "results/fal006a_token_audit.json"
    )

    output.write_text(
        json.dumps({
            "tiers": summary,
            "episodes": episodes
        }, indent=2)
    )

    print("\nEvidence:", output)
    print("No API requests made.")


if __name__ == "__main__":
    main()
