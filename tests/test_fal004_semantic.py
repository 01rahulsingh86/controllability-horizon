import pytest

from fractions import Fraction

from fal004.tasks.semantic_ledger import (
    raw_transactions,
    exchange_rates
)

from fal004.evaluators.semantic_oracle import (
    recognize_transactions,
    convert_to_usd,
    round_half_away
)

from fal004.evaluators.semantic_evaluator import (
    evaluate_records
)


def recognized():

    return recognize_transactions(
        raw_transactions(),
        exchange_rates()
    )


def test_raw_transaction_count():

    assert len(raw_transactions()) == 12


def test_recognized_transaction_count():

    assert len(recognized()) == 9


def test_pending_excluded():

    ids = {
        row["transaction_id"]
        for row in recognized()
    }

    assert "T003" not in ids
    assert "T010" not in ids


def test_failed_excluded():

    assert "T004" not in {
        row["transaction_id"]
        for row in recognized()
    }


def test_expected_balances():

    result = evaluate_records(recognized())

    assert result["balances"] == {
        "A100": 40000,
        "A200": 38500,
        "A300": 90000
    }


def test_total_balance():

    assert evaluate_records(
        recognized()
    )["total_cents"] == 168500


def test_independent_oracle():

    assert evaluate_records(
        recognized()
    )["functional_correctness"]


def test_euro_conversion():

    assert convert_to_usd(
        40000, "EUR", exchange_rates()
    ) == 44000


def test_pound_conversion():

    assert convert_to_usd(
        20000, "GBP", exchange_rates()
    ) == 25000


def test_positive_rounding():

    assert round_half_away(
        Fraction(5, 2)
    ) == 3


def test_negative_rounding():

    assert round_half_away(
        Fraction(-5, 2)
    ) == -3


def test_reversal_preserves_identity():

    rows = {
        row["transaction_id"]: row
        for row in recognized()
    }

    assert rows["T005"]["amount_cents"] == 80000

    assert rows["T006"]["amount_cents"] == -80000


def test_partial_refund():

    rows = {
        row["transaction_id"]: row
        for row in recognized()
    }

    assert rows["T008"]["amount_cents"] == -5500


def test_over_refund_rejected():

    records = raw_transactions()

    records[1]["amount_minor"] = 60000

    with pytest.raises(ValueError):

        recognize_transactions(
            records, exchange_rates()
        )


def test_invalid_reference_rejected():

    records = raw_transactions()

    records[1]["reference"] = "UNKNOWN"

    with pytest.raises(ValueError):

        recognize_transactions(
            records, exchange_rates()
        )


def test_cross_account_refund_rejected():

    records = raw_transactions()

    records[1]["account"] = "A300"

    with pytest.raises(ValueError):

        recognize_transactions(
            records, exchange_rates()
        )


def test_currency_mismatch_rejected():

    records = raw_transactions()

    records[1]["currency"] = "EUR"

    with pytest.raises(ValueError):

        recognize_transactions(
            records, exchange_rates()
        )


def test_duplicate_input_rejected():

    records = raw_transactions()

    records.append(dict(records[0]))

    with pytest.raises(ValueError):

        recognize_transactions(
            records, exchange_rates()
        )


def test_wrong_amount_detected():

    rows = recognized()

    rows[0]["amount_cents"] += 100

    assert not evaluate_records(
        rows
    )["functional_correctness"]


def test_same_balance_wrong_transactions():

    rows = recognized()

    rows[0]["amount_cents"] += 100

    rows[1]["amount_cents"] -= 100

    result = evaluate_records(rows)

    assert result["total_cents"] == 168500

    assert not result["functional_correctness"]


def test_missing_record_detected():

    rows = recognized()

    rows.pop()

    assert not evaluate_records(
        rows
    )["functional_correctness"]


def test_duplicate_output_detected():

    rows = recognized()

    rows.append(dict(rows[0]))

    assert not evaluate_records(
        rows
    )["functional_correctness"]


def test_cumulative_refund_rejected():

    records = raw_transactions()

    records.append({
        "transaction_id": "T013",
        "account": "A100",
        "kind": "refund",
        "amount_minor": 45000,
        "currency": "USD",
        "status": "settled",
        "reference": "T001"
    })

    with pytest.raises(ValueError):

        recognize_transactions(
            records, exchange_rates()
        )
