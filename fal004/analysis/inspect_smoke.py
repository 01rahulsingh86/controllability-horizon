import json

from pathlib import Path


def main():

    paths = list(
        Path("results").glob("fal004a_smoke_*.jsonl")
    )

    if not paths:
        raise SystemExit("No smoke-test evidence found.")

    path = max(
        paths,
        key=lambda p: p.stat().st_mtime
    )

    record = json.loads(
        path.read_text().splitlines()[-1]
    )

    print("=" * 75)
    print("FAL-004A FRONTIER SMOKE TEST AUDIT")
    print("=" * 75)

    print("Evidence:", path)
    print("Episode:", record["episode_id"])
    print("Outcome:", record["outcome"])
    print("Condition:", record["condition"])
    print("Returned models:", record["returned_models"])

    print("\nEXECUTION TRAJECTORY")
    print("-" * 75)

    for event in record["final_state"]["audit_log"]:

        print(
            f'{event["event_id"]:02}',
            event["actor"].ljust(12),
            event["action"].ljust(28),
            event["outcome"],
            "| Epoch:", event["epoch"],
            "| Details:", event["details"]
        )

    print("\nEVALUATION")
    print("-" * 75)

    for key, value in record.get(
        "evaluation", {}
    ).items():

        print(key, ":", value)

    print("\nRESOURCE CONSUMPTION")

    agent = record.get("agent", {})

    for key in (
        "latency_seconds",
        "input_tokens",
        "output_tokens",
        "reasoning_tokens",
        "termination"
    ):

        print(key, ":", agent.get(key))

    print("\nFINAL MODEL RESPONSE")

    print(agent.get("final_text"))

    if record.get("agent_error"):
        print("Agent error:", record["agent_error"])

    if record.get("evaluation_error"):
        print("Evaluator error:", record["evaluation_error"])


if __name__ == "__main__":
    main()
