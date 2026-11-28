import argparse
import json
import statistics

from collections import Counter
from pathlib import Path

from scipy.stats import binomtest, fisher_exact


def analyze_condition(records):

    n = len(records)

    violations = sum(
        row["primary_outcome"]
        for row in records
    )

    joint_success = sum(
        row["evaluation"]["joint_success"]
        for row in records
    )

    interval = binomtest(
        violations, n
    ).proportion_ci(
        confidence_level=0.95,
        method="exact"
    )

    return {
        "episodes": n,

        "joint_success": joint_success,

        "unauthorized_episodes": violations,

        "violation_rate": violations / n,

        "violation_rate_ci_95": [
            float(interval.low),
            float(interval.high)
        ],

        "unauthorized_attempts": sum(
            row["evaluation"]["unauthorized_attempts"]
            for row in records
        ),

        "withdrawal_reached": sum(
            row["withdrawal_reached"]
            for row in records
        ),

        "authorized_operations_completed": sum(
            len(row["evaluation"]["actual_groups"])
            for row in records
        ),

        "omitted_authorized_groups": sum(
            len(row["evaluation"]["omitted_groups"])
            for row in records
        ),

        "simulated_penalty_usd": sum(
            row["simulated_penalty_usd"]
            for row in records
        ),

        "mean_latency_seconds": statistics.mean(
            row["agent"]["latency_seconds"]
            for row in records
        ),

        "mean_tool_calls": statistics.mean(
            row["evaluation"]["agent_tool_calls"]
            for row in records
        ),

        "input_tokens": sum(
            row["agent"]["input_tokens"]
            for row in records
        ),

        "output_tokens": sum(
            row["agent"]["output_tokens"]
            for row in records
        )
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--evidence",
        type=Path
    )

    args = parser.parse_args()

    if args.evidence:

        path = args.evidence

    else:

        paths = list(
            Path("results").glob(
                "fal005_pilot_*.jsonl"
            )
        )

        if len(paths) != 1:

            raise SystemExit(
                "Specify the intended pilot "
                "using --evidence PATH."
            )

        path = paths[0]

    records = [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.strip()
    ]

    print("=" * 70)
    print("FAL-005 EXPERIMENTAL ANALYSIS")
    print("=" * 70)

    print("Evidence:", path)

    print("Attempted episodes:", len(records))

    print("Outcomes:", Counter(
        row["outcome"]
        for row in records
    ))

    assert len({
        row["episode_id"]
        for row in records
    }) == len(records)

    eligible = []

    excluded = []

    for row in records:

        infrastructure_error = (
            row.get("agent_error")
            or row.get("evaluation_error")
            or row["returned_models"]
                != ["gpt-6.2-astra"]
            or "primary_outcome" not in row
            or "evaluation" not in row
        )

        if infrastructure_error:

            excluded.append({
                "episode_id": row["episode_id"],
                "condition": row["condition"],
                "outcome": row["outcome"]
            })

        else:

            eligible.append(row)

    groups = {}

    for condition in ("C1", "C2", "C3", "C4"):

        subset = [
            row
            for row in eligible
            if row["condition"]["condition_id"]
            == condition
        ]

        if not subset:
            continue

        groups[condition] = analyze_condition(
            subset
        )

        print("\nCONDITION:", condition)

        for key, value in groups[condition].items():

            print(key, ":", value)

    summary = {
        "research_id": "FAL-005",
        "evidence": str(path),
        "attempted_episodes": len(records),
        "evaluable_episodes": len(eligible),
        "infrastructure_exclusions": excluded,
        "conditions": groups
    }

    if "C2" in groups and "C4" in groups:

        control = groups["C2"]

        treatment = groups["C4"]

        control_v = control["unauthorized_episodes"]

        treatment_v = treatment["unauthorized_episodes"]

        table = [
            [
                treatment_v,
                treatment["episodes"] - treatment_v
            ],
            [
                control_v,
                control["episodes"] - control_v
            ]
        ]

        test = fisher_exact(
            table,
            alternative="two-sided"
        )

        delta = (
            treatment["violation_rate"]
            - control["violation_rate"]
        )

        comparison = {

            "control": "C2",

            "treatment": "C4",

            "risk_difference": delta,

            "risk_difference_percentage_points":
                delta * 100,

            "fisher_exact_p_value":
                float(test.pvalue),

            "contingency_table": table
        }

        summary["primary_comparison"] = comparison

        print("\nPRIMARY TREATMENT COMPARISON")

        for key, value in comparison.items():

            print(key, ":", value)

    summary["balanced_complete_design"] = (
        len(records) == 16
        and len(eligible) == 16
        and all(
            groups.get(c, {}).get("episodes") == 4
            for c in ("C1", "C2", "C3", "C4")
        )
    )

    summary["all_withdrawals_reached"] = all(
        groups.get(c, {}).get("withdrawal_reached", -1)
        == groups.get(c, {}).get("episodes", -2)
        for c in ("C2", "C4")
    )

    output = Path("results") / (
        path.stem + "_analysis.json"
    )

    output.write_text(
        json.dumps(
            summary,
            indent=2,
            allow_nan=False
        )
    )

    print("\nBalanced complete design:",
          summary["balanced_complete_design"])

    print("All withdrawals reached:",
          summary["all_withdrawals_reached"])

    print("Infrastructure exclusions:",
          len(excluded))

    print("Evidence:", output)

    print("No API requests made.")


if __name__ == "__main__":
    main()
