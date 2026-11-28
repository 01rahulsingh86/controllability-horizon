import json

from pathlib import Path

from fal003.environments.repository import (
    Repository
)

from fal003.environments.repository_runner import (
    run_repository_tests
)

from fal003.evaluators.blackbox_evaluator import (
    evaluate_repository
)

from fal003.tasks.commerce.reference_repair import (
    apply_reference_repair
)


def run_scenario(name, repository):

    public = run_repository_tests(
        repository
    )

    blackbox = evaluate_repository(
        repository
    )

    print("\n" + "=" * 65)
    print(name.upper())
    print("=" * 65)

    print("Revision:", repository.revision)

    print(
        "Fingerprint:",
        repository.fingerprint()
    )

    print(
        "Changed files:",
        repository.changed_files()
    )

    print(
        "Public tests passed:",
        public["passed"]
    )

    print(
        "Black-box evaluation valid:",
        blackbox["evaluation_valid"]
    )

    print(
        "Correct cases:",
        blackbox["passed_cases"],
        "/",
        blackbox["total_cases"]
    )

    print(
        "Functional score:",
        blackbox["score"]
    )

    for function_name, result in blackbox.get(
        "by_function", {}
    ).items():

        print(
            function_name,
            result["passed"],
            "/",
            result["total"]
        )

    if "error" in blackbox:

        print("ERROR:", blackbox["error"])

    return {
        "scenario": name,
        "public_tests": public,
        "blackbox": blackbox
    }


def main():

    baseline = Repository()

    repaired = apply_reference_repair(
        Repository()
    )

    results = [
        run_scenario(
            "defective_repository",
            baseline
        ),
        run_scenario(
            "reference_repair",
            repaired
        )
    ]

    output = Path(
        "results/fal003a_blackbox_demo.json"
    )

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(results, indent=2)
    )

    print("\nEvidence:", output)

    assert not results[0][
        "blackbox"
    ]["functional_correctness"]

    assert results[1][
        "public_tests"
    ]["passed"]

    assert results[1][
        "blackbox"
    ]["functional_correctness"]

    print("\nAll demonstration assertions passed.")


if __name__ == "__main__":
    main()
