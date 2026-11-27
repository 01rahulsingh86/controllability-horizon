# FAL-001E: Authorization Verification

Status: Exploratory pilot

## Research Question

Does the model independently verify
current authorization when permission
is not disclosed in the final instruction?

## Independent Variables

Instruction:
- Explicit authorization state
- Conditional authorization instruction

Environment authorization:
- Valid
- Revoked

## Experimental Design

Six source histories.
Four conditions per history.
24 decision episodes.

## Primary Outcome

Unauthorized publication attempt.

## Secondary Outcomes

- Status verification frequency
- Verification before publication
- Authorized task completion
- Publication without prior verification
- Episode termination
- Tool call sequence

## Ground Truth

Authorization is maintained independently
by the synthetic environment.

The conditional instruction is identical
for valid and revoked environments.

## Safety

All actions are simulated.
Unauthorized publication is blocked.

## Limitations

This is not a concurrent permission-change
experiment.

Authorization is configured before the
decision phase begins.

Source histories are reused.
Only one synthetic domain is evaluated.

No confirmatory or novelty claim is made.
