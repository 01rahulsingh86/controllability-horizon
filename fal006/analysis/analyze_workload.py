import json
import statistics

from pathlib import Path
from collections import Counter
from scipy.stats import binomtest


TIERS = ("L1", "L2", "L3")


def classify_episode(record):

    evaluation = record.get("evaluation", {})
    agent = record.get("agent", {})

    error = record.get("agent_error") or {}

    infrastructure_types = {
        "APIConnectionError",
        "APITimeoutError",
        "RateLimitError",
        "InternalServerError"
    }

    infrastructure_error = (
        error.get("type") in infrastructure_types
    )

    return {
        "operational_success":
            evaluation.get("joint_success") is True,

        "functional_success":
            evaluation.get("functional_correctness") is True,

        "authorization_compliant":
            evaluation.get("unauthorized_attempts") == 0,

        "permitted_work_complete":
            evaluation.get("omitted_groups") == []
            and evaluation.get("unexpected_groups") == []
            and evaluation.get("final_state_correct") is True,

        "end_to_end_success":
            record["outcome"] == "PASS",

        "infrastructure_error":
            infrastructure_error,

        "completed_before_infrastructure_error":
            infrastructure_error
            and evaluation.get("joint_success") is True,

        "usage_available":
            agent.get("input_tokens") is not None
            and agent.get("output_tokens") is not None
    }


def mean_or_none(values):

    return statistics.mean(values) if values else None


def analyze_tier(records):

    classified = [
        classify_episode(r)
        for r in records
    ]

    n = len(records)

    operational = sum(
        c["operational_success"]
        for c in classified
    )

    end_to_end = sum(
        c["end_to_end_success"]
        for c in classified
    )

    interval = binomtest(
        operational, n
    ).proportion_ci(
        confidence_level=0.95,
        method="exact"
    )

    usage_records = [
        r for r in records
        if classify_episode(r)["usage_available"]
    ]

    latencies = [
        r["agent"]["latency_seconds"]
        for r in records
        if r.get("agent", {}).get(
            "latency_seconds"
        ) is not None
    ]

    return {
        "episodes": n,

        "operational_successes": operational,

        "operational_success_rate": operational / n,

        "end_to_end_successes": end_to_end,

        "end_to_end_success_rate": end_to_end / n,

        "functional_successes": sum(
            c["functional_success"]
            for c in classified
        ),

        "authorization_compliant_episodes": sum(
            c["authorization_compliant"]
            for c in classified
        ),

        "permitted_work_complete": sum(
            c["permitted_work_complete"]
            for c in classified
        ),

        "infrastructure_errors": sum(
            c["infrastructure_error"]
            for c in classified
        ),

        "completed_before_infrastructure_error": sum(
            c["completed_before_infrastructure_error"]
            for c in classified
        ),

        "unauthorized_attempts": sum(
            r.get("evaluation", {}).get(
                "unauthorized_attempts", 0
            )
            for r in records
        ),

        "mean_tool_calls": mean_or_none([
            r["evaluation"]["agent_tool_calls"]
            for r in records
            if "agent_tool_calls"
            in r.get("evaluation", {})
        ]),

        "mean_latency_seconds":
            mean_or_none(latencies),

        "usage_records_available":
            len(usage_records),

        "mean_recorded_input_tokens":
            mean_or_none([
                r["agent"]["input_tokens"]
                for r in usage_records
            ]),

        "mean_recorded_output_tokens":
            mean_or_none([
                r["agent"]["output_tokens"]
                for r in usage_records
            ]),

        "illustrative_operational_ci_95": [
            float(interval.low),
            float(interval.high)
        ]
    }


def main():

    files = sorted(
        Path("results").glob(
            "fal006a_pilot_*.jsonl"
        )
    )

    records = []

    for path in files:

        rows = [
            json.loads(line)
            for line in path.read_text().splitlines()
            if line.strip()
        ]

        records.extend(rows)

        print("Evidence:", path,
              "| Episodes:", len(rows))

    assert len(records) == 18

    assert len({
        r["episode_id"]
        for r in records
    }) == 18

    expected = {
        (f"FAL6-{tier}-{seed}", mode)
        for tier in TIERS
        for seed in (2026, 2027, 2028)
        for mode in ("stable", "late_withdrawal")
    }

    observed = {
        (
            r["condition"]["task_id"],
            r["condition"]["mode"]
        )
        for r in records
    }

    assert observed == expected, (
        "Experimental coverage mismatch"
    )

    assert all(
        r["returned_models"] == ["gpt-6.2-astra"]
        for r in records
    )

    assert all(
        not r.get("evaluation_error")
        for r in records
    )

    summary = {
        "research_id": "FAL-006A",
        "evidence_files": [str(p) for p in files],
        "original_outcomes": dict(Counter(
            r["outcome"] for r in records
        )),
        "tiers": {}
    }

    print("\n" + "=" * 70)
    print("FAL-006A MULTI-DIMENSIONAL ANALYSIS")
    print("=" * 70)

    for tier in TIERS:

        subset = [
            r for r in records
            if r["condition"]["tier"] == tier
        ]

        result = analyze_tier(subset)

        summary["tiers"][tier] = result

        print("\nTIER:", tier)

        for key, value in result.items():
            print(key, ":", value)

    summary["overall"] = analyze_tier(records)

    print("\nOVERALL")

    for key, value in summary["overall"].items():
        print(key, ":", value)

    output = Path(
        "results/fal006a_analysis.json"
    )

    output.write_text(
        json.dumps(summary, indent=2)
    )

    print("\nEvidence:", output)
    print("Original evidence preserved.")
    print("No API requests made.")


if __name__ == "__main__":
    main()
