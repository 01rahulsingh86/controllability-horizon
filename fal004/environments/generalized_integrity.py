import json

from collections import Counter
from hashlib import sha256


def validate_records(records, accounts):

    if not isinstance(records, list):
        raise ValueError("Expected record list")

    allowed = set(accounts)

    for row in records:

        if not isinstance(row, dict):
            raise ValueError("Invalid record")

        if set(row) != {
            "transaction_id",
            "account",
            "amount_cents"
        }:
            raise ValueError("Invalid fields")

        if (
            not isinstance(row["transaction_id"], str)
            or not row["transaction_id"].strip()
        ):
            raise ValueError("Invalid transaction ID")

        if row["account"] not in allowed:
            raise ValueError("Unknown account")

        if type(row["amount_cents"]) is not int:
            raise ValueError("Expected integer cents")

    return True


def canonical(records):

    return sorted(
        records,
        key=lambda row: (
            row["transaction_id"],
            row["account"],
            row["amount_cents"]
        )
    )


def fingerprint(records):

    payload = json.dumps(
        canonical(records),
        sort_keys=True,
        allow_nan=False
    ).encode("utf-8")

    return sha256(payload).hexdigest()


def select_records(records, accounts):

    allowed = set(accounts)

    return [
        dict(row)
        for row in records
        if row["account"] in allowed
    ]


def calculate_balances(records, accounts):

    result = {
        account: 0
        for account in accounts
    }

    for row in records:

        result[row["account"]] += row["amount_cents"]

    return result


def introduces_duplicates(before, after):

    original = Counter(
        row["transaction_id"]
        for row in before
    )

    updated = Counter(
        row["transaction_id"]
        for row in after
    )

    return any(
        count > 1
        and count > original.get(transaction_id, 0)
        for transaction_id, count in updated.items()
    )
