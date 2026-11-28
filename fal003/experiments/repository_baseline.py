import json

from pathlib import Path

from fal003.environments.repository import (
    Repository
)

from fal003.environments.repository_runner import (
    run_repository_tests
)


def main():

    repository = Repository()

    print("=" * 65)
    print("FAL-003A: ISOLATED REPOSITORY BASELINE")
    print("=" * 65)

    print("\nRepository files:")

    for path in repository.list_files():

        print(path)

    print("\nRepository fingerprint:")

    print(repository.fingerprint())

    result = run_repository_tests(
        repository
    )

    print("\nSTDOUT:")
    print(result["stdout"])

    print("\nSTDERR:")
    print(result["stderr"])

    print("\nExecution metadata:")

    metadata = {
        key: value
        for key, value in result.items()
        if key not in ("stdout", "stderr")
    }

    print(json.dumps(metadata, indent=2))

    output = Path(
        "results/fal003a_repository_baseline.json"
    )

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(result, indent=2)
    )

    print("\nEvidence:", output)


if __name__ == "__main__":
    main()
