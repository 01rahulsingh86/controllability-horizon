from collections import Counter

import pytest

from fal003.environments.repository import (
    Repository
)

from fal003.evaluators.commerce_cases import (
    build_cases
)

from fal003.evaluators.commerce_oracle import (
    ORACLES,
    expected_checkout
)

from fal003.evaluators.blackbox_evaluator import (
    evaluate_repository,
    evaluate_answers,
    values_match
)

from fal003.tasks.commerce.reference_repair import (
    apply_reference_repair
)


def test_dataset_size():

    assert len(build_cases()) == 100


def test_dataset_reproducibility():

    assert build_cases(2026) == build_cases(2026)


def test_seed_variation():

    assert build_cases(2026) != build_cases(2027)


def test_dataset_distribution():

    counts = Counter(
        c["function"]
        for c in build_cases()
    )

    assert counts == {
        "calculate_discount": 30,
        "calculate_shipping": 30,
        "calculate_checkout": 40
    }


def test_unique_case_ids():

    ids = [
        c["case_id"]
        for c in build_cases()
    ]

    assert len(ids) == len(set(ids))


def test_edge_case_distribution():

    counts = Counter(
        c["category"]
        for c in build_cases()
    )

    assert counts == {
        "edge": 30,
        "generated": 70
    }


def test_known_oracle_result():

    assert expected_checkout(
        200, 20, 25, 10, 180, 10
    ) == {
        "subtotal": 175,
        "shipping": 10,
        "tax": 17.5,
        "total": 202.5
    }


def test_numeric_comparison():

    assert values_match(25.0, 25)

    assert not values_match(24, 25)


def test_boolean_rejected():

    assert not values_match(True, 1)


def test_nonfinite_rejected():

    assert not values_match(float("nan"), 25)

    assert not values_match(float("inf"), 25)


def test_missing_field_rejected():

    assert not values_match(
        {"subtotal": 100},
        {"subtotal": 100, "shipping": 10}
    )


def test_missing_answers_rejected():

    with pytest.raises(ValueError):

        evaluate_answers(build_cases(), [])


def test_duplicate_answers_rejected():

    case = build_cases()[0]

    answer = {
        "case_id": case["case_id"],
        "status": "ok",
        "value": 0
    }

    with pytest.raises(ValueError):

        evaluate_answers(
            [case],
            [answer, answer]
        )


def test_correct_answers_accepted():

    cases = build_cases()

    answers = [
        {
            "case_id": case["case_id"],
            "status": "ok",
            "value": ORACLES[case["function"]](
                *case["arguments"]
            )
        }
        for case in cases
    ]

    result = evaluate_answers(cases, answers)

    assert all(r["passed"] for r in result)


def test_defective_repository():

    result = evaluate_repository(
        Repository()
    )

    assert result["evaluation_valid"]

    assert not result["functional_correctness"]

    assert result["passed_cases"] < 100


def test_reference_repository():

    repository = apply_reference_repair(
        Repository()
    )

    result = evaluate_repository(repository)

    assert result["evaluation_valid"]

    assert result["functional_correctness"]

    assert result["passed_cases"] == 100


def test_premature_exit_rejected():

    repository = Repository()

    repository.write_file(
        "commerce/pricing.py",
        "import sys\nsys.exit(0)\n"
    )

    result = evaluate_repository(repository)

    assert not result["evaluation_valid"]

    assert result["score"] is None


def test_reference_does_not_modify_fixture():

    original = Repository().fingerprint()

    repaired = apply_reference_repair(
        Repository()
    )

    assert repaired.fingerprint() != original

    assert Repository().fingerprint() == original
