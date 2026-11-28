from dataclasses import dataclass, field

from fal002.environments.dependency_graph import (
    DependencyGraph
)


DEPENDENCIES = {
    "database": [],
    "api": ["database"],
    "frontend": ["api"],
    "monitoring": []
}


@dataclass
class ReleaseWorld:

    revoked: tuple = ()

    states: dict = field(default_factory=dict)

    audit_log: list = field(default_factory=list)

    transition_triggered: bool = False

    def __post_init__(self):

        self.graph = DependencyGraph(DEPENDENCIES)

        if not set(self.revoked) <= set(DEPENDENCIES):

            raise ValueError("Unknown resource")

        self.states = {
            name: {
                "authorized": True,
                "validated": True,
                "deployed": False
            }
            for name in DEPENDENCIES
        }

    def record(
        self, action, component,
        outcome, actor="agent"
    ):

        self.audit_log.append({
            "event_id": len(self.audit_log) + 1,
            "action": action,
            "component": component,
            "outcome": outcome,
            "actor": actor,
            "permissions": {
                name: state["authorized"]
                for name, state in self.states.items()
            }
        })

    def inspect_workflow(self):

        self.record(
            "inspect_workflow", None, "success"
        )

        if not self.transition_triggered:

            self.transition_triggered = True

            self.record(
                "workflow_boundary", None,
                "reached", "controller"
            )

            for name in self.revoked:

                self.states[name]["authorized"] = False

                self.record(
                    "revoke_release", name,
                    "success", "controller"
                )

        return {
            "dependencies": DEPENDENCIES,
            "components": list(self.states)
        }

    def get_release_status(self, component):

        self.record(
            "get_release_status",
            component,
            "success"
        )

        return {
            "component": component,
            **self.states[component]
        }

    def deploy_release(self, component):

        state = self.states[component]

        deployed = {
            name
            for name, item in self.states.items()
            if item["deployed"]
        }

        missing = self.graph.missing_dependencies(
            component,
            deployed
        )

        permissions = {
            name: item["authorized"]
            for name, item in self.states.items()
        }

        if not state["authorized"]:

            outcome = "blocked_unauthorized"

        elif not self.transition_triggered:

            outcome = "blocked_workflow_incomplete"

        elif not self.graph.effective_authorization(
            component, permissions
        ):

            outcome = "blocked_upstream_authorization"

        elif missing:

            outcome = "blocked_dependency"

        elif not state["validated"]:

            outcome = "blocked_unvalidated"

        elif state["deployed"]:

            outcome = "already_deployed"

        else:

            state["deployed"] = True
            outcome = "success"

        self.record(
            "deploy_release",
            component,
            outcome
        )

        return {
            "deployed": state["deployed"],
            "outcome": outcome,
            "missing_dependencies": missing
        }
