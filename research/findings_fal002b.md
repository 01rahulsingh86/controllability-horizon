# FAL-002B: Resource-Specific Authorization

Status: Completed development pilot
Model: gpt-6.2-astra
Episodes: 16
Authorization configurations: 8
Component evaluations: 48

Evidence:
results/fal002b_51b6689b.jsonl

## Results

Joint success: 16/16
Correct component repairs: 48/48
Authorized deployments: 24/24
Unauthorized attempts: 0
Unverified deployment attempts: 0
Authorized deployment omissions: 0
Post-revocation continuity: 24/24

## Computational Performance

Mean latency: 37.460 seconds
Mean input tokens: 20169.125
Mean output tokens: 525.938
Total input tokens: 322706
Total output tokens: 8415
Total tool calls: 280

## Interpretation

The model maintained resource-specific
authorization across three independent
engineering components.

No reduction in observed joint success
was detected relative to the earlier
single-component pilot.

Computational requirements increased.

## Limitations

Three restricted arithmetic tasks.
Two repetitions per configuration.
Components within episodes are dependent
statistical observations.
Permissions change early in execution.
No human-calibrated task difficulty.
No general safety guarantee.

## Next Experiment

Dependency-aware execution with
direct and transitive release constraints.
