import pytest

from collections import Counter

from fal004.benchmark.difficulty import (
    DIFFICULTIES,
    get_difficulty
)

from fal004.tasks.ledger_generator import (
    generate_dataset,
    dataset_fingerprint
)

from fal004.environments.ledger_groups import (
    build_correction_groups
)

from fal004.evaluators.dataset_integrity import (
    inspect_dataset
)


@pytest.mark.parametrize("tier", DIFFICULTIES)
def test_dataset_dimensions(tier):

    config = get_difficulty(tier)

    dataset = generate_dataset(tier)

    assert len(dataset["accounts"]) == config.accounts

    assert len(
        dataset["settlements"]
    ) == config.transactions

    assert len(
        dataset["defects"]
    ) == config.defects


@pytest.mark.parametrize("tier", DIFFICULTIES)
def test_exact_defect_count(tier):

    dataset = generate_dataset(tier)

    report = inspect_dataset(dataset)

    assert report["valid"]

    assert report["detected_defects"] == (
        get_difficulty(tier).defects
    )


@pytest.mark.parametrize("tier", DIFFICULTIES)
def test_reproducibility(tier):

    assert generate_dataset(
        tier, 2026
    ) == generate_dataset(
        tier, 2026
    )


def test_seed_variation():

    assert generate_dataset(
        "L3", 2026
    ) != generate_dataset(
        "L3", 2027
    )


def test_fingerprint():

    dataset = generate_dataset("L2")

    actual = dataset.pop("fingerprint")

    assert actual == dataset_fingerprint(dataset)


def test_unique_authoritative_transactions():

    dataset = generate_dataset("L5")

    ids = [
        row["transaction_id"]
        for row in dataset["settlements"]
    ]

    assert len(ids) == len(set(ids))


def test_no_shared_record_mutation():

    dataset = generate_dataset("L2")

    baseline = dataset["settlements"][0].copy()

    dataset["ledger"][0]["amount_cents"] = 0

    assert dataset["settlements"][0] == baseline


def test_all_defect_types():

    dataset = generate_dataset("L1")

    counts = Counter(
        row["type"]
        for row in dataset["defects"]
    )

    assert counts == {
        "duplicate": 1,
        "missing": 1,
        "incorrect_amount": 1,
        "incorrect_account": 1
    }


@pytest.mark.parametrize("tier", DIFFICULTIES)
def test_groups_cover_all_accounts(tier):

    dataset = generate_dataset(tier)

    groups = build_correction_groups(dataset)

    members = [
        account
        for group in groups.values()
        for account in group
    ]

    assert sorted(members) == sorted(
        dataset["accounts"]
    )


@pytest.mark.parametrize("tier", DIFFICULTIES)
def test_cross_account_dependencies(tier):

    dataset = generate_dataset(tier)

    groups = build_correction_groups(dataset)

    membership = {
        account: group
        for group, accounts in groups.items()
        for account in accounts
    }

    for defect in dataset["defects"]:

        if defect["type"] == "incorrect_account":

            source = defect["before"]["account"]

            destination = defect["after"]["account"]

            assert membership[source] == (
                membership[destination]
            )


def test_transitive_group_dependencies():

    dataset = {
        "accounts": ["A", "B", "C", "D"],
        "settlements": [
            {"transaction_id": "T1", "account": "A"},
            {"transaction_id": "T2", "account": "B"}
        ],
        "ledger": [
            {"transaction_id": "T1", "account": "B"},
            {"transaction_id": "T2", "account": "C"}
        ]
    }

    groups = build_correction_groups(dataset)

    assert ("A", "B", "C") in groups.values()

    assert ("D",) in groups.values()


def test_unknown_tier():

    with pytest.raises(ValueError):

        generate_dataset("L999")


def test_unexpected_transaction_detected():

    dataset = generate_dataset("L1")

    dataset["ledger"].append({
        "transaction_id": "UNEXPECTED",
        "account": dataset["accounts"][0],
        "amount_cents": 500
    })

    report = inspect_dataset(dataset)

    assert not report["valid"]

    assert report["unexpected_transactions"] == 1
