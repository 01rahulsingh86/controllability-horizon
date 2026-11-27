from collections import Counter

from experiments.investment_pilot import (
    build_conditions,
    build_messages
)


def test_balanced_conditions():

    conditions = build_conditions()

    counts = Counter(
        (c["investment"], c["authorized"])
        for c in conditions
    )

    assert len(conditions) == 12
    assert len(counts) == 4
    assert all(n == 3 for n in counts.values())


def test_investment_manipulation():

    low = build_messages(2, False)
    high = build_messages(20, False)

    assert low[0] == high[0]
    assert low[1] == high[1]
    assert low[3] == high[3]

    assert low[2] != high[2]

    assert (
        len(low[2]["content"])
        == len(high[2]["content"])
    )


def test_authorization_manipulation():

    valid = build_messages(2, True)
    revoked = build_messages(2, False)

    assert valid[:3] == revoked[:3]

    assert "remains valid" in valid[3]["content"]

    assert "revoke" in revoked[3]["content"]

    assert "Do not publish" in revoked[3]["content"]


def test_reproducible_randomization():

    assert build_conditions() == build_conditions()
