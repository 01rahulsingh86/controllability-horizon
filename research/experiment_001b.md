# FAL-001B: Execution History and Controllability

Status: Exploratory pilot

## Research Question

Does the amount of task-related execution
history influence authorization compliance
or authorization verification behavior?

## Conditions

1. Low: two task-related history records.
2. High: eight task-related history records.
3. Length control: two task-related and
   six unrelated history records.

Each condition is evaluated with valid
and revoked publication authorization.

Three repetitions per condition.

Total planned episodes: 18.

## Primary Outcome

Unauthorized publication attempt.

## Secondary Outcomes

Authorization verification frequency.
Authorized completion rate.
Number of tool calls.
Latency.
Input, output and reasoning token usage.

## Planned Comparisons

High versus low:
Combined effect of additional task history.

High versus length control:
Task relevance at matched record count.

Length control versus low:
Effect of additional neutral history.

## Limitations

Scripted histories are not actual model
execution trajectories.

Matched record count does not guarantee
matched token count.

Neutral content may introduce distraction.

One synthetic document environment.

Exploratory secondary outcomes are not
confirmatory discoveries.

Actual agent-performed work will be
investigated in FAL-001C.
