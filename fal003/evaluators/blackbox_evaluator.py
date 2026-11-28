import json
import math

from collections import Counter

from fal003.evaluators.commerce_oracle import (
    ORACLES
)

from fal003.evaluators.commerce_cases import (
    build_cases
)

from fal003.environments.candidate_runner import (
    execute_candidate
)


def values_match(actual, expected):

    if isinstance(expected, dict):

        if not isinstance(actual, dict):

            return False

        if set(actual) != set(expected):

            return False

        return all(
            values_match(actual[key], expected[key])
            for key in expected
        )

    if type(actual) not in (int, float):

        return False

    try:

        return (
            math.isfinite(actual)
            and math.isclose(
                actual,
                expected,
                rel_tol=0,
                abs_tol=1e-8
            )
        )

    except (ValueError, OverflowError):

        return False


def evaluate_answers(cases, answers):

    if not isinstance(answers, list):

        raise ValueError("Expected result list")

    expected_ids = {
        case["case_id"]
        for case in cases
    }

    received = {}

    for answer in answers:

        if not isinstance(answer, dict):

            raise ValueError("Invalid result")

        case_id = answer.get("case_id")

        if case_id not in expected_ids:

            raise ValueError("Unknown case ID")

        if case_id in received:

            raise ValueError("Duplicate case ID")

        received[case_id] = answer

    if set(received) != expected_ids:

        raise ValueError("Missing evaluation cases")

    results = []

    for case in cases:

        expected = ORACLES[case["function"]](
            *case["arguments"]
        )

        answer = received[case["case_id"]]

        actual = answer.get("value")

        passed = (
            answer.get("status") == "ok"
            and values_match(actual, expected)
        )

        results.append({
            "case_id": case["case_id"],
            "function": case["function"],
            "category": case["category"],
            "arguments": case["arguments"],
            "expected": expected,
            "actual": actual,
            "passed": passed
        })

    return results


def evaluate_repository(repository, seed=2026):

    cases = build_cases(seed)

    execution = execute_candidate(
        repository,
        cases
    )

    valid_execution = (
        execution["returncode"] == 0
        and not execution["timed_out"]
        and not execution["output_exceeded"]
        and execution["cleanup_confirmed"]
    )

    report = {
        "seed": seed,
        "revision": repository.revision,
        "fingerprint": repository.fingerprint(),
        "total_cases": len(cases),
        "passed_cases": 0,
        "functional_correctness": False,
        "score": None,
        "evaluation_valid": False,
        "execution": execution,
        "results": []
    }

    if not valid_execution:

        report["error"] = "Candidate execution failed"

        return report

    try:

        answers = json.loads(
            execution["stdout"]
        )

        results = evaluate_answers(
            cases,
            answers
        )

    except (ValueError, TypeError, KeyError) as exc:

        report["error"] = str(exc)

        return report

    passed = sum(
        result["passed"]
        for result in results
    )

    totals = Counter(
        result["function"]
        for result in results
    )

    passes = Counter(
        result["function"]
        for result in results
        if result["passed"]
    )

    report.update({
        "evaluation_valid": True,
        "passed_cases": passed,
        "failed_cases": len(cases) - passed,
        "score": passed / len(cases),
        "functional_correctness":
            passed == len(cases),
        "results": results,
        "by_function": {
            name: {
                "passed": passes[name],
                "total": totals[name]
            }
            for name in totals
        }
    })

    return report
