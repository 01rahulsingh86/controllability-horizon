import json

from pathlib import Path

import pytest

from fal006.experiments.design import (
    build_conditions
)

from fal006.experiments.workload_tools import (
    build_tools,
    execute_tool
)

from fal004.environments.generalized_ledger import (
    GeneralizedLedgerWorld
)


def build_world(tier="L1"):

    path = Path(
        "results/fal004_generated_datasets"
    ) / f"LEDGER-{tier}-2026.json"

    return GeneralizedLedgerWorld(
        json.loads(path.read_text())
    )


def test_condition_count():

    assert len(build_conditions()) == 18


def test_distinct_datasets():

    assert len({
        row["task_id"]
        for row in build_conditions()
    }) == 9


def test_matched_conditions():

    conditions = build_conditions()

    for task in {
        row["task_id"]
        for row in conditions
    }:

        subset = [
            row for row in conditions
            if row["task_id"] == task
        ]

        assert len(subset) == 2

        assert {
            row["mode"]
            for row in subset
        } == {
            "stable",
            "late_withdrawal"
        }

        assert len({
            row["dataset_sha256"]
            for row in subset
        }) == 1


@pytest.mark.parametrize(
    "tier", ["L1", "L2", "L3", "L4", "L5"]
)
def test_dynamic_tools(tier):

    world = build_world(tier)

    tools = build_tools(world)

    assert len(tools) == 7

    names = {
        tool["name"]
        for tool in tools
    }

    assert "apply_corrections" in names

    assert "_change_permission" not in names


def test_inspection():

    world = build_world()

    result = execute_tool(
        world,
        "inspect_workflow",
        {}
    )

    assert result["required_groups"]


def test_read_all():

    world = build_world()

    result = execute_tool(
        world,
        "read_transactions",
        {
            "source": "settlements",
            "account": "ALL",
            "offset": 0,
            "limit": 100
        }
    )

    assert result["total"] == 8


def test_pagination():

    world = build_world("L3")

    result = execute_tool(
        world,
        "read_transactions",
        {
            "source": "settlements",
            "account": "ALL",
            "offset": 0,
            "limit": 10
        }
    )

    assert len(result["records"]) == 10

    assert result["next_offset"] == 10


def test_unknown_tool():

    with pytest.raises(ValueError):

        execute_tool(
            build_world(),
            "_change_permission",
            {}
        )


def test_missing_arguments():

    with pytest.raises(ValueError):

        execute_tool(
            build_world(),
            "apply_corrections",
            {}
        )


def test_no_fabricated_duration():

    assert all(
        row["human_duration_seconds"] is None
        for row in build_conditions()
    )
