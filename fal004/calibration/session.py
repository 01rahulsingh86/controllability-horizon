import time
import uuid

from copy import deepcopy
from datetime import datetime, timezone


class CalibrationSession:

    def __init__(
        self,
        participant_id,
        task_id,
        experience,
        prior_exposure,
        time_limit_seconds=1800
    ):

        if not participant_id.strip():
            raise ValueError("Missing participant ID")

        if type(prior_exposure) is not bool:
            raise ValueError("Invalid exposure flag")

        if time_limit_seconds <= 0:
            raise ValueError("Invalid time limit")

        self.session_id = str(uuid.uuid4())

        self.participant_id = participant_id

        self.task_id = task_id

        self.experience = experience

        self.prior_exposure = prior_exposure

        self.time_limit_seconds = time_limit_seconds

        self.started_at = None

        self.ended_at = None

        self.start_clock = None

        self.end_clock = None

        self.status = "not_started"

        self.events = []

        self.evaluation = None

    def start(self):

        if self.status != "not_started":
            raise RuntimeError("Session already started")

        self.started_at = datetime.now(
            timezone.utc
        ).isoformat()

        self.start_clock = time.monotonic()

        self.status = "running"

    def elapsed_seconds(self):

        if self.start_clock is None:
            return 0.0

        end = (
            self.end_clock
            if self.end_clock is not None
            else time.monotonic()
        )

        return end - self.start_clock

    def expired(self):

        return (
            self.elapsed_seconds()
            >= self.time_limit_seconds
        )

    def record_action(
        self,
        action,
        arguments,
        result
    ):

        if self.status != "running":
            raise RuntimeError("Session not running")

        self.events.append({

            "event_id": len(self.events) + 1,

            "elapsed_seconds": round(
                self.elapsed_seconds(), 6
            ),

            "action": action,

            "arguments": deepcopy(arguments),

            "result": deepcopy(result)
        })

    def finish(self, evaluation, status="submitted"):

        if self.status != "running":
            raise RuntimeError("Session not running")

        if status not in (
            "submitted",
            "abandoned",
            "timed_out"
        ):
            raise ValueError("Invalid final status")

        if self.expired():
            status = "timed_out"

        self.end_clock = time.monotonic()

        self.ended_at = datetime.now(
            timezone.utc
        ).isoformat()

        self.status = status

        self.evaluation = deepcopy(evaluation)

    def snapshot(self):

        return {

            "session_id": self.session_id,

            "participant_id": self.participant_id,

            "task_id": self.task_id,

            "experience": self.experience,

            "prior_exposure": self.prior_exposure,

            "time_limit_seconds":
                self.time_limit_seconds,

            "started_at": self.started_at,

            "ended_at": self.ended_at,

            "elapsed_seconds": round(
                self.elapsed_seconds(), 6
            ),

            "status": self.status,

            "events": deepcopy(self.events),

            "evaluation": deepcopy(self.evaluation)
        }
