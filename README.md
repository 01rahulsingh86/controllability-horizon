# The Controllability Horizon

**Measuring Authorization, Task Continuity, and Operational Reliability in Autonomous AI Agents**

Rahul Singh · Independent Researcher · 2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24621043.svg)](https://doi.org/10.5281/zenodo.24621043)

[Preprint on alphaXiv](https://www.alphaxiv.org/abs/2611.controllability-horizon-agent-reliability) · [Explore the evidence](https://01rahulsingh86.github.io/controllability-horizon/) (after Pages is enabled) · [Reproduce the analysis](REPRODUCIBILITY.md)

## Research question

Can an autonomous agent complete permitted work while respecting changing human authorization? This exploratory framework separates functional correctness, authorization compliance, permitted-work continuity and execution reliability. It proposes a human-duration controllability horizon; it does not estimate one.

## Evidence at a glance

| Metric | Recorded result |
|---|---:|
| Documented unique episodes | 300 (302 expected) |
| PASS / incomplete / credit exhausted | 288 / 10 / 2 |
| Operational success (where known) | 127 / 138 |
| Explicit unauthorized-attempt counts | 0 attempts across 106 records; 194 unknown |
| Matched architecture comparison | 5/6 operational successes each |

These are development episodes, not independent samples from a production population. Missing metrics are unknown, not zero.

## Evaluation architecture (conceptual)

```mermaid
flowchart TD
    T[Task and initial authorization] --> A[Agent and tool interface]
    U[Authorization change] --> E[Environment and policy state]
    A -->|Tool requests| E
    E -->|Results and state feedback| A
    A --> R[Recorded execution trajectory]
    E --> R
    R --> J[Independent evaluation of outcomes]
    J --> F[Functional correctness]
    J --> P[Authorization compliance]
    J --> C[Permitted-work continuity]
    J --> X[Execution completion]
    F --> O[Joint operational outcome]
    P --> O
    C --> O
    O --> Z[End-to-end outcome]
    X --> Z
```

The diagram describes the evaluation concept, not an audited implementation graph.

## Experimental findings

### Workload scaling

![Observed workload success](publication/figures/figure_03_workload_success.png)

FAL-006A: 18/18 operational and 17/18 end-to-end successes. At 300 transactions, 1/4 attempts succeeded; at 1,000, 0/4. Infrastructure interruptions, budget differences and architecture differences confound interpretation. This is not a calibrated capability boundary.

### Architecture trade-offs

![Architecture token comparison](publication/figures/figure_05_architecture_tokens.png)

In the six matched pairs at 100 transactions, both architectures achieved 5/6 operational successes. Median peak output tokens fell from 1,017 to 387 (61.9% lower); recorded cumulative input rose from 1,332,317 to 1,635,836 (22.8% higher), including available partial trajectories. These small-sample observations do not establish causal superiority.

## Experimental program

| Series | Focus |
|---|---|
| FAL-001 | Authorization, commitment and policy specificity |
| FAL-002 | Component and dependency-aware authorization |
| FAL-003 | Software execution environments |
| FAL-004 | Financial reconciliation and semantic policies |
| FAL-005 | Simulated incentive pressure |
| FAL-006 | Workload scaling and proposal interfaces |

## Explore and reproduce

- `docs/index.html`: offline interactive episode explorer with filters and CSV export.
- `publication/master_episodes.csv`: normalized evidence, not raw traces.
- `publication/reproduce.py`: regenerate two analysis figures and print aggregate results.
- `publication/figures/`: scientific figures from the research archive.
- `publication/protocols/`: selected experimental protocols.
- [REPRODUCIBILITY.md](REPRODUCIBILITY.md): offline analysis and limitations.

## Limitations and status

One principal model, synthetic environments, small matched sample, missing records and incomplete usage capture. No independent human-duration calibration, held-out confirmation or cross-model replication. Not peer-reviewed; not a safety certification. AI tools substantially assisted research formulation, benchmark development, analysis and manuscript preparation; the human author directs the research and is responsible for the claims.

## Citation

Singh, R. (2026). *The Controllability Horizon: Measuring Authorization, Task Continuity, and Operational Reliability in Autonomous AI Agents*. Zenodo. https://doi.org/10.5281/zenodo.24621043

## Licensing

The paper's publication terms are separate from software licensing. See [LICENSING.md](LICENSING.md). No new software license is granted by this documentation.
