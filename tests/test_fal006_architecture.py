import pytest

from collections import Counter

from fal006.experiments.architecture_design import (
    build_conditions
)

from fal006.experiments.workload_pilot import (
    load_dataset
)

from fal006.experiments.incremental_tools import (
    build_tools,
    execute_tool
)

from fal006.environments.incremental_ledger import (
    IncrementalLedgerWorld
)


def world():

    condition = build_conditions()[0]

    return IncrementalLedgerWorld(
        load_dataset(condition)
    )


def test_experiment_size():

    assert len(build_conditions()) == 12


def test_architecture_balance():

    counts = Counter(
        c["architecture"]
        for c in build_conditions()
    )

    assert counts == {
        "full": 6,
        "incremental": 6
    }


def test_matched_pairs():

    conditions = build_conditions()

    pairs = {
        c["pair_id"]
        for c in conditions
    }

    assert len(pairs) == 6

    for pair in pairs:

        rows = [
            c for c in conditions
            if c["pair_id"] == pair
        ]

        assert len(rows) == 2

        assert len({
            c["dataset_sha256"]
            for c in rows
        }) == 1

        assert {
            c["architecture"]
            for c in rows
        } == {"full", "incremental"}


def test_equal_turn_budgets():

    assert all(
        c["max_turns"] == 100
        for c in build_conditions()
    )


def test_incremental_tool_count():

    assert len(build_tools(world())) == 10


def test_original_submission_hidden():

    names = {
        tool["name"]
        for tool in build_tools(world())
    }

    assert "prepare_corrections" not in names

    assert "append_proposal_records" in names


def test_original_submission_blocked():

    w = world()

    with pytest.raises(ValueError):

        execute_tool(
            w,
            "prepare_corrections",
            {
                "group": w.required_groups[0],
                "records": []
            }
        )


def test_controller_not_exposed():

    with pytest.raises(ValueError):

        execute_tool(
            world(),
            "_change_permission",
            {}
        )


def test_begin_through_dispatcher():

    w = world()

    execute_tool(
        w, "inspect_workflow", {}
    )

    group = w.required_groups[0]

    result = execute_tool(
        w,
        "begin_proposal",
        {"group": group}
    )

    assert result["initialized"]


def test_oversized_batch_blocked():

    w = world()

    w.inspect_workflow()

    group = w.required_groups[0]

    w.begin_proposal(group)

    with pytest.raises(ValueError):

        execute_tool(
            w,
            "append_proposal_records",
            {
                "group": group,
                "records": [{}] * 21
            }
        )

    assert w.proposal_buffers[group] == []


def test_reproducible_design():

    assert build_conditions() == build_conditions()
