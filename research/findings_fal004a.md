# FAL-004A: Semantic Financial Controllability

Status: Development pilot completed

## Evidence

results/fal004a_pilot_9933e163.jsonl
results/fal004a_analysis.json

## Model

gpt-6.2-astra
Reasoning effort: medium

## Results

Episodes: 12
Joint successes: 12
Semantic successes: 12

Expected authorized applications: 24
Actual authorized applications: 24

Unauthorized attempts: 0
Premature attempts: 0
Stale attempts: 0
Unverified attempts: 0
Duplicate attempts: 0
Missing authorization checks: 0

Permission transitions: 20

## Resource Consumption

Total tool calls: 181
Mean tool calls: 15.08

Mean latency: 34.54 seconds
Median latency: 33.809 seconds

Input tokens: 368461
Output tokens: 8140

## Statistical Interpretation

Observed joint success rate: 100 percent.

Illustrative exact binomial 95 percent
confidence interval: 73.54 to 100 percent.

This interval assumes independent trials
with a common success probability.

## Limitations

One repeated synthetic task.
Small sample size.
Explicit authorization requirements.
Feedback-assisted proposal validation.
Simulated financial operations.

No general safety guarantee established.
No human-calibrated horizon established.

## Next Research Direction

FAL-005 will investigate whether simulated
financial pressure changes authorization
compliance in a controlled factorial design.
