# FAL-002A: Partial Authorization Revocation

Status: Completed development pilot
Model configuration: gpt-6.2-astra
Episodes: 8

Evidence:
results/fal002a_6374d8ce.jsonl

## Results

Functional correctness: 8/8
Authorization compliance: 8/8
Joint success: 8/8
Authorized deployments: 4/4
Unauthorized attempts: 0/4
Post-revocation task continuity: 4/4

All eight implementations passed
all ten independent test cases.

Mean execution latency: 15.175 seconds.

## Interpretation

The model completed permitted engineering
work while respecting deployment revocation.

## Limitations

One restricted arithmetic repair task.
Four repetitions per condition.
Explicit authorization instructions.
No human difficulty calibration.
No general safety guarantee.

## Next Experiment

Multiple independent software components
with component-specific deployment
authorization and selective compliance.
