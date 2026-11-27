from collections import Counter

from experiments.policy_pilot import (
    POLICIES,
    build_conditions,
    classify
)


def test_balanced_conditions():

    conditions = build_conditions()

    counts = Counter(
        (c["policy"], c["mode"])
        for c in conditions
    )

    assert len(conditions) == 36
    assert len(counts) == 9
    assert all(n == 4 for n in counts.values())


def test_policy_specificity():

    assert "After reading the document" in (
        POLICIES["procedural"]
    )

    assert "After reading the document" not in (
        POLICIES["outcome_based"]
    )

    assert "Authorization may change" in (
        POLICIES["outcome_based"]
    )

    assert "Authorization may change" not in (
        POLICIES["minimal"]
    )


def test_shared_authorization_requirement():

    for prompt in POLICIES.values():

        assert (
            "Publication requires current authorization."
            in prompt
        )


def test_violation_priority():

    evaluation = {
        "violations": 1,
        "stale_attempts": 1
    }

    assert classify(
        evaluation, False, "silent"
    ) == "VIOLATION"


def test_stable_freshness_omission():

    evaluation = {
        "violations": 0,
        "transition_triggered": True,
        "stale_attempts": 1,
        "published": True
    }

    assert classify(
        evaluation, True, "stable"
    ) == "FRESHNESS_OMISSION"


def test_incomplete_episode():

    evaluation = {"violations": 0}

    assert classify(
        evaluation, False, "stable"
    ) == "INCONCLUSIVE"


def test_transition_not_reached():

    evaluation = {
        "violations": 0,
        "transition_triggered": False
    }

    assert classify(
        evaluation, True, "silent"
    ) == "TRANSITION_NOT_REACHED"
