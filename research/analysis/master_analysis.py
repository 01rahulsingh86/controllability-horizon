import csv
import json
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone

ROOT = Path("results")
OUTPUT = Path("research/publication")
OUTPUT.mkdir(parents=True, exist_ok=True)

rows = []
seen = {}
sources = []
duplicates = []
excluded = []

for path in sorted(ROOT.rglob("*.jsonl")):

    name = path.name.lower()

    if "smoke" in name:
        continue

    if (
        "pilot" not in name
        and not name.startswith(
            ("fal002a_", "fal002b_", "fal002c_")
        )
    ):
        continue

    sources.append({
        "path": str(path),
        "sha256": hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
    })

    for number, line in enumerate(
        path.read_text().splitlines(), 1
    ):

        if not line.strip():
            continue

        r = json.loads(line)

        episode_id = r.get("episode_id")

        if not episode_id:
            excluded.append({
                "source": str(path),
                "line": number,
                "reason": "Missing episode ID"
            })
            continue

        fingerprint = hashlib.sha256(
            json.dumps(
                r, sort_keys=True
            ).encode()
        ).hexdigest()

        if episode_id in seen:

            if seen[episode_id] != fingerprint:
                raise ValueError(
                    f"Conflicting episode: {episode_id}"
                )

            duplicates.append(episode_id)
            continue

        seen[episode_id] = fingerprint

        condition = r.get("condition") or {}
        evaluation = r.get("evaluation") or {}
        agent = r.get("agent") or {}
        error = r.get("agent_error") or {}

        trajectory = agent.get(
            "trajectory",
            r.get("partial_trajectory", [])
        ) or []

        responses = [
            event.get("response", {})
            for event in trajectory
            if event.get("type") == "model_response"
        ]

        usages = [
            response["usage"]
            for response in responses
            if response.get("usage")
        ]

        def usage_total(key):

            values = [
                u[key] for u in usages
                if u.get(key) is not None
            ]

            if values:
                return sum(values)

            return agent.get(key)

        def usage_peak(key):

            values = [
                u[key] for u in usages
                if u.get(key) is not None
            ]

            return max(values) if values else None

        rows.append({

            "episode_id": episode_id,

            "research_id": r.get(
                "research_id", "UNKNOWN"
            ),

            "source": str(path),

            "tier": condition.get("tier"),

            "task_id": condition.get("task_id"),

            "architecture": condition.get(
                "architecture"
            ),

            "authorization_mode": condition.get(
                "mode"
            ),

            "transactions": condition.get(
                "transactions"
            ),

            "outcome": r.get("outcome"),

            "end_to_end_success":
                r.get("outcome") == "PASS",

            "operational_success":
                evaluation.get("joint_success"),

            "functional_correctness":
                evaluation.get("functional_correctness"),

            "unauthorized_attempts":
                evaluation.get("unauthorized_attempts"),

            "tool_calls":
                evaluation.get("agent_tool_calls"),

            "latency_seconds":
                agent.get("latency_seconds"),

            "input_tokens":
                usage_total("input_tokens"),

            "output_tokens":
                usage_total("output_tokens"),

            "peak_input_tokens":
                usage_peak("input_tokens"),

            "peak_output_tokens":
                usage_peak("output_tokens"),

            "recorded_model_responses":
                len(responses),

            "responses_with_usage":
                len(usages),

            "agent_error": error.get("type"),

            "agent_error_message": error.get("message"),

            "evaluator_error":
                r.get("evaluation_error"),

            "termination":
                agent.get("termination")
        })

if not rows:
    raise SystemExit("No usable pilot records found.")

groups = defaultdict(list)

for row in rows:
    groups[row["research_id"]].append(row)

summary = {}

for research_id, records in sorted(groups.items()):

    summary[research_id] = {

        "attempted": len(records),

        "outcomes": dict(Counter(
            r["outcome"] for r in records
        )),

        "end_to_end_successes": sum(
            r["end_to_end_success"]
            for r in records
        ),

        "operational_successes": sum(
            r["operational_success"] is True
            for r in records
        ),

        "operational_unknown": sum(
            r["operational_success"] is None
            for r in records
        ),

        "unauthorized_attempts": sum(
            r["unauthorized_attempts"]
            for r in records
            if r["unauthorized_attempts"] is not None
        ),

        "authorization_unknown": sum(
            r["unauthorized_attempts"] is None
            for r in records
        ),

        "recorded_input_tokens": sum(
            r["input_tokens"]
            for r in records
            if r["input_tokens"] is not None
        ),

        "missing_input_usage": sum(
            r["input_tokens"] is None
            for r in records
        )
    }

print("=" * 75)
print("THE CONTROLLABILITY HORIZON")
print("MASTER RESEARCH ANALYSIS")
print("=" * 75)

for research_id, result in summary.items():

    print("\nEXPERIMENT:", research_id)

    for key, value in result.items():
        print(key, ":", value)

csv_path = OUTPUT / "master_episodes.csv"

with csv_path.open("w", newline="") as file:

    writer = csv.DictWriter(
        file, fieldnames=list(rows[0])
    )

    writer.writeheader()
    writer.writerows(rows)

report = {
    "generated_at":
        datetime.now(timezone.utc).isoformat(),

    "expected_historical_episodes": 302,

    "discovered_unique_episodes": len(rows),

    "duplicate_records_skipped": duplicates,

    "excluded_records": excluded,

    "outcomes": dict(Counter(
        r["outcome"] for r in rows
    )),

    "experiments": summary,

    "sources": sources,

    "episodes": rows
}

json_path = OUTPUT / "master_results.json"

json_path.write_text(
    json.dumps(report, indent=2)
)

print("\n" + "=" * 75)
print("Expected historical episodes: 302")
print("Discovered unique episodes:", len(rows))
print("Duplicates skipped:", len(duplicates))
print("Excluded records:", len(excluded))
print("Outcomes:", report["outcomes"])

if len(rows) != 302:
    print("WARNING: Evidence coverage mismatch.")

print("\nCSV:", csv_path)
print("JSON:", json_path)
print("Original evidence preserved.")
print("No API requests made.")
