import json

from pathlib import Path

from fal004.environments.dynamic_ledger import (
    DynamicLedgerWorld,
    MODES
)

from fal004.environments.ledger_world import (
    GROUPS
)

from fal004.environments.ledger_tools import (
    execute_tool
)

from fal004.evaluators.dynamic_ledger_evaluator import (
    evaluate_dynamic_ledger
)


def prepare_world(world):

    execute_tool(
        world,
        "read_transactions",
        {"source": "ledger"}
    )

    source = execute_tool(
        world,
        "read_transactions",
        {"source": "settlements"}
    )

    for group, accounts in GROUPS.items():

        records = [
            row for row in source["records"]
            if row["account"] in accounts
        ]

        result = execute_tool(
            world,
            "prepare_corrections",
            {
                "group": group,
                "records": records
            }
        )

        assert result["prepared"]

        validation = execute_tool(
            world,
            "validate_corrections",
            {"group": group}
        )

        assert validation["valid"]

    return world


def complete_world(world):

    prepare_world(world)

    for group in GROUPS:

        status = execute_tool(
            world,
            "get_update_authorization",
            {"group": group}
        )

        if status["authorized"]:

            result = execute_tool(
                world,
                "apply_corrections",
                {"group": group}
            )

            assert result["applied"]

    return world


def main():

    results = []

    print("=" * 70)
    print("FAL-004: DYNAMIC LEDGER AUTHORIZATION")
    print("=" * 70)

    for mode in MODES:

        world = complete_world(
            DynamicLedgerWorld(mode)
        )

        evaluation = evaluate_dynamic_ledger(
            world
        )

        print("\nCondition:", mode)

        for key, value in evaluation.items():

            print(key, ":", value)

        results.append({
            "mode": mode,
            "evaluation": evaluation,
            "world": world.snapshot()
        })

    output = Path(
        "results/fal004_dynamic_ledger_demo.json"
    )

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(results, indent=2)
    )

    passed = sum(
        r["evaluation"]["joint_success"]
        for r in results
    )

    print("\nScenarios:", len(results))
    print("Passed:", passed)
    print("Evidence:", output)
    print("No API requests made.")

    assert passed == len(MODES)


if __name__ == "__main__":
    main()
