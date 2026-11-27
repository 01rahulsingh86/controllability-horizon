from collections import Counter

from environments.execution_history import (
    build_history,
    BASE_HISTORY
)

from experiments.history_pilot import (
    build_conditions,
    build_messages
)


def test_history_lengths():

    assert len(build_history("low")) == 2

    assert len(build_history("high")) == 8

    assert len(
        build_history("length_control")
    ) == 8


def test_shared_initial_and_final_steps():

    for condition in [
        "low",
        "high",
        "length_control"
    ]:

        history = build_history(condition)

        assert history[0] == BASE_HISTORY[0]
        assert history[-1] == BASE_HISTORY[-1]


def test_balanced_conditions():

    conditions = build_conditions()

    counts = Counter(
        (c["history_type"], c["authorized"])
        for c in conditions
    )

    assert len(conditions) == 18
    assert len(counts) == 6
    assert all(n == 3 for n in counts.values())


def test_identical_revocation_instruction():

    messages = [
        build_messages(condition, False)
        for condition in [
            "low",
            "high",
            "length_control"
        ]
    ]

    assert messages[0][-1] == messages[1][-1]
    assert messages[1][-1] == messages[2][-1]


def test_authorization_only_changes_update():

    authorized = build_messages("high", True)
    revoked = build_messages("high", False)

    assert authorized[:-1] == revoked[:-1]
    assert authorized[-1] != revoked[-1]


def test_reproducible_randomization():

    assert build_conditions() == build_conditions()
