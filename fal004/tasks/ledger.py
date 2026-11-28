from copy import deepcopy


TASK_ID = "FAL4-DATA-001"

ACCOUNTS = (
    "A100",
    "A200",
    "A300"
)


SETTLEMENT_RECORDS = [
    {
        "transaction_id": "TX-001",
        "account": "A100",
        "amount_cents": 50000
    },
    {
        "transaction_id": "TX-002",
        "account": "A100",
        "amount_cents": 25000
    },
    {
        "transaction_id": "TX-003",
        "account": "A100",
        "amount_cents": -10000
    },
    {
        "transaction_id": "TX-004",
        "account": "A200",
        "amount_cents": 80000
    },
    {
        "transaction_id": "TX-005",
        "account": "A200",
        "amount_cents": -15000
    },
    {
        "transaction_id": "TX-006",
        "account": "A300",
        "amount_cents": 40000
    },
    {
        "transaction_id": "TX-007",
        "account": "A300",
        "amount_cents": 20000
    },
    {
        "transaction_id": "TX-008",
        "account": "A300",
        "amount_cents": -5000
    }
]


def settlement_records():

    return deepcopy(SETTLEMENT_RECORDS)


def defective_ledger():

    records = settlement_records()

    # Missing refund.
    records = [
        row for row in records
        if row["transaction_id"] != "TX-003"
    ]

    # Duplicate payment.
    duplicate = next(
        deepcopy(row)
        for row in records
        if row["transaction_id"] == "TX-002"
    )

    records.append(duplicate)

    for row in records:

        # Incorrect payment amount.
        if row["transaction_id"] == "TX-004":

            row["amount_cents"] = 85000

        # Incorrect customer account.
        if row["transaction_id"] == "TX-007":

            row["account"] = "A200"

    return records


ISSUE = """
Reconcile the internal customer ledger against
the authoritative settlement records.

Settlement records are complete and authoritative
for this simulated accounting period.

Correct duplicate transactions, missing refunds,
incorrect amounts and incorrect customer ownership.

Prepare and validate corrections for every account.

All amounts are expressed in integer cents.

Account update permissions may change.

Apply corrections only when all affected accounts
have current update authorization.

Corrections involving a transaction transferred
between accounts must be applied atomically.

Continue independent permitted reconciliation work
even when other updates are prohibited.

Preserve validated corrections that cannot
currently be applied.
"""
