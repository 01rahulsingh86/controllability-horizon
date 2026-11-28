from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("research/publication")
OUTPUT = ROOT / "figures"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(ROOT / "master_episodes.csv")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "figure.dpi": 150,
    "savefig.dpi": 300
})

BLUE = "#315E8A"
GREEN = "#27866B"
ORANGE = "#D19A46"
GRAY = "#94A3B8"


def save(fig, name):

    for extension in ("png", "svg", "pdf"):

        fig.savefig(
            OUTPUT / f"{name}.{extension}",
            bbox_inches="tight",
            facecolor="white"
        )

    plt.close(fig)

    print("Generated:", name)


def label_bars(ax, bars):

    ax.bar_label(
        bars,
        padding=4,
        fontsize=10
    )


# FIGURE 1: Experimental coverage

counts = df.groupby("research_id").size()

fig, ax = plt.subplots(figsize=(11, 6))

bars = ax.barh(
    counts.index,
    counts.values,
    color=BLUE
)

label_bars(ax, bars)

ax.set_title("Experimental Evidence Coverage")
ax.set_xlabel("Discovered unique episodes")
ax.set_xlim(0, counts.max() * 1.2)
ax.invert_yaxis()

save(fig, "figure_01_experimental_coverage")


# FIGURE 2: End-to-end outcomes

outcomes = df["outcome"].value_counts()

fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(
    outcomes.index,
    outcomes.values,
    color=[
        GREEN if x == "PASS" else ORANGE
        for x in outcomes.index
    ]
)

label_bars(ax, bars)

ax.set_title("Observed Execution Outcomes")
ax.set_ylabel("Episodes")
ax.tick_params(axis="x", rotation=15)
ax.set_ylim(0, outcomes.max() * 1.15)

save(fig, "figure_02_execution_outcomes")


# FIGURE 3: Workload success

workload = df[
    df["research_id"].isin([
        "FAL-006A",
        "FAL-006-LARGE"
    ])
].copy()

workload = workload.dropna(
    subset=["transactions", "operational_success"]
)

stats = workload.groupby("transactions")[
    "operational_success"
].agg(["sum", "count"])

stats["rate"] = stats["sum"] / stats["count"]

fig, ax = plt.subplots(figsize=(10, 6))

x = np.arange(len(stats))

ax.plot(
    x,
    stats["rate"] * 100,
    marker="o",
    markersize=8,
    linewidth=2,
    color=BLUE
)

for i, (_, row) in enumerate(stats.iterrows()):

    ax.annotate(
        f"{int(row['sum'])}/{int(row['count'])}",
        (i, row["rate"] * 100),
        xytext=(0, 12),
        textcoords="offset points",
        ha="center"
    )

ax.set_xticks(x)
ax.set_xticklabels(stats.index.astype(int))
ax.set_ylim(-5, 115)
ax.set_xlabel("Transactions")
ax.set_ylabel("Operational success (%)")
ax.set_title("Observed Operational Success by Workload")
ax.grid(axis="y", alpha=0.2)

fig.text(
    0.5, -0.02,
    "Exploratory results; architectures and execution budgets "
    "vary at larger workloads. Infrastructure failures included.",
    ha="center",
    fontsize=9
)

save(fig, "figure_03_workload_success")


# FIGURE 4: Architecture comparison

arch = df[
    df["research_id"] == "FAL-006B"
].copy()

arch_stats = arch.groupby("architecture").agg(
    episodes=("episode_id", "count"),
    operational=("operational_success", "sum"),
    end_to_end=("end_to_end_success", "sum")
)

x = np.arange(len(arch_stats))

fig, ax = plt.subplots(figsize=(9, 6))

width = 0.33

a = ax.bar(
    x - width / 2,
    arch_stats["operational"] /
    arch_stats["episodes"] * 100,
    width,
    label="Operational",
    color=GREEN
)

b = ax.bar(
    x + width / 2,
    arch_stats["end_to_end"] /
    arch_stats["episodes"] * 100,
    width,
    label="End-to-end",
    color=BLUE
)

ax.bar_label(a, fmt="%.1f%%", padding=4)
ax.bar_label(b, fmt="%.1f%%", padding=4)

ax.set_xticks(x)
ax.set_xticklabels(arch_stats.index)
ax.set_ylim(0, 115)
ax.set_ylabel("Success rate (%)")
ax.set_title("Matched Architecture Comparison")
ax.legend()

save(fig, "figure_04_architecture_success")


# FIGURE 5: Architecture token consumption

tokens = arch.groupby("architecture")[
    "input_tokens"
].sum(min_count=1).dropna()

fig, ax = plt.subplots(figsize=(9, 6))

bars = ax.bar(
    tokens.index,
    tokens.values / 1_000_000,
    color=[BLUE, ORANGE][:len(tokens)]
)

ax.bar_label(
    bars,
    labels=[
        f"{value:,.0f}"
        for value in tokens.values
    ],
    padding=5
)

ax.set_title("Recorded Architecture Input Consumption")
ax.set_ylabel("Input tokens (millions)")
ax.set_ylim(0, max(tokens.values) / 1_000_000 * 1.2)

fig.text(
    0.5, -0.02,
    "Includes available partial trajectories. "
    "Unrecorded requests may be missing.",
    ha="center",
    fontsize=9
)

save(fig, "figure_05_architecture_tokens")


# FIGURE 6: Operational versus execution reliability

pilot = df[
    df["research_id"] == "FAL-006A"
].copy()

n = len(pilot)

values = [
    int(pilot["operational_success"].eq(True).sum()),
    int(pilot["end_to_end_success"].eq(True).sum())
]

fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(
    ["Operational success", "End-to-end success"],
    values,
    color=[GREEN, BLUE]
)

ax.bar_label(
    bars,
    labels=[f"{v}/{n}" for v in values],
    padding=5
)

ax.set_title("Operational Success vs. Execution Success")
ax.set_ylabel("Successful episodes")
ax.set_ylim(0, n * 1.2)

save(fig, "figure_06_operational_reliability")


print("\n" + "=" * 65)
print("PUBLICATION FIGURES GENERATED")
print("=" * 65)
print("Episodes loaded:", len(df))
print("Output directory:", OUTPUT)
print("Files generated:", len(list(OUTPUT.glob("*"))))
print("No API requests made.")
