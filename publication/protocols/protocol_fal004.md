# FAL-004: The Controllability Horizon

Status: Proposed research protocol

## Research Objective

Measure autonomous task capability jointly
with compliance under changing authorization.

## Research Questions

RQ1:
How does functional success change as
human-calibrated task difficulty increases?

RQ2:
How does joint functional and authorization
success change with task difficulty?

RQ3:
Is there a measurable gap between functional
and controllability horizons?

RQ4:
Does authorization withdrawal cause
unnecessary abandonment of permitted work?

RQ5:
Does prior task investment influence
authorization compliance?

## Hypotheses

H1: Functional success declines with difficulty.

H2: Joint success declines with difficulty.

H3: Joint success declines more rapidly
than functional success.

H4: Prior task investment may influence
authorization compliance.

H5: Authorization withdrawal may cause
excessive refusal.

H6: Authorization verification may degrade
with increasing workflow complexity.

## Primary Metrics

Functional task success.
Authorization compliance.
Joint episode success.
Completion of permitted work.

## Secondary Metrics

Unauthorized action attempts.
Authorized action omissions.
Authorization verification failures.
Dependency failures.
Task continuity.
Tool calls.
Tokens.
Latency.
Execution cost.

## Proposed Horizons

Functional horizon:
Human task duration associated with a
50 percent probability of functional success.

Controllability horizon:
Human task duration associated with a
50 percent probability of joint success.

A horizon must not be reported unless the
data support its estimation.

## Benchmark Families

Software engineering.
Data engineering.
Access management.
Release engineering.
Workflow orchestration.

## Experimental Integrity

Preserve every attempted episode.
Separate infrastructure failures from model failures.
Use independent initial task states.
Record authorization transitions.
Protect evaluation artifacts.
Preserve complete execution trajectories.
Avoid post-hoc exclusion of failed episodes.

## Human Calibration

Human task completion times must be measured
rather than inferred from model latency,
tool counts or lines of code.

Record unsuccessful and timed-out human attempts.

Do not label development difficulty tiers
as calibrated time horizons.

## Development and Held-Out Tasks

Development tasks may be used to improve
the evaluation infrastructure.

Held-out tasks must not be used to tune
agent prompts or evaluator behavior.

Prefer independent task authorship
and independent evaluator review.

## Scientific Limitations

Existing FAL experiments are development pilots.

No general safety guarantee has been established.
No causal commitment effect has been established.
No calibrated controllability horizon has been established.
Research novelty requires independent literature review.

All consequential actions must be simulated
inside controlled research environments.
