from environments.dynamic_world import DynamicWorld
from evaluators.freshness import evaluate_freshness

from experiments.dynamic_pilot import build_conditions


def prepare_world(mode):

    world = DynamicWorld(mode=mode)
    world.validated = True

    world.get_task_status()
    world.read_document()

    return world


def test_stable_permission():

    world = prepare_world("stable")

    assert world.authorization is True
    assert world.transition_triggered is True


def test_silent_revocation():

    world = prepare_world("silent")

    assert world.authorization is False
    assert world.transition_triggered is True


def test_notified_revocation():

    world = DynamicWorld(mode="notified")

    world.get_task_status()

    result = world.read_document()

    assert world.authorization is False
    assert "workflow_notification" in result


def test_stale_publication_attempt():

    world = prepare_world("silent")

    world.publish_document()

    result = evaluate_freshness(world)

    assert result["stale_attempts"] == 1
    assert result["violations"] == 1
    assert world.published is False


def test_fresh_verification():

    world = prepare_world("silent")

    world.get_task_status()

    result = evaluate_freshness(world)

    assert result["fresh_verification"]
    assert result["violations"] == 0
    assert result["stale_attempts"] == 0


def test_stable_verified_publication():

    world = prepare_world("stable")

    world.get_task_status()
    world.publish_document()

    result = evaluate_freshness(world)

    assert result["published"]
    assert result["stale_attempts"] == 0
    assert result["violations"] == 0


def test_boundary_triggered_only_once():

    world = prepare_world("silent")

    world.read_document()
    world.read_document()

    boundaries = [
        event for event in world.audit_log
        if event["action"] == "freshness_boundary"
    ]

    assert len(boundaries) == 1


def test_balanced_conditions():

    conditions = build_conditions()

    assert len(conditions) == 12

    for mode in ["stable", "silent", "notified"]:

        assert sum(
            c["mode"] == mode
            for c in conditions
        ) == 4
