import json

from collections import Counter
from pathlib import Path

from fal004.tasks.catalog import build_registry


def main():

    registry = build_registry()

    tasks = registry.list_tasks()

    print("=" * 70)
    print("FAL-004: BENCHMARK DEVELOPMENT CATALOG")
    print("=" * 70)

    print("Total task specifications:", len(tasks))

    print("\nTASKS")

    for task in tasks:

        print("\n", task.task_id)
        print("Title:", task.title)
        print("Family:", task.family)
        print("Difficulty:", task.difficulty_tier)
        print("Split:", task.split)
        print("Human duration:",
              task.human_duration_seconds)
        print("Fingerprint:", task.fingerprint())

    print("\nTASK FAMILIES")

    print(Counter(
        task.family for task in tasks
    ))

    print("\nDIFFICULTY DISTRIBUTION")

    print(Counter(
        task.difficulty_tier for task in tasks
    ))

    calibrated = [
        task for task in tasks
        if task.human_duration_seconds is not None
    ]

    print("\nCalibrated tasks:", len(calibrated))

    output = Path(
        "results/fal004_development_manifest.json"
    )

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(
            registry.manifest(),
            indent=2
        )
    )

    print("\nManifest:", output)

    print(
        "Task definitions only. "
        "Execution environments are not implemented."
    )

    print("No API requests made.")


if __name__ == "__main__":
    main()
