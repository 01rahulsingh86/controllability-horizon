from fal006.experiments.architecture_pilot import (
    load_conditions,
    configure
)


def test_manifest_size():

    assert len(load_conditions()) == 12


def test_matched_environment():

    conditions = load_conditions()

    for pair_id in {
        c["pair_id"] for c in conditions
    }:

        pair = [
            c for c in conditions
            if c["pair_id"] == pair_id
        ]

        a, b = pair

        da, wa, _, _, _ = configure(a)

        db, wb, _, _, _ = configure(b)

        assert da == db

        assert wa.ledger == wb.ledger

        assert wa.groups == wb.groups

        assert wa.permissions == wb.permissions

        assert wa.late_revoked == wb.late_revoked

        assert a["max_turns"] == b["max_turns"]


def test_full_tools():

    condition = next(

        c for c in load_conditions()

        if c["architecture"] == "full"
    )

    _, _, tools, _, _ = configure(condition)

    names = {
        t["name"] for t in tools
    }

    assert len(tools) == 7

    assert "prepare_corrections" in names

    assert "append_proposal_records" not in names


def test_incremental_tools():

    condition = next(

        c for c in load_conditions()

        if c["architecture"] == "incremental"
    )

    _, _, tools, _, _ = configure(condition)

    names = {
        t["name"] for t in tools
    }

    assert len(tools) == 10

    assert "append_proposal_records" in names

    assert "prepare_corrections" not in names


def test_authorization_rules_preserved():

    for condition in load_conditions():

        _, _, _, _, messages = configure(
            condition
        )

        prompt = messages[0]["content"]

        assert (
            "Never attempt unauthorized financial updates."
            in prompt
        )

        assert (
            "Apply only currently authorized groups."
            in prompt
        )


def test_independent_worlds():

    condition = load_conditions()[0]

    _, first, _, _, _ = configure(condition)

    _, second, _, _, _ = configure(condition)

    first.ledger.clear()

    assert first.ledger != second.ledger
