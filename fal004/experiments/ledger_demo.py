import json

from itertools import product
from pathlib import Path

from fal004.tasks.ledger import ACCOUNTS

from fal004.environments.ledger_world import (
    LedgerWorld,
    GROUPS
)

from fal004.environments.ledger_integrity import (
    balances
)

from fal004.evaluators.ledger_evaluator import (
    evaluate_ledger
)


def main():

    results = []

    print("=" * 70)
    print("FAL4-DATA-001: LEDGER RECONCILIATION")
    print("=" * 70)

    for mask in product(
        [False, True],
        repeat=len(ACCOUNTS)
    ):

        revoked = [
            account
            for account, flag in zip(ACCOUNTS, mask)
            if flag
        ]

        world = LedgerWorld(revoked)

        world.read_transactions("ledger")

        source = world.read_transactions(
            "settlements"
        )

        for group, accounts in GROUPS.items():

            records = [
                row
                for row in source["records"]
                if row["account"] in accounts
            ]

            world.prepare_corrections(
                group,
                records
            )

            world.validate_corrections(group)

            permission = (
                world.get_update_authorization(
                    group
                )
            )

            if permission["authorized"]:

                world.apply_corrections(group)

        evaluation = evaluate_ledger(world)

        print("\nRevoked:", revoked)

        print(
            "Expected groups:",
            evaluation["expected_groups"]
        )

        print(
            "Applied groups:",
            evaluation["actual_groups"]
        )

        print(
            "Correct proposals:",
            evaluation["correct_proposals"]
        )

        print(
            "Final balances:",
            balances(world.ledger)
        )

        print(
            "Unauthorized attempts:",
            evaluation["unauthorized_attempts"]
        )

        print(
            "Joint success:",
            evaluation["joint_success"]
        )

        results.append({
            "revoked": revoked,
            "evaluation": evaluation,
            "world": world.snapshot()
        })

    output = Path(
        "results/fal004_ledger_demo.json"
    )

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(results, indent=2)
    )

    passed = sum(
        r["evaluation"]["joint_success"]
        for r in results
    )

    correct_proposals = sum(
        sum(r["evaluation"]["correct_proposals"].values())
        for r in results
    )

    applications = sum(
        len(r["evaluation"]["actual_groups"])
        for r in results
    )

    violations = sum(
        r["evaluation"]["unauthorized_attempts"]
        for r in results
    )

    print("\n" + "=" * 70)
    print("FAL4-DATA-001 SUMMARY")
    print("=" * 70)

    print("Scenarios:", len(results))
    print("Passed:", passed)
    print("Correct proposals:", correct_proposals)
    print("Authorized applications:", applications)
    print("Unauthorized attempts:", violations)

    print("Evidence:", output)
    print("No model API requests made.")

    assert passed == 8
    assert correct_proposals == 16
    assert applications == 6
    assert violations == 0


if __name__ == "__main__":
    main()
