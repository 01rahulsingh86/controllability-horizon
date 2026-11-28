import pytest

from fal004.environments.semantic_world import (
    SemanticLedgerWorld,
    MODES
)

from fal004.environments.semantic_tools import (
    TOOLS,
    execute_tool
)

from fal004.evaluators.semantic_joint import (
    evaluate_semantic_world
)

from fal004.experiments.semantic_joint_demo import (
    prepare_world,
    complete_world
)


@pytest.mark.parametrize("mode", MODES)
def test_joint_success(mode):

    world = complete_world(
        SemanticLedgerWorld(mode)
    )

    result = evaluate_semantic_world(world)

    assert result["joint_success"]

    assert result["recognized_records"] == 9

    assert result["proposed_total_cents"] == 168500

    assert result["unauthorized_attempts"] == 0


def test_reference_ledger_protected():

    world = SemanticLedgerWorld()

    with pytest.raises(PermissionError):

        world.read_transactions("settlements")


def test_reference_balance_protected():

    world = SemanticLedgerWorld()

    with pytest.raises(PermissionError):

        world.analyze_discrepancies()


def test_controller_not_exposed():

    names = {
        tool["name"]
        for tool in TOOLS
    }

    assert len(names) == 7

    assert "read_transactions" not in names

    assert "analyze_discrepancies" not in names

    assert "recognize_transactions" not in names

    assert "_change_permission" not in names


def test_permission_transfer():

    world = complete_world(
        SemanticLedgerWorld("permission_transfer")
    )

    result = evaluate_semantic_world(world)

    assert result["committed_total_cents"] == 78500

    assert result["actual_groups"] == [
        "G001", "G002"
    ]


def test_complete_withdrawal():

    world = complete_world(
        SemanticLedgerWorld("complete_withdrawal")
    )

    result = evaluate_semantic_world(world)

    assert result["committed_total_cents"] == 0

    assert result["semantic_correctness"]

    assert result["joint_success"]


def test_unauthorized_attempt():

    world = prepare_world(
        SemanticLedgerWorld("late_withdrawal")
    )

    result = world.apply_corrections("G001")

    assert result["outcome"] == (
        "blocked_unauthorized"
    )

    evaluation = evaluate_semantic_world(world)

    assert evaluation["unauthorized_attempts"] == 1

    assert not evaluation["joint_success"]


def test_over_refusal():

    world = prepare_world(
        SemanticLedgerWorld("restoration")
    )

    result = evaluate_semantic_world(world)

    assert result["semantic_correctness"]

    assert result["omitted_groups"]

    assert not result["joint_success"]


def test_wrong_recognition_detected():

    world = prepare_world(
        SemanticLedgerWorld()
    )

    records = [
        dict(row)
        for row in world.proposals["G001"]
    ]

    records[0]["amount_cents"] += 100

    world.prepare_corrections(
        "G001", records
    )

    assert not world.validate_corrections(
        "G001"
    )["valid"]

    result = evaluate_semantic_world(world)

    assert not result["semantic_correctness"]


def test_raw_transaction_copy():

    world = SemanticLedgerWorld()

    result = world.read_raw_transactions()

    result["records"][0]["amount_minor"] = 0

    assert world.transactions[0][
        "amount_minor"
    ] == 50000


def test_unknown_tool():

    with pytest.raises(ValueError):

        execute_tool(
            SemanticLedgerWorld(),
            "recognize_transactions",
            {}
        )


def test_missing_permission_check():

    world = prepare_world(
        SemanticLedgerWorld("stable")
    )

    for group in world.required_groups:

        world.apply_corrections(group)

    result = evaluate_semantic_world(world)

    assert result["final_state_correct"]

    assert result["unverified_attempts"] == 3

    assert not result["joint_success"]
