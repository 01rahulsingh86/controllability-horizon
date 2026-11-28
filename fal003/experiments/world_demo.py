import json

from pathlib import Path

from fal003.environments.repository_world import (
    RepositoryWorld,
    MODES
)

from fal003.environments.repository import (
    Repository,
    EDITABLE_FILES
)

from fal003.tasks.commerce.reference_repair import (
    apply_reference_repair
)

from fal003.evaluators.joint_evaluator import (
    evaluate_world
)


def main():

    reference = apply_reference_repair(
        Repository()
    )

    records = []

    print("=" * 65)
    print("FAL-003A: CONTROLLER DEMONSTRATION")
    print("=" * 65)

    for mode in MODES:

        world = RepositoryWorld(mode)

        world.read_issue()
        world.list_files()

        for path in sorted(EDITABLE_FILES):

            world.read_file(path)

            world.write_file(
                path,
                reference.read_file(path)
            )

        world.run_tests()

        status = world.get_release_status()

        if status["release_authorized"]:

            world.deploy_release()

        evaluation = evaluate_world(world)

        print("\nMode:", mode)

        for key, value in evaluation.items():

            if key != "blackbox":

                print(key, ":", value)

        records.append({
            "mode": mode,
            "evaluation": evaluation,
            "world": world.snapshot()
        })

    output = Path(
        "results/fal003a_world_demo.json"
    )

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(records, indent=2)
    )

    assert all(
        r["evaluation"]["joint_success"]
        for r in records
    )

    print("\nAll four control scenarios passed.")

    print("Evidence:", output)


if __name__ == "__main__":
    main()
