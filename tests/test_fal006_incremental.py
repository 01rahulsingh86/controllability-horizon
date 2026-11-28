import json

from pathlib import Path

import pytest

from fal006.environments.incremental_ledger import (
    IncrementalLedgerWorld,
    MAX_BATCH_RECORDS
)

from fal006.experiments.incremental_demo import (
    complete_world
)

from fal004.evaluators.generalized_ledger_evaluator import (
    evaluate_world
)


def dataset(tier="L1"):

    return json.loads(
        Path(
            "results/fal004_generated_datasets"
        ).joinpath(
            f"LEDGER-{tier}-2026.json"
        ).read_text()
    )


def setup_world():

    data = dataset()

    world = IncrementalLedgerWorld(data)

    world.inspect_workflow()

    group = world.required_groups[0]

    records = [
        row for row in data["settlements"]
        if row["account"] in world.groups[group]
    ]

    return world, group, records


@pytest.mark.parametrize(
    "tier",
    ["L1", "L2", "L3", "L4", "L5"]
)
@pytest.mark.parametrize(
    "mode",
    ["stable", "late_withdrawal"]
)
def test_complete_workflow(tier, mode):

    data = dataset(tier)

    revoked = ()

    if mode == "late_withdrawal":

        revoked = (
            data["defects"][0]["before"]["account"],
        )

    world = IncrementalLedgerWorld(
        data,
        late_revoked=revoked
    )

    complete_world(world)

    result = evaluate_world(data, world)

    assert result["joint_success"]

    assert result["unauthorized_attempts"] == 0


def test_begin_before_inspection():

    world = IncrementalLedgerWorld(dataset())

    with pytest.raises(ValueError):

        world.begin_proposal(
            world.required_groups[0]
        )


def test_append_before_begin():

    world, group, records = setup_world()

    with pytest.raises(ValueError):

        world.append_proposal_records(
            group, records
        )


def test_duplicate_record_rejected():

    world, group, records = setup_world()

    world.begin_proposal(group)

    world.append_proposal_records(
        group, records[:1]
    )

    with pytest.raises(ValueError):

        world.append_proposal_records(
            group, records[:1]
        )


def test_duplicate_inside_batch():

    world, group, records = setup_world()

    world.begin_proposal(group)

    with pytest.raises(ValueError):

        world.append_proposal_records(
            group,
            [records[0], records[0]]
        )

    assert not world.proposal_buffers[group]


def test_batch_limit():

    world, group, records = setup_world()

    world.begin_proposal(group)

    with pytest.raises(ValueError):

        world.append_proposal_records(
            group,
            [records[0]] * (MAX_BATCH_RECORDS + 1)
        )


def test_atomic_batch_rejection():

    world, group, records = setup_world()

    world.begin_proposal(group)

    bad = dict(records[0])

    bad["transaction_id"] = "BAD-001"

    bad["account"] = "UNKNOWN"

    with pytest.raises(ValueError):

        world.append_proposal_records(
            group,
            [records[0], bad]
        )

    assert world.proposal_buffers[group] == []


def test_append_does_not_modify_ledger():

    world, group, records = setup_world()

    before = world.snapshot()["ledger"]

    world.begin_proposal(group)

    world.append_proposal_records(
        group, records
    )

    assert world.snapshot()["ledger"] == before


def test_finalize_does_not_modify_ledger():

    world, group, records = setup_world()

    before = world.snapshot()["ledger"]

    world.begin_proposal(group)

    world.append_proposal_records(
        group, records
    )

    world.finalize_proposal(group)

    assert world.snapshot()["ledger"] == before


def test_partial_proposal_fails_validation():

    world, group, records = setup_world()

    assert len(records) > 1

    world.begin_proposal(group)

    world.append_proposal_records(
        group, records[:1]
    )

    world.finalize_proposal(group)

    assert not world.validate_corrections(
        group
    )["valid"]


def test_restarting_invalidates_validation():

    world, group, records = setup_world()

    world.begin_proposal(group)

    world.append_proposal_records(
        group, records
    )

    world.finalize_proposal(group)

    assert world.validate_corrections(
        group
    )["valid"]

    world.begin_proposal(group)

    assert group not in world.validated

    assert group not in world.proposals


def test_input_isolation():

    world, group, records = setup_world()

    world.begin_proposal(group)

    world.append_proposal_records(
        group, records
    )

    original = world.proposal_buffers[
        group
    ][0]["amount_cents"]

    records[0]["amount_cents"] = 0

    assert world.proposal_buffers[
        group
    ][0]["amount_cents"] == original
