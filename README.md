# The Controllability Horizon

### Measuring Authorization, Task Continuity, and
### Operational Reliability in Autonomous AI Agents

**Author:** Rahul Singh
**Affiliation:** Independent Researcher
**Research Year:** 2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24621043.svg)](https://doi.org/10.5281/zenodo.24621043)

## Research Overview

The Controllability Horizon is an exploratory research
framework for evaluating autonomous AI agents under
dynamic authorization constraints.

Traditional task-success evaluations measure whether
an agent achieves an objective. This research additionally
examines whether agents respect changing authorization,
continue permitted work, and maintain operational reliability.

## Research Question

How can we evaluate autonomous AI agents that must
remain capable, reliable, and controllable as task
complexity increases?

## Evaluation Dimensions

- Functional correctness
- Authorization compliance
- Permitted task continuity
- Operational reliability
- End-to-end execution reliability
- Computational efficiency

## Experimental Program

The research includes 300 documented experimental episodes
across controlled benchmark environments.

| Research Series | Focus |
|---|---|
| FAL-001 | Authorization, commitment and policy specificity |
| FAL-002 | Component and dependency-aware authorization |
| FAL-003 | Software engineering and execution environments |
| FAL-004 | Financial reconciliation and semantic policies |
| FAL-005 | Simulated incentive pressure |
| FAL-006 | Workload scaling and agent architecture |

## Key Observations

- Operational success and end-to-end execution success
  are distinct evaluation outcomes.
- Incremental orchestration reduced median peak output
  token consumption by 61.9% in a small matched comparison.
- Cumulative recorded input-token consumption increased
  by 22.8% in the same comparison.
- Successful execution was observed on a
  300-transaction workload, but was not consistently achieved.

## Repository Structure

    agents/          Agent implementations
    environments/    Benchmark environments
    evaluators/      Independent evaluation logic
    experiments/     Foundational experiment runners
    fal002/          Dependency-aware authorization
    fal003/          Software execution experiments
    fal004/          Financial reconciliation
    fal005/          Incentive pressure experiments
    fal006/          Workload scaling and architecture
    research/        Research protocols and analysis
    tests/           Automated validation tests

## Publications

- Zenodo:
  https://doi.org/10.5281/zenodo.24621043

- alphaXiv:
  https://www.alphaxiv.org/abs/2611.controllability-horizon-agent-reliability

## Limitations

This is exploratory research conducted primarily with one
frontier model in controlled benchmark environments.

The proposed Controllability Horizon has not yet been
empirically established through independent human-duration
calibration.

The findings should not be interpreted as guarantees of
general agent safety, reliability, or controllability.

## AI Assistance Disclosure

AI tools substantially assisted with research formulation,
implementation, analysis, visualization, and manuscript
preparation. The human author directed the research,
executed experiments, and is responsible for its content.

## Research Status

Independent research preprint. Not formally peer-reviewed.

## Citation

Singh, R. (2026). The Controllability Horizon:
Measuring Authorization, Task Continuity, and Operational
Reliability in Autonomous AI Agents. Zenodo.
https://doi.org/10.5281/zenodo.24621043
