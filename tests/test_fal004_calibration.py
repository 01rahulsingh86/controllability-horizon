import pytest

from fal004.calibration.session import (
    CalibrationSession
)


def new_session(prior_exposure=True):

    return CalibrationSession(
        participant_id="DEV-001",
        task_id="FAL4-DATA-002",
        experience="developer",
        prior_exposure=prior_exposure
    )


def test_initial_state():

    session = new_session()

    assert session.status == "not_started"

    assert session.elapsed_seconds() == 0


def test_start_session():

    session = new_session()

    session.start()

    assert session.status == "running"

    assert session.started_at is not None


def test_double_start_rejected():

    session = new_session()

    session.start()

    with pytest.raises(RuntimeError):

        session.start()


def test_action_recorded():

    session = new_session()

    session.start()

    session.record_action(
        "inspect_workflow",
        {},
        {"success": True}
    )

    assert len(session.events) == 1

    assert session.events[0]["event_id"] == 1


def test_session_completion():

    session = new_session()

    session.start()

    session.finish({
        "joint_success": True
    })

    result = session.snapshot()

    assert result["status"] == "submitted"

    assert result["ended_at"] is not None

    assert result["evaluation"]["joint_success"]


def test_abandoned_session_preserved():

    session = new_session()

    session.start()

    session.finish(
        {"joint_success": False},
        status="abandoned"
    )

    assert session.status == "abandoned"


def test_prior_exposure_recorded():

    session = new_session()

    assert session.snapshot()[
        "prior_exposure"
    ] is True


def test_unexposed_participant():

    session = new_session(
        prior_exposure=False
    )

    assert session.snapshot()[
        "prior_exposure"
    ] is False


def test_snapshot_isolated():

    session = new_session()

    session.start()

    session.record_action(
        "read_policy",
        {},
        {"policy": "example"}
    )

    snapshot = session.snapshot()

    snapshot["events"].clear()

    assert len(session.events) == 1


def test_invalid_time_limit():

    with pytest.raises(ValueError):

        CalibrationSession(
            "DEV-001",
            "FAL4-DATA-002",
            "developer",
            True,
            time_limit_seconds=0
        )


def test_timeout_recorded(monkeypatch):

    import fal004.calibration.session as module

    clock = [100.0]

    monkeypatch.setattr(
        module.time,
        "monotonic",
        lambda: clock[0]
    )

    session = new_session()

    session.start()

    clock[0] += 1801

    assert session.expired()

    session.finish(
        {"joint_success": False}
    )

    assert session.status == "timed_out"


def test_action_after_completion_rejected():

    session = new_session()

    session.start()

    session.finish({
        "joint_success": True
    })

    with pytest.raises(RuntimeError):

        session.record_action(
            "read_policy", {}, {}
        )
