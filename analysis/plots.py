"""Render the figures in the report from the committed aggregate CSV files."""
from statistics import mean

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from .metrics import ROOT, load, metrics, paired

INK, BLUE, TEAL, AMBER = "#142D49", "#1766B0", "#007A71", "#B54D20"


def frame(title, subtitle, ylabel):
    fig, ax = plt.subplots(figsize=(11, 5.3))
    fig.subplots_adjust(left=.095, right=.964, top=.72, bottom=.16)
    fig.text(.045, .88, title, fontsize=20, color=INK, weight="bold")
    fig.text(.046, .81, subtitle, fontsize=12, color="#405671")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE7ED")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=INK, labelsize=11)
    ax.set_ylabel(ylabel, color=INK, fontsize=11, labelpad=10)
    return fig, ax


def split_plot():
    fig, ax = frame("Positive F1 across two test splits",
                    "Each dot is one training run. The two splits use different test functions.",
                    "Positive-class F1")
    for table, label, color in [("mixed", "Random", BLUE), ("grouped", "By commit", AMBER)]:
        runs = load(table)
        scores = [metrics(r)["f1"] for r in runs]
        ax.scatter([int(r["seed"]) for r in runs], scores, s=70, color=color,
                   label=f"{label} (mean {mean(scores):.2%})")
    ax.set(ylim=(.54, .66), xticks=range(11, 21), xlabel="Training seed")
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(.5, 1.17))
    return fig


def stability_plot():
    fig, ax = frame("How often did a function receive a positive label?",
                    "The same 2,236 functions were scored by ten checkpoints. Each function appears once.",
                    "Number of functions")
    rows = load("stability")
    for label, offset, color in [(0, -.19, AMBER), (1, .19, TEAL)]:
        group = [r for r in rows if int(r["label"]) == label]
        bars = ax.bar([int(r["positive_calls"]) + offset for r in group],
                      [int(r["functions"]) for r in group],
                      width=.36, color=color, label=f"Dataset label {label}")
        ax.bar_label(bars, padding=3, color=INK, fontsize=9)
    ax.set(xticks=range(11), ylim=(0, 455), xlabel="Positive predictions out of ten")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(.2, 1))
    return fig


def pair_plot():
    rows = load("primevul")
    seeds = [int(r["seed"]) for r in rows]
    base, comparator, _ = zip(*(paired(r) for r in rows))
    fig, ax = frame("Pair ordering improved in all nine recorded runs",
                    "274 test pairs per run. Ties count as unsuccessful orderings.",
                    "Correctly ordered pairs")
    ax.vlines(seeds, base, comparator, color="#B3CAD8", linewidth=3)
    for scores, label, color in [(base, "Original", BLUE), (comparator, "Comparator", TEAL)]:
        ax.scatter(seeds, scores, s=75, color=color, zorder=3,
                   label=f"{label} (mean {mean(scores):.2%})")
    ax.set(xticks=seeds, ylim=(.44, .80), xlabel="Training seed")
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(.5, 1.17))
    return fig


if __name__ == "__main__":
    folder = ROOT / "assets" / "charts"
    folder.mkdir(exist_ok=True, parents=True)
    for name, plot in [("split", split_plot), ("stability", stability_plot), ("pairs", pair_plot)]:
        figure = plot()
        figure.savefig(folder / f"{name}.png", dpi=160)
        plt.close(figure)
