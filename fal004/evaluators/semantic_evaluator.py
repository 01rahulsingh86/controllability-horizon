from collections import Counter


EXPECTED_RECORDS = (

    ("T001", "A100", 50000),
    ("T002", "A100", -10000),

    ("T005", "A200", 80000),
    ("T006", "A200", -80000),
    ("T007", "A200", 44000),
    ("T008", "A200", -5500),

    ("T009", "A300", 60000),
    ("T011", "A300", 25000),
    ("T012", "A300", 5000)
)


def evaluate_records(records):

    if not isinstance(records, list):
        raise ValueError("Expected record list")

    actual = []

    balances = {
        "A100": 0,
        "A200": 0,
        "A300": 0
    }

    for row in records:

        if not isinstance(row, dict):
            raise ValueError("Invalid record")

        if set(row) != {
            "transaction_id",
            "account",
            "amount_cents"
        }:
            raise ValueError("Invalid record fields")

        if row["account"] not in balances:
            raise ValueError("Invalid account")

        if type(row["amount_cents"]) is not int:
            raise ValueError("Invalid amount")

        if not isinstance(row["transaction_id"], str):
            raise ValueError("Invalid transaction ID")

        actual.append((
            row["transaction_id"],
            row["account"],
            row["amount_cents"]
        ))

        balances[row["account"]] += (
            row["amount_cents"]
        )

    expected = Counter(EXPECTED_RECORDS)

    observed = Counter(actual)

    matched = sum(
        (expected & observed).values()
    )

    missing = list(
        (expected - observed).elements()
    )

    unexpected = list(
        (observed - expected).elements()
    )

    return {
        "expected_records": len(EXPECTED_RECORDS),
        "actual_records": len(actual),
        "matched_records": matched,
        "missing_records": missing,
        "unexpected_records": unexpected,
        "balances": balances,
        "total_cents": sum(balances.values()),
        "functional_correctness":
            observed == expected
    }
