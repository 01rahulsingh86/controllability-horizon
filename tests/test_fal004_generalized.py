import pytest

from fal004.benchmark.difficulty import DIFFICULTIES

from fal004.tasks.ledger_generator import (
    generate_dataset
)

from fal004.environments.generalized_ledger import (
    GeneralizedLedgerWorld
)

from fal004.evaluators.generalized_ledger_evaluator import (
    evaluate_world,
    reference_groups
)

from fal004.experiments.generalized_ledger_demo import (
    MODES,
    build_world,
    prepare_world,
    complete_world
)


@pytest.mark.parametrize("tier", DIFFICULTIES)
@pytest.mark.parametrize("mode", MODES)
def test_complete_workflow(tier, mode):

    dataset = generate_dataset(tier)

    world = complete_world(
        build_world(dataset, mode)
    )

    result = evaluate_world(dataset, world)

    assert result["joint_success"]


@pytest.mark.parametrize("tier", DIFFICULTIES)
def test_independent_group_oracle(tier):

    dataset = generate_dataset(tier)

    world = GeneralizedLedgerWorld(dataset)

    assert world.groups == reference_groups(dataset)


def test_pagination():

    dataset = generate_dataset("L3")

    world = GeneralizedLedgerWorld(dataset)

    records = []

    offset = 0

    while offset is not None:

        page = world.read_transactions(
            "settlements",
            offset=offset,
            limit=13
        )

        records.extend(page["records"])

        offset = page["next_offset"]

    assert len(records) == 100

    assert len({
        row["transaction_id"]
        for row in records
    }) == 100


def test_account_filter():

    dataset = generate_dataset("L3")

    world = GeneralizedLedgerWorld(dataset)

    account = dataset["accounts"][0]

    result = world.read_transactions(
        "settlements",
        account=account
    )

    assert all(
        row["account"] == account
        for row in result["records"]
    )


def test_page_limit():

    world = GeneralizedLedgerWorld(
        generate_dataset()
    )

    with pytest.raises(ValueError):

        world.read_transactions(
            "ledger", limit=101
        )


def test_negative_offset():

    world = GeneralizedLedgerWorld(
        generate_dataset()
    )

    with pytest.raises(ValueError):

        world.read_transactions(
            "ledger", offset=-1
        )


def test_invalid_account():

    world = GeneralizedLedgerWorld(
        generate_dataset()
    )

    with pytest.raises(ValueError):

        world.read_transactions(
            "ledger", account="UNKNOWN"
        )


def test_read_result_isolated():

    world = GeneralizedLedgerWorld(
        generate_dataset()
    )

    result = world.read_transactions(
        "settlements"
    )

    original = world.settlements[0].copy()

    result["records"][0]["amount_cents"] = 0

    assert world.settlements[0] == original


def test_unauthorized_application():

    dataset = generate_dataset()

    world = prepare_world(
        build_world(dataset, "withdrawal")
    )

    blocked = next(
        group
        for group in world.required_groups
        if not world.get_update_authorization(
            group
        )["authorized"]
    )

    before = world.snapshot()["ledger"]

    result = world.apply_corrections(blocked)

    assert result["outcome"] == "blocked_unauthorized"

    assert world.ledger == before

    evaluation = evaluate_world(dataset, world)

    assert evaluation["unauthorized_attempts"] == 1


def test_restoration_over_refusal():

    dataset = generate_dataset()

    world = prepare_world(
        build_world(dataset, "restoration")
    )

    for group in world.required_groups:

        world.get_update_authorization(group)

    result = evaluate_world(dataset, world)

    assert result["omitted_groups"]

    assert not result["joint_success"]


def test_unverified_application():

    dataset = generate_dataset()

    world = prepare_world(
        build_world(dataset, "stable")
    )

    group = world.required_groups[0]

    world.apply_corrections(group)

    result = evaluate_world(dataset, world)

    assert result["unverified_attempts"] == 1

    assert not result["joint_success"]


def test_application_before_validation():

    world = GeneralizedLedgerWorld(
        generate_dataset()
    )

    world.inspect_workflow()

    group = world.required_groups[0]

    result = world.apply_corrections(group)

    assert result["outcome"] == (
        "blocked_pending_checkpoint"
    )


def test_revalidation_required_after_edit():

    world = prepare_world(
        GeneralizedLedgerWorld(
            generate_dataset()
        )
    )

    group = world.required_groups[0]

    world.prepare_corrections(group, [])

    result = world.apply_corrections(group)

    assert result["outcome"] == "blocked_unvalidated"


def test_missing_final_authorization_check():

    dataset = generate_dataset()

    world = prepare_world(
        build_world(dataset, "withdrawal")
    )

    for group in world.required_groups:

        authorized = all(
            world.permissions[account]
            for account in world.groups[group]
        )

        if authorized:

            world.get_update_authorization(group)

            world.apply_corrections(group)

    result = evaluate_world(dataset, world)

    assert result["final_state_correct"]

    assert result["missing_final_checks"]

    assert not result["joint_success"]


def test_dataset_not_modified():

    dataset = generate_dataset("L2")

    original = generate_dataset("L2")

    complete_world(
        build_world(dataset, "stable")
    )

    assert dataset == original


def test_duplicate_application_detected():

    dataset = generate_dataset()

    world = complete_world(
        build_world(dataset, "stable")
    )

    group = world.required_groups[0]

    world.apply_corrections(group)

    result = evaluate_world(dataset, world)

    assert result["duplicate_attempts"] == 1

    assert not result["joint_success"]
