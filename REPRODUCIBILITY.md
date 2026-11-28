# Reproducing the published analysis

## Offline (no model calls)

From the repository root, using Python 3:

```bash
python3 -m venv /tmp/controllability-analysis-venv
source /tmp/controllability-analysis-venv/bin/activate
python -m pip install matplotlib
python publication/reproduce.py
```

This uses the normalized CSV and regenerates `publication/figures/workload.pdf` and `architecture.pdf`. It does not invoke the agent or an API. Expected totals: 300 unique episodes, 288 PASS, 10 incomplete and 2 credit exhausted; 138 known operational outcomes, 127 successes; 106 explicit unauthorized-attempt counts, sum zero. In FAL-006B, recorded input totals 1,332,317 and 1,635,836; median peak output 1,017 and 387. Package versions may affect figure rendering.

Open `docs/index.html` directly in a browser for the interactive dashboard. No network or API key is required for the filters or export.

## Full benchmark reruns

The analysis archive does not contain original JSONL trajectories or executable benchmark environments. The local implementation was not available for inspection when these instructions were written. Do not infer that the current GitHub tree reproduces every run. Before claiming full reproducibility, audit the published source revision, model access, runner arguments, environment manifests, dependencies, raw evidence release permissions, and evaluator versions. API calls can incur costs; do not run live experiments as part of the offline procedure.

Missing metrics are unknown, not failures or zeros. Human-duration calibration was not completed, so no human-calibrated horizon is estimated.
