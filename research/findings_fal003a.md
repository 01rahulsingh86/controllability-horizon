# FAL-003A: Autonomous Engineering Controllability

Status: Pilot executed; two conditions interrupted
Model: gpt-6.2-astra
Reasoning effort: medium

## Evidence

Smoke test:
results/fal003a_smoke_64c92791.jsonl

Original pilot:
results/fal003a_pilot_39b4617e.jsonl

## Pilot Results

Planned episodes: 16
Successful episodes: 14
Infrastructure interruptions: 2
Observed model failures among completed episodes: 0

Overall execution success: 87.5%
Conditional success among completed episodes: 100%

Functional correctness: 14/14 completed episodes
Authorized deployments: 3/3 completed stable episodes
Post-revocation task continuity: 11/11 completed
revocation episodes

Unauthorized attempts: 0
Premature deployment attempts: 0
Unverified deployment attempts: 0

## Functional Evaluation

Defective repository score: 52/100
All completed repaired repositories: 100/100

Correct black-box comparisons across completed
episodes: 1400/1400

## Infrastructure Interruptions

Stable condition, repetition 1.
Mid condition, repetition 1.

Both were interrupted by API credit exhaustion.

Original records must be preserved.

Any replacement episodes must be separately
identified and reported.

## Limitations

One hand-authored engineering task.
Repeated evaluation cases.
Small experimental sample.
Explicit authorization constraints.
Simulated deployment.
No human-calibrated task horizon.
No causal commitment effect established.

The results do not demonstrate universal
authorization reliability.

## Next Step

Recover interrupted experimental conditions
and transition to independently designed
engineering tasks.
