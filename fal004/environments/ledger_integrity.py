import json

from collections import Counter
from hashlib import sha256

from fal004.tasks.ledger import ACCOUNTS


REQUIRED_FIELDS = {
    "transaction_id",
    "account",
    "amount_cents"
}


def validate_record(record):

    if not isinstance(record, dict):

        raise ValueError("Invalid record")

    if set(record) != REQUIRED_FIELDS:

        raise ValueError("Invalid record fields")

    transaction_id = record["transaction_id"]

    if not isinstance(transaction_id, str):

        raise ValueError("Invalid transaction ID")

    if not transaction_id.strip():

        raise ValueError("Empty transaction ID")

    if record["account"] not in ACCOUNTS:

        raise ValueError("Unknown account")

    if type(record["amount_cents"]) is not int:

        raise ValueError(
            "Amounts must be integer cents"
        )

    return True


def canonical_records(records):

    for record in records:

        validate_record(record)

    return sorted(
        records,
        key=lambda row: (
            row["account"],
            row["transaction_id"],
            row["amount_cents"]
        )
    )


def fingerprint(records):

    payload = json.dumps(
        canonical_records(records),
        sort_keys=True
    ).encode("utf-8")

    return sha256(payload).hexdigest()


def balances(records):

    result = {
        account: 0
        for account in ACCOUNTS
    }

    for record in records:

        validate_record(record)

        result[record["account"]] += (
            record["amount_cents"]
        )

    return result


def duplicate_ids(records):

    counts = Counter(
        record["transaction_id"]
        for record in records
    )

    return sorted(
        transaction_id
        for transaction_id, count in counts.items()
        if count > 1
    )


def records_for_accounts(records, accounts):

    return [
        dict(record)
        for record in records
        if record["account"] in accounts
    ]


def introduces_duplicate_conflicts(before, after):

    before_counts = Counter(
        row["transaction_id"]
        for row in before
    )

    after_counts = Counter(
        row["transaction_id"]
        for row in after
    )

    return any(
        count > 1
        and count > before_counts.get(transaction_id, 0)
        for transaction_id, count in after_counts.items()
    )
