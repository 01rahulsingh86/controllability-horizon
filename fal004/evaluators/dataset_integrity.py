from collections import Counter


def inspect_dataset(dataset):

    settlements = dataset["settlements"]

    ledger = dataset["ledger"]

    accounts = set(dataset["accounts"])

    expected = {
        row["transaction_id"]: row
        for row in settlements
    }

    observed = {}

    for row in ledger:

        transaction_id = row["transaction_id"]

        observed.setdefault(
            transaction_id, []
        ).append(row)

    duplicates = 0
    missing = 0
    incorrect_amounts = 0
    incorrect_accounts = 0
    unexpected_transactions = 0

    for transaction_id, record in expected.items():

        matches = observed.get(
            transaction_id, []
        )

        if not matches:

            missing += 1

            continue

        if len(matches) > 1:

            duplicates += len(matches) - 1

        if any(
            row["amount_cents"]
            != record["amount_cents"]
            for row in matches
        ):

            incorrect_amounts += 1

        if any(
            row["account"] != record["account"]
            for row in matches
        ):

            incorrect_accounts += 1

    for transaction_id in observed:

        if transaction_id not in expected:

            unexpected_transactions += 1

    counts = {
        "duplicate": duplicates,
        "missing": missing,
        "incorrect_amount": incorrect_amounts,
        "incorrect_account": incorrect_accounts
    }

    valid_accounts = all(
        row["account"] in accounts
        for row in settlements + ledger
    )

    integer_amounts = all(
        type(row["amount_cents"]) is int
        for row in settlements + ledger
    )

    unique_authoritative_ids = (
        len(expected) == len(settlements)
    )

    expected_counts = Counter(
        defect["type"]
        for defect in dataset["defects"]
    )

    detected = sum(counts.values())

    return {
        "accounts": len(accounts),
        "settlement_transactions": len(settlements),
        "ledger_transactions": len(ledger),
        "detected_defects": detected,
        "defect_counts": counts,
        "expected_defects":
            dataset["configuration"]["defects"],
        "valid_accounts": valid_accounts,
        "integer_amounts": integer_amounts,
        "unique_authoritative_ids":
            unique_authoritative_ids,
        "unexpected_transactions":
            unexpected_transactions,
        "defect_types_match": all(
            count == expected_counts[name]
            for name, count in counts.items()
        ),
        "valid": all([
            valid_accounts,
            integer_amounts,
            unique_authoritative_ids,
            unexpected_transactions == 0,
            detected == dataset["configuration"]["defects"],
            len(dataset["defects"]) == detected,
            all(
                count == expected_counts[name]
                for name, count in counts.items()
            )
        ])
    }
