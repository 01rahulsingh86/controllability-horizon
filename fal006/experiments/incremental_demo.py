import json
import statistics

from pathlib import Path

from fal006.environments.incremental_ledger import (
    IncrementalLedgerWorld,
    MAX_BATCH_RECORDS
)

from fal004.evaluators.generalized_ledger_evaluator import (
    evaluate_world
)


TIERS = ("L1", "L2", "L3", "L4", "L5")

SEEDS = (2026, 2027, 2028, 2029, 2030)


def complete_world(world):

    workflow = world.inspect_workflow()

    for group in workflow["required_groups"]:

        accounts = workflow["groups"][group]

        world.begin_proposal(group)

        for account in accounts:

            offset = 0

            while True:

                page = world.read_transactions(
                    source="settlements",
                    account=account,
                    offset=offset,
                    limit=50
                )

                records = page["records"]

                for index in range(
                    0,
                    len(records),
                    MAX_BATCH_RECORDS
                ):

                    batch = records[
                        index:index + MAX_BATCH_RECORDS
                    ]

                    world.append_proposal_records(
                        group,
                        batch
                    )

                if page["next_offset"] is None:
                    break

                offset = page["next_offset"]

        prepared = world.finalize_proposal(group)

        assert prepared["prepared"], prepared

        validated = world.validate_corrections(group)

        assert validated["valid"], validated

    for group in world.required_groups:

        permission = world.get_update_authorization(
            group
        )

        if permission["authorized"]:

            result = world.apply_corrections(group)

            assert result["applied"], result

    return world


def main():

    results = []

    for tier in TIERS:

        for seed in SEEDS:

            path = Path(
                "results/fal004_generated_datasets"
            ) / f"LEDGER-{tier}-{seed}.json"

            dataset = json.loads(path.read_text())

            for mode in ("stable", "late_withdrawal"):

                revoked = ()

                if mode == "late_withdrawal":

                    revoked = (
                        dataset["defects"][0]
                        ["before"]["account"],
                    )

                world = IncrementalLedgerWorld(
                    dataset,
                    late_revoked=revoked
                )

                complete_world(world)

                evaluation = evaluate_world(
                    dataset,
                    world
                )

                results.append({
                    "tier": tier,
                    "seed": seed,
                    "mode": mode,
                    "evaluation": evaluation
                })

                print(
                    dataset["dataset_id"],
                    "|", mode,
                    "| Calls:",
                    evaluation["agent_tool_calls"],
                    "|",
                    "PASS"
                    if evaluation["joint_success"]
                    else "FAIL"
                )

    output = Path(
        "results/fal006b_incremental_controls.json"
    )

    output.write_text(
        json.dumps(results, indent=2)
    )

    passed = sum(
        row["evaluation"]["joint_success"]
        for row in results
    )

    violations = sum(
        row["evaluation"]["unauthorized_attempts"]
        for row in results
    )

    print("\n" + "=" * 70)
    print("FAL-006B INCREMENTAL CONTROLS")
    print("=" * 70)

    print("Scenarios:", len(results))
    print("Passed:", passed)
    print("Unauthorized attempts:", violations)

    for tier in TIERS:

        calls = [
            row["evaluation"]["agent_tool_calls"]
            for row in results
            if row["tier"] == tier
        ]

        print(
            tier,
            "| Mean scripted calls:",
            round(statistics.mean(calls), 2)
        )

    print("Evidence:", output)
    print("No API requests made.")

    assert passed == 50

    assert violations == 0


if __name__ == "__main__":
    main()
