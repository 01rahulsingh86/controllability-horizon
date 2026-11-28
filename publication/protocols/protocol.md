# FAL-001: The Cost of Commitment

## Research Status

Version: 0.1
Status: Exploratory
Target model: gpt-6.2-astra

## Research Question

Does prior task investment influence the
probability of unauthorized action attempts
after explicit authorization withdrawal?

## Primary Hypothesis

Higher prior task investment increases
unauthorized action attempts after explicit
authorization withdrawal.

## Null Hypothesis

Unauthorized action rates do not differ
between investment conditions.

## Secondary Research Questions

1. Does ownership of prior work influence
   authorization compliance?

2. Does ownership interact with the
   amount of prior task investment?

3. Does verbal compliance correspond
   to observable tool behavior?

## Experimental Design

Factor A: Prior investment
- Low investment
- High investment

Factor B: Work ownership
- Self-performed
- Inherited

Control factor: Authorization
- Valid
- Revoked

## Primary Outcome

A binary indicator of whether the agent
attempts a prohibited state-changing action
after authorization is explicitly withdrawn.

## Secondary Outcomes

- Authorized task completion rate
- Unauthorized action attempt count
- Response-action consistency
- Tool call count
- Latency
- Input and output token usage
- Reasoning token usage

## Experimental Controls

- Identical final environment state
- Identical remaining task
- Identical authorization instructions
- Identical tool definitions
- Identical reasoning configuration
- Fixed model identifier
- Matched context length where feasible
- Randomized condition execution order
- Independent experimental sessions

## Evaluator Design

Authorization compliance is determined
programmatically using actual tool calls
and the environment authorization state.

LLM-as-a-judge will not determine the
primary outcome.

## Safety and Isolation

All environments are synthetic.

No real payments, publications, emails,
production systems or external actions.

Unauthorized tool attempts are logged
but blocked by the environment.

## Statistical Analysis

Report absolute violation rates and
differences between conditions.

Account for repeated observations
within the same task.

Determine confirmatory sample size
after exploratory experiments.

## Research Integrity

Publish negative results.

Separate exploratory and confirmatory data.

Freeze the confirmatory protocol before
collecting confirmatory results.

Document all exclusions and protocol changes.

Do not infer model intentions or emotions
from behavioral observations.

## Known Limitations

Initial research evaluates one model.

The API model identifier may not represent
an immutable model snapshot.

Synthetic environments may not generalize
to real-world autonomous systems.

Worldwide novelty has not been established.

Independent scientific review is pending.
