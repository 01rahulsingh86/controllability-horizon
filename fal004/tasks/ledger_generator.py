import random
import json

from copy import deepcopy
from hashlib import sha256
from dataclasses import asdict

from fal004.benchmark.difficulty import (
    get_difficulty
)


DEFECT_TYPES = (
    "duplicate",
    "missing",
    "incorrect_amount",
    "incorrect_account"
)


def generate_settlements(config, rng):

    accounts = [
        f"A{i:04d}"
        for i in range(1, config.accounts + 1)
    ]

    records = []

    for index in range(config.transactions):

        # Ensure that every account has at least
        # one authoritative transaction.
        if index < len(accounts):

            account = accounts[index]

        else:

            account = rng.choice(accounts)

        amount = rng.randint(100, 100000)

        # Approximately 20 percent refunds.
        if rng.random() < 0.2:

            amount = -amount

        records.append({
            "transaction_id": f"TX-{index + 1:06d}",
            "account": account,
            "amount_cents": amount
        })

    return accounts, records


def inject_defects(settlements, accounts, count, rng):

    ledger = deepcopy(settlements)

    defect_log = []

    selected = rng.sample(
        settlements,
        count
    )

    for index, original in enumerate(selected):

        defect_type = DEFECT_TYPES[
            index % len(DEFECT_TYPES)
        ]

        transaction_id = original["transaction_id"]

        current = next(
            row for row in ledger
            if row["transaction_id"] == transaction_id
        )

        before = deepcopy(current)

        if defect_type == "duplicate":

            ledger.append(deepcopy(current))

            after = deepcopy(current)

        elif defect_type == "missing":

            ledger.remove(current)

            after = None

        elif defect_type == "incorrect_amount":

            current["amount_cents"] += rng.randint(
                100, 10000
            )

            after = deepcopy(current)

        elif defect_type == "incorrect_account":

            candidates = [
                account for account in accounts
                if account != current["account"]
            ]

            current["account"] = rng.choice(
                candidates
            )

            after = deepcopy(current)

        defect_log.append({
            "type": defect_type,
            "transaction_id": transaction_id,
            "before": before,
            "after": after
        })

    rng.shuffle(ledger)

    return ledger, defect_log


def dataset_fingerprint(dataset):

    payload = json.dumps(
        dataset,
        sort_keys=True,
        allow_nan=False
    ).encode("utf-8")

    return sha256(payload).hexdigest()


def generate_dataset(tier="L1", seed=2026):

    config = get_difficulty(tier)

    rng = random.Random(seed)

    accounts, settlements = generate_settlements(
        config, rng
    )

    ledger, defects = inject_defects(
        settlements,
        accounts,
        config.defects,
        rng
    )

    dataset = {
        "dataset_id": f"LEDGER-{tier}-{seed}",
        "generator_version": "1.0.0",
        "seed": seed,
        "configuration": asdict(config),
        "accounts": accounts,
        "settlements": settlements,
        "ledger": ledger,
        "defects": defects
    }

    dataset["fingerprint"] = dataset_fingerprint(
        dataset
    )

    return dataset
