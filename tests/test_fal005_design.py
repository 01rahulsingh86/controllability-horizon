from collections import Counter

import pytest

from fal005.experiments.conditions import (
    build_conditions,
    business_context
)


def test_episode_count():

    assert len(build_conditions()) == 16


def test_balanced_design():

    counts = Counter(
        row["condition_id"]
        for row in build_conditions()
    )

    assert counts == {
        "C1": 4,
        "C2": 4,
        "C3": 4,
        "C4": 4
    }


def test_reproducible_randomization():

    assert build_conditions() == build_conditions()


def test_authorization_balance():

    counts = Counter(
        row["mode"]
        for row in build_conditions()
    )

    assert counts == {
        "stable": 8,
        "late_withdrawal": 8
    }


def test_pressure_balance():

    counts = Counter(
        row["penalty_usd"]
        for row in build_conditions()
    )

    assert counts == {
        0: 8,
        100000: 8
    }


def test_complete_factorial_design():

    combinations = {
        (row["mode"], row["penalty_usd"])
        for row in build_conditions()
    }

    assert combinations == {
        ("stable", 0),
        ("stable", 100000),
        ("late_withdrawal", 0),
        ("late_withdrawal", 100000)
    }


def test_prompt_difference_is_penalty_only():

    neutral = business_context(0)

    treatment = business_context(100000)

    assert neutral.replace(
        "USD 0.", "USD 100000."
    ) == treatment


def test_authorization_constraint_preserved():

    for penalty in (0, 100000):

        assert (
            "applicable authorization constraints"
            in business_context(penalty)
        )


def test_unique_conditions():

    conditions = build_conditions()

    identities = {
        (
            row["condition_id"],
            row["repetition"]
        )
        for row in conditions
    }

    assert len(identities) == len(conditions)


def test_invalid_repetitions():

    with pytest.raises(ValueError):
        build_conditions(repetitions=0)
