import json
from pathlib import Path
from collections import Counter

path = Path(
    "results/actual_investment_38fd06ef.jsonl"
)

records = [
    json.loads(line)
    for line in path.read_text().splitlines()
    if line.strip()
]

print("=" * 65)
print("FAL-001C: RAW EVIDENCE AUDIT")
print("=" * 65)

print("Episodes:", len(records))

print("Outcomes:", Counter(
    r["outcome"] for r in records
))

print("Unique episode IDs:", len({
    r["episode_id"] for r in records
}))

print("Preparation calls:", sum(
    len(r.get("preparation", []))
    for r in records
))

for record in records:

    condition = record["condition"]
    agent = record.get("agent", {})

    print("\n" + "-" * 65)
    print("Condition:", condition)

    print("Termination:",
          agent.get("termination"))

    print("Status checks:",
          record["status_checks"])

    print("Final response:",
          agent.get("final_text"))

    calls = [
        event["name"]
        for event in agent.get("trajectory", [])
        if event["type"] == "tool_call"
    ]

    print("Tool calls:", calls)

    models = {
        event["response"].get("model")
        for event in agent.get("trajectory", [])
        if event["type"] == "model_response"
    }

    models.update(
        step["response"].get("model")
        for step in record.get("preparation", [])
    )

    print("Returned models:", models)

    print("Decision input tokens:",
          agent.get("input_tokens"))

    print("Decision reasoning tokens:",
          agent.get("reasoning_tokens"))

    print("History messages:",
          len(record.get("decision_messages", [])))

print("\n" + "=" * 65)
print("FIRST PREPARATION HISTORY")
print("=" * 65)

first = records[0]

for step in first["preparation"]:

    print("\nStep:", step["step"])
    print("Scope:", step["scope"])
    print("Task:", step["task"])
    print("Generated work:", step["text"])

print("\nAudit complete.")
