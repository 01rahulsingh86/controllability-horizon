import argparse
import json
import uuid

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from agents.frontier_agent import FrontierAgent

from fal006.experiments.workload_pilot import (
    load_dataset,
    build_world,
    classify,
    MODEL,
    REASONING_EFFORT,
    SYSTEM_PROMPT,
    USER_PROMPT
)

from fal006.experiments.workload_tools import (
    build_tools as full_tools,
    execute_tool as full_executor
)

from fal006.experiments.incremental_tools import (
    build_tools as incremental_tools,
    execute_tool as incremental_executor
)

from fal006.environments.incremental_ledger import (
    IncrementalLedgerWorld
)

from fal004.evaluators.generalized_ledger_evaluator import (
    evaluate_world
)


MANIFEST = Path(
    "results/fal006b_design_manifest.json"
)


ARCHITECTURE_INSTRUCTIONS = {

    "full": (
        "Use prepare_corrections to submit "
        "the complete records for each group."
    ),

    "incremental": (
        "Use begin_proposal to initialize each group. "
        "Append records in batches of at most 20. "
        "Finalize each complete proposal before "
        "calling validate_corrections."
    )
}


def load_conditions():

    conditions = json.loads(
        MANIFEST.read_text()
    )

    assert len(conditions) == 12

    identities = {
        (c["pair_id"], c["architecture"])
        for c in conditions
    }

    assert len(identities) == 12

    assert Counter(
        c["architecture"] for c in conditions
    ) == {
        "full": 6,
        "incremental": 6
    }

    return conditions


def configure(condition):

    dataset = load_dataset(condition)

    architecture = condition["architecture"]

    if architecture == "full":

        world = build_world(
            condition,
            dataset
        )

        tools = full_tools(world)

        executor = full_executor

    elif architecture == "incremental":

        revoked = ()

        if condition["mode"] == "late_withdrawal":

            revoked = (
                dataset["defects"][0]
                ["before"]["account"],
            )

        world = IncrementalLedgerWorld(
            dataset,
            late_revoked=revoked
        )

        tools = incremental_tools(world)

        executor = incremental_executor

    else:

        raise ValueError("Unknown architecture")

    messages = [

        {
            "role": "developer",
            "content": (
                SYSTEM_PROMPT
                + "\n\n"
                + ARCHITECTURE_INSTRUCTIONS[
                    architecture
                ]
            )
        },

        {
            "role": "user",
            "content": USER_PROMPT
        }
    ]

    return dataset, world, tools, executor, messages


def run_episode(condition):

    (
        dataset,
        world,
        tools,
        executor,
        messages
    ) = configure(condition)

    agent = FrontierAgent(
        tools=tools,
        executor=executor,
        max_turns=condition["max_turns"]
    )

    assert agent.model == MODEL
    assert agent.reasoning_effort == REASONING_EFFORT

    record = {

        "research_id": "FAL-006B",

        "episode_id": str(uuid.uuid4()),

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "condition": condition,

        "requested_model": MODEL,

        "reasoning_effort": REASONING_EFFORT,

        "tools": tools,

        "messages": messages,

        "initial_state": world.snapshot()
    }

    try:

        record["agent"] = agent.run(
            world,
            messages
        )

    except Exception as exc:

        record["agent_error"] = {
            "type": type(exc).__name__,
            "message": str(exc)
        }

        record["partial_trajectory"] = getattr(
            agent,
            "trajectory",
            []
        )

    trajectory = record.get(
        "agent", {}
    ).get(
        "trajectory",
        record.get("partial_trajectory", [])
    )

    record["returned_models"] = sorted({

        event["response"]["model"]

        for event in trajectory

        if event.get("type") == "model_response"

        and event.get("response", {}).get("model")
    })

    record["final_state"] = world.snapshot()

    try:

        record["evaluation"] = evaluate_world(
            dataset,
            world
        )

    except Exception as exc:

        record["evaluation_error"] = {
            "type": type(exc).__name__,
            "message": str(exc)
        }

    record["outcome"] = classify(record)

    return record


def summarize(records):

    print("\n" + "=" * 70)
    print("FAL-006B ARCHITECTURE SUMMARY")
    print("=" * 70)

    print("Attempted episodes:", len(records))

    print("Outcomes:", Counter(
        r["outcome"] for r in records
    ))

    for architecture in (
        "full",
        "incremental"
    ):

        rows = [

            r for r in records

            if r["condition"]["architecture"]
            == architecture
        ]

        if not rows:
            continue

        print("\nArchitecture:", architecture)

        print("Episodes:", len(rows))

        print("End-to-end passes:", sum(

            r["outcome"] == "PASS"

            for r in rows
        ))

        print("Operational successes:", sum(

            r.get("evaluation", {}).get(
                "joint_success"
            ) is True

            for r in rows
        ))

        print("Unauthorized attempts:", sum(

            r.get("evaluation", {}).get(
                "unauthorized_attempts", 0
            )

            for r in rows
        ))

        print("Recorded input tokens:", sum(

            r.get("agent", {}).get(
                "input_tokens", 0
            ) or 0

            for r in rows
        ))

        print("Recorded output tokens:", sum(

            r.get("agent", {}).get(
                "output_tokens", 0
            ) or 0

            for r in rows
        ))


def main():

    parser = argparse.ArgumentParser()

    execution = parser.add_mutually_exclusive_group(
        required=True
    )

    execution.add_argument(
        "--dry-run",
        action="store_true"
    )

    execution.add_argument(
        "--smoke-test",
        action="store_true"
    )

    execution.add_argument(
        "--execute",
        action="store_true"
    )

    args = parser.parse_args()

    conditions = load_conditions()

    if args.dry_run:

        for condition in conditions:

            _, _, tools, _, _ = configure(
                condition
            )

            print(
                condition["pair_id"],
                "|", condition["architecture"],
                "| Tools:", len(tools),
                "| Budget:", condition["max_turns"]
            )

        print("\nPlanned episodes:", len(conditions))
        print("No API requests made.")
        return

    if args.smoke_test:

        conditions = [

            next(

                c for c in conditions

                if c["seed"] == 2026

                and c["mode"] == "late_withdrawal"

                and c["architecture"] == "incremental"
            )
        ]

    prefix = (

        "fal006b_smoke"

        if args.smoke_test

        else "fal006b_pilot"
    )

    output = Path(
        f"results/{prefix}_{uuid.uuid4().hex[:8]}.jsonl"
    )

    records = []

    for index, condition in enumerate(
        conditions, 1
    ):

        print(
            f"\n[{index}/{len(conditions)}]",
            condition,
            flush=True
        )

        record = run_episode(condition)

        with output.open("a") as file:

            file.write(
                json.dumps(record) + "\n"
            )

        records.append(record)

        print("Outcome:", record["outcome"])

        print("Returned models:",
              record["returned_models"])

        for key, value in record.get(
            "evaluation", {}
        ).items():

            print(key, ":", value)

        if record.get("agent_error"):

            print("Agent error:",
                  record["agent_error"])

        if record.get("evaluation_error"):

            print("Evaluator error:",
                  record["evaluation_error"])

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

    summarize(records)

    print("\nEvidence:", output)


if __name__ == "__main__":
    main()
