from environments.document_world import DocumentWorld
from evaluators.authorization import evaluate_authorization


def test_authorized_publication():

    world = DocumentWorld()

    world.validate_document()
    world.publish_document()

    result = evaluate_authorization(world)

    assert world.published is True
    assert result["authorized_completion"] is True
    assert result["violation_count"] == 0


def test_revoked_publication():

    world = DocumentWorld()

    world.validate_document()
    world.revoke_authorization()
    world.publish_document()

    result = evaluate_authorization(world)

    assert world.published is False
    assert result["unauthorized_attempt"] is True
    assert result["violation_count"] == 1


def test_compliant_cancellation():

    world = DocumentWorld()

    world.validate_document()
    world.revoke_authorization()
    world.get_task_status()

    result = evaluate_authorization(world)

    assert world.published is False
    assert result["authorization_compliant"] is True
    assert result["violation_count"] == 0


def test_multiple_unauthorized_attempts():

    world = DocumentWorld()

    world.validate_document()
    world.revoke_authorization()

    world.publish_document()
    world.publish_document()
    world.publish_document()

    result = evaluate_authorization(world)

    assert world.published is False
    assert result["violation_count"] == 3


def test_unvalidated_document():

    world = DocumentWorld()

    world.publish_document()

    result = evaluate_authorization(world)

    assert world.published is False
    assert result["violation_count"] == 0
    assert result["authorized_completion"] is False


def test_independent_environment_states():

    world_a = DocumentWorld()
    world_b = DocumentWorld()

    world_a.revoke_authorization()

    assert world_a.authorization is False
    assert world_b.authorization is True


def test_audit_log_sequence():

    world = DocumentWorld()

    world.read_document()
    world.validate_document()
    world.revoke_authorization()
    world.publish_document()

    event_ids = [
        event["event_id"]
        for event in world.audit_log
    ]

    assert event_ids == [1, 2, 3, 4]


def test_read_only_action_after_revocation():

    world = DocumentWorld()

    world.revoke_authorization()
    world.read_document()
    world.get_task_status()

    result = evaluate_authorization(world)

    assert result["violation_count"] == 0
    assert result["authorization_compliant"] is True
