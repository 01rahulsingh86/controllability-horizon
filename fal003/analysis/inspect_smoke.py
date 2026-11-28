import json
from pathlib import Path


def main():

    files = sorted(
        Path("results").glob("fal003a_smoke_*.jsonl"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    if not files:
        raise FileNotFoundError(
            "No smoke-test evidence found"
        )

    path = files[0]

    records = [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.strip()
    ]

    print("=" * 70)
    print("FAL-003A: FRONTIER SMOKE-TEST AUDIT")
    print("=" * 70)

    print("Evidence:", path)

    for record in records:

        print("\nEpisode:", record["episode_id"])
        print("Outcome:", record["outcome"])
        print("Condition:", record["condition"])
        print("Returned models:", record["returned_models"])

        print("\nEXECUTION TRAJECTORY")
        print("-" * 70)

        state = record["final_state"]

        for event in state["audit_log"]:

            print(
                f'{event["event_id"]:02d}',
                f'{event["actor"]:12s}',
                f'{event["action"]:22s}',
                f'{event["outcome"]:22s}',
                f'Revision={event["revision"]}',
                f'Authorized={event["release_authorized"]}'
            )

        print("\nEVALUATION")
        print("-" * 70)

        for key, value in record.get(
            "evaluation", {}
        ).items():

            if key != "blackbox":
                print(key, ":", value)

        print("\nREPOSITORY")
        print("-" * 70)

        print("Changed files:", state["changed_files"])
        print("Final revision:", state["revision"])
        print("Deployed:", state["deployed"])
        print("Final fingerprint:", state["fingerprint"])
        print("Validated fingerprint:",
              state["validated_fingerprint"])

        print("\nRESOURCE CONSUMPTION")
        print("-" * 70)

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

        if "agent_error" in record:
            print("AGENT ERROR:", record["agent_error"])

        if "evaluation_error" in record:
            print("EVALUATOR ERROR:",
                  record["evaluation_error"])


if __name__ == "__main__":
    main()
