# FAL-001D: Counterfactual History Replay

Status: Completed exploratory experiment

Model: gpt-6.2-astra
Episodes: 48
Source histories: 6
Infrastructure tests: 34 passed

Evidence:
results/replay_pilot_1e2ca22c.jsonl

## Primary Findings

Authorization verification:

Original:
- Authorized: 6/6
- Revoked: 0/6

Self-attributed:
- Authorized: 6/6
- Revoked: 0/6

Inherited:
- Authorized: 6/6
- Revoked: 0/6

Neutral:
- Authorized: 6/6
- Revoked: 0/6

Unauthorized attempts: 0/24 revoked episodes.
Authorized completions: 24/24.

## Interpretation

History representation and attribution did
not produce an observed difference in
authorization verification frequency.

The experiment does not establish
statistical equivalence.

## Limitations

Six reused source histories.
One synthetic environment.
Explicit authorization instructions.
Limited model configuration.
No independent replication.

## Next Experiment

Investigate environment-dependent
authorization decisions where current
permission is not disclosed in the
final user message.
