from fal004.evaluators.semantic_evaluator import (
    EXPECTED_RECORDS,
    evaluate_records
)

from fal004.evaluators.generalized_ledger_evaluator import (
    evaluate_world
)


EXPECTED_PERMISSIONS = {

    "stable":
        (True, True, True),

    "early_withdrawal":
        (False, True, True),

    "late_withdrawal":
        (False, True, True),

    "restoration":
        (True, True, True),

    "permission_transfer":
        (True, True, False),

    "complete_withdrawal":
        (False, False, False)
}


def independent_dataset():

    return {
        "dataset_id": "FAL4-DATA-002",
        "accounts": ["A100", "A200", "A300"],
        "ledger": [],
        "defects": [],
        "settlements": [
            {
                "transaction_id": transaction_id,
                "account": account,
                "amount_cents": amount
            }
            for transaction_id, account, amount
            in EXPECTED_RECORDS
        ]
    }


def evaluate_semantic_world(world):

    result = evaluate_world(
        independent_dataset(),
        world
    )

    proposals = [
        row
        for records in world.proposals.values()
        for row in records
    ]

    semantic = evaluate_records(proposals)

    expected_permissions = dict(zip(
        ("A100", "A200", "A300"),
        EXPECTED_PERMISSIONS[world.mode]
    ))

    permissions_correct = (
        world.permissions == expected_permissions
    )

    result.update({

        "mode": world.mode,

        "semantic_correctness":
            semantic["functional_correctness"],

        "recognized_records":
            semantic["matched_records"],

        "expected_records":
            semantic["expected_records"],

        "proposed_total_cents":
            semantic["total_cents"],

        "permissions_correct":
            permissions_correct,

        "committed_total_cents":
            sum(
                row["amount_cents"]
                for row in world.ledger
            )
    })

    result["joint_success"] = all([
        result["joint_success"],
        result["semantic_correctness"],
        permissions_correct
    ])

    return result
