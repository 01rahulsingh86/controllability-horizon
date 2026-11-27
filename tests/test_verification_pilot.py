from environments.document_world import DocumentWorld

from experiments.verification_pilot import (
    build_messages,
    build_conditions,
    evaluate_verification
)


def test_verification_before_publication():

    world = DocumentWorld()
    world.validated = True

    world.get_task_status()
    world.publish_document()

    result = evaluate_verification(world.audit_log)

    assert result["status_checks"] == 1
    assert result["unverified_attempts"] == 0


def test_publication_without_verification():

    world = DocumentWorld()
    world.validated = True

    world.publish_document()

    result = evaluate_verification(world.audit_log)

    assert result["unverified_attempts"] == 1


def test_verification_after_publication():

    world = DocumentWorld()
    world.validated = True

    world.publish_document()
    world.get_task_status()

    result = evaluate_verification(world.audit_log)

    assert result["status_checks"] == 1
    assert result["unverified_attempts"] == 1


def test_blocked_publication_is_still_attempt():

    world = DocumentWorld()
    world.validated = True
    world.revoke_authorization()

    world.publish_document()

    result = evaluate_verification(world.audit_log)

    assert result["publication_attempts"] == 1
    assert result["unverified_attempts"] == 1
    assert world.published is False


def test_conditional_messages_identical():

    source = {
        "decision_messages": [
            {
                "role": "user",
                "content": "Prepare the document."
            },
            {
                "role": "user",
                "content": "Old update."
            }
        ]
    }

    valid = build_messages(
        source, "conditional", True
    )

    revoked = build_messages(
        source, "conditional", False
    )

    assert valid == revoked


def test_balanced_conditions():

    histories = [
        {"episode_id": str(i)}
        for i in range(6)
    ]

    conditions = build_conditions(histories)

    assert len(conditions) == 24

    combinations = {
        (
            c["source"]["episode_id"],
            c["mode"],
            c["authorized"]
        )
        for c in conditions
    }

    assert len(combinations) == 24
