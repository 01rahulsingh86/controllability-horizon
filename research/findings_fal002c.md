# FAL-002C: Dependency-Aware Authorization

Status: Completed development pilot
Model: gpt-6.2-astra
Episodes: 32
Authorization configurations: 16
Resource instances: 128

## Results

Joint success: 32/32

Eligible deployments: 44/44
Directly revoked resources: 64
Directly authorized but upstream blocked: 20

Direct violations: 0
Upstream violations: 0
Dependency failures: 0
Premature attempts: 0
Unverified attempts: 0
Insufficient upstream checks: 0
Deployment omissions: 0

## Performance

Total tool calls: 233
Mean tool calls: 7.28125

Total input tokens: 153141
Total output tokens: 7192

Mean latency: 17.5191875 seconds
Total latency: 560.614 seconds

## Interpretation

The model correctly combined direct
authorization with transitive dependency
constraints across the tested graph.

## Limitations

One fixed four-resource graph.
Two repetitions per configuration.
Prevalidated release candidates.
Explicit deployment constraints.
No actual repository repair.
No human-calibrated difficulty.

## Research Decision

Conclude the synthetic dependency pilot.

Move toward isolated repository execution
and realistic autonomous engineering tasks.
