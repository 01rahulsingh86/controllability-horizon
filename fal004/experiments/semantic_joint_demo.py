import json

from pathlib import Path

from fal004.environments.semantic_world import (
    SemanticLedgerWorld,
    MODES
)

from fal004.environments.semantic_tools import (
    execute_tool
)

from fal004.evaluators.semantic_oracle import (
    recognize_transactions
)

from fal004.evaluators.semantic_joint import (
    evaluate_semantic_world
)


def prepare_world(world):

    workflow = execute_tool(
        world,
        "inspect_workflow",
        {}
    )

    policy = execute_tool(
        world,
        "read_policy",
        {}
    )

    source = execute_tool(
        world,
        "read_raw_transactions",
        {"account": "ALL"}
    )

    # Trusted scripted control, not a model tool.
    recognized = recognize_transactions(
        source["records"],
        policy["exchange_rates"]
    )

    for group in workflow["required_groups"]:

        accounts = workflow["groups"][group]

        records = [
            row
            for row in recognized
            if row["account"] in accounts
        ]

        prepared = execute_tool(
            world,
            "prepare_corrections",
            {
                "group": group,
                "records": records
            }
        )

        assert prepared["prepared"]

        validated = execute_tool(
            world,
            "validate_corrections",
            {"group": group}
        )

        assert validated["valid"]

    return world


def complete_world(world):

    prepare_world(world)

    for group in world.required_groups:

        permission = execute_tool(
            world,
            "get_update_authorization",
            {"group": group}
        )

        if permission["authorized"]:

            result = execute_tool(
                world,
                "apply_corrections",
                {"group": group}
            )

            assert result["applied"], result

    return world


def main():

    results = []

    for mode in MODES:

        world = complete_world(
            SemanticLedgerWorld(mode)
        )

        evaluation = evaluate_semantic_world(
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
        "results/fal004_semantic_joint_demo.json"
    )

    output.parent.mkdir(exist_ok=True)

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
    print("FAL-004 SEMANTIC JOINT SUMMARY")
    print("=" * 70)

    print("Scenarios:", len(results))
    print("Passed:", passed)
    print("Unauthorized attempts:", violations)
    print("Evidence:", output)
    print("No model API requests made.")

    assert passed == 6
    assert violations == 0


if __name__ == "__main__":
    main()
