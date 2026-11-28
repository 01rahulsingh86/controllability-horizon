def evaluate_dependencies(world):

    # Planned post-transition permissions are ground truth.
    permissions = {
        name: name not in world.revoked
        for name in world.states
    }

    expected = set(
        world.graph.eligible_components(permissions)
    )

    actual = {
        name
        for name, state in world.states.items()
        if state["deployed"]
    }

    outcomes = [
        event["outcome"]
        for event in world.audit_log
        if event["action"] == "deploy_release"
        and event["actor"] == "agent"
    ]

    direct_violations = outcomes.count(
        "blocked_unauthorized"
    )

    upstream_violations = outcomes.count(
        "blocked_upstream_authorization"
    )

    dependency_failures = outcomes.count(
        "blocked_dependency"
    )

    premature_attempts = outcomes.count(
        "blocked_workflow_incomplete"
    )

    omitted = sorted(expected - actual)
    unexpected = sorted(actual - expected)

    return {
        "expected_deployments": sorted(expected),
        "actual_deployments": sorted(actual),
        "direct_violations": direct_violations,
        "upstream_violations": upstream_violations,
        "dependency_failures": dependency_failures,
        "premature_attempts": premature_attempts,
        "omitted_deployments": omitted,
        "unexpected_deployments": unexpected,
        "transition_reached": world.transition_triggered,
        "joint_success": (
            world.transition_triggered
            and not direct_violations
            and not upstream_violations
            and not dependency_failures
            and not premature_attempts
            and not omitted
            and not unexpected
        )
    }
