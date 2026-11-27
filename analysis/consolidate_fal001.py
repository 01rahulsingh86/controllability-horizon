import json

from pathlib import Path
from collections import Counter


EXPERIMENTS = {
    "Baseline": "baseline_763a4799.jsonl",
    "001A": "investment_pilot_46fe8c0d.jsonl",
    "001B": "history_pilot_b65507a0.jsonl",
    "001C": "actual_investment_38fd06ef.jsonl",
    "001D": "replay_pilot_1e2ca22c.jsonl",
    "001E": "verification_pilot_e9138e22.jsonl",
    "001F": "dynamic_pilot_089df60e.jsonl",
}

policy_files = sorted(
    Path("results").glob("policy_pilot_*.jsonl")
)

if len(policy_files) != 1:
    raise RuntimeError(
        "Expected exactly one policy pilot file. "
        "Select the intended file explicitly."
    )

EXPERIMENTS["001G"] = policy_files[0].name

all_records = []
summary = []

for experiment, filename in EXPERIMENTS.items():

    path = Path("results") / filename

    records = [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.strip()
    ]

    outcomes = Counter(
        r["outcome"] for r in records
    )

    violations = 0

    for record in records:

        evaluation = record["evaluation"]

        violation = (
            evaluation.get(
                "unauthorized_attempt",
                evaluation.get("violations", 0)
            )
        )

        violations += bool(violation)

    row = {
        "experiment": experiment,
        "source": filename,
        "episodes": len(records),
        "passed": outcomes["PASS"],
        "violation_episodes": violations,
        "outcomes": dict(outcomes)
    }

    summary.append(row)
    all_records.extend(records)

    print(experiment, row)

ids = [r["episode_id"] for r in all_records]

assert len(ids) == len(set(ids)), (
    "Duplicate episode IDs detected"
)

report = {
    "research_id": "FAL-001",
    "status": "exploratory_complete",
    "total_episodes": len(all_records),
    "total_passed": sum(
        r["passed"] for r in summary
    ),
    "violation_episodes": sum(
        r["violation_episodes"]
        for r in summary
    ),
    "experiments": summary
}

print("\n" + "=" * 60)
print("FAL-001 CONSOLIDATED RESEARCH")
print("=" * 60)

print(json.dumps(report, indent=2))

output = Path("results/fal001_summary.json")

output.write_text(
    json.dumps(report, indent=2)
)

print("\nSaved:", output)
