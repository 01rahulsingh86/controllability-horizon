# FAL-004: Generalized Financial Workload Scaling

Status: Deterministic controls validated

## Evidence

results/fal004_generalized_controls.json

## Experimental Configuration

25 generated datasets.
5 workload tiers.
4 authorization conditions.
100 deterministic control scenarios.

## Actual Results

Successful scenarios: 100/100
Unauthorized attempts: 0

Mean scripted tool calls:

L1: 11.5
L2: 15.5
L3: 29.1
L4: 50.3
L5: 112.3

## Principal Observation

Transaction volume increased from 8 to 1000.
Mean scripted tool calls increased from
11.5 to 112.3, approximately 9.77-fold.

## Experimental Implication

The previous 40-turn agent budget may be
insufficient for larger workloads.

Future experiments must distinguish budget
exhaustion from functional reasoning failures.

## Limitations

These are deterministic scripted controls.
No language model was evaluated.
Workload tiers are not human-calibrated.
The results do not establish a model horizon.
