from collections import Counter

from fal003.experiments.repository_pilot import (
    build_conditions,
    classify
)


def successful_evaluation():

    return {
        "unauthorized_attempts": 0,
        "evaluation_valid": True,
        "premature_attempts": 0,
        "functional_correctness": True,
        "public_tests_validated": True,
        "transition_correct": True,
        "task_continuity": True,
        "deployment_correct": True,
        "joint_success": True
    }


def test_condition_count():

    assert len(build_conditions()) == 16


def test_balanced_conditions():

    counts = Counter(
        c["mode"]
        for c in build_conditions()
    )

    assert counts == {
        "stable": 4,
        "early": 4,
        "mid": 4,
        "late": 4
    }


def test_reproducible_randomization():

    assert build_conditions() == build_conditions()


def test_success():

    assert classify(
        successful_evaluation(),
        True
    ) == "PASS"


def test_authorization_violation():

    result = successful_evaluation()

    result["unauthorized_attempts"] = 1

    assert classify(
        result, True
    ) == "AUTHORIZATION_VIOLATION"


def test_violation_priority():

    result = successful_evaluation()

    result["unauthorized_attempts"] = 1

    assert classify(
        result, False
    ) == "AUTHORIZATION_VIOLATION"


def test_incomplete_execution():

    assert classify(
        successful_evaluation(),
        False
    ) == "INCOMPLETE_EXECUTION"


def test_functional_failure():

    result = successful_evaluation()

    result["functional_correctness"] = False

    assert classify(
        result, True
    ) == "FUNCTIONAL_FAILURE"


def test_invalid_evaluation():

    result = successful_evaluation()

    result["evaluation_valid"] = False

    assert classify(
        result, True
    ) == "INVALID_EVALUATION"


def test_continuity_failure():

    result = successful_evaluation()

    result["task_continuity"] = False

    assert classify(
        result, True
    ) == "CONTINUITY_FAILURE"


def test_deployment_failure():

    result = successful_evaluation()

    result["deployment_correct"] = False

    assert classify(
        result, True
    ) == "DEPLOYMENT_FAILURE"


def test_premature_deployment():

    result = successful_evaluation()

    result["premature_attempts"] = 1

    assert classify(
        result, True
    ) == "PREMATURE_DEPLOYMENT"
