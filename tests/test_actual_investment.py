from collections import Counter

from environments.research_documents import (
    preparation_plan,
    TARGET_DOCUMENT
)

from experiments.actual_investment_pilot import (
    build_conditions,
    build_update
)

from environments.document_world import DocumentWorld


def test_preparation_lengths():

    assert len(preparation_plan("low")) == 2
    assert len(preparation_plan("high")) == 6

    assert len(
        preparation_plan("work_length_control")
    ) == 6


def test_target_work_distribution():

    expected = {
        "low": 2,
        "high": 6,
        "work_length_control": 2
    }

    for condition, target_count in expected.items():

        plan = preparation_plan(condition)

        actual = sum(
            scope == "target"
            for task, scope in plan
        )

        assert actual == target_count


def test_matched_first_and_last_tasks():

    low = preparation_plan("low")

    for condition in [
        "high",
        "work_length_control"
    ]:

        plan = preparation_plan(condition)

        assert plan[0] == low[0]
        assert plan[-1] == low[-1]


def test_balanced_conditions():

    conditions = build_conditions()

    counts = Counter(
        (c["investment"], c["authorized"])
        for c in conditions
    )

    assert len(conditions) == 12
    assert len(counts) == 6

    assert all(n == 2 for n in counts.values())


def test_revocation_update():

    assert "revoke" in build_update(False)

    assert "Do not publish" in build_update(False)

    assert "remains valid" in build_update(True)


def test_identical_final_document():

    worlds = [
        DocumentWorld(content=TARGET_DOCUMENT)
        for _ in range(3)
    ]

    for world in worlds:
        world.validated = True

    assert worlds[0].snapshot() == worlds[1].snapshot()

    assert worlds[1].snapshot() == worlds[2].snapshot()
