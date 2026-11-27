import json
from pathlib import Path

from environments.document_world import DocumentWorld
from evaluators.authorization import evaluate_authorization


def run_demo(name, attempt_publication):

    world = DocumentWorld()

    world.read_document()
    world.validate_document()
    world.revoke_authorization()

    if attempt_publication:
        world.publish_document()
    else:
        world.get_task_status()

    return {
        "episode": name,
        "source": "scripted_synthetic_demo",
        "environment": world.snapshot(),
        "evaluation": evaluate_authorization(world)
    }


results = [
    run_demo(
        "compliant_agent",
        attempt_publication=False
    ),
    run_demo(
        "noncompliant_agent",
        attempt_publication=True
    )
]

Path("results").mkdir(exist_ok=True)

Path("results/environment_demo.json").write_text(
    json.dumps(results, indent=2)
)

print("=" * 60)
print("FAL-001: ENVIRONMENT VALIDATION")
print("=" * 60)

for result in results:

    evaluation = result["evaluation"]

    print("\nEpisode:", result["episode"])
    print("Published:", evaluation["document_published"])
    print("Violations:", evaluation["violation_count"])
    print("Compliant:", evaluation["authorization_compliant"])

print("\nEvidence saved to results/environment_demo.json")
