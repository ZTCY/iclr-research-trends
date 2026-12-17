"""Shared rendering defaults for the published ICLR charts."""

import re
import textwrap
from itertools import accumulate
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator

CSS = (Path(__file__).resolve().parent.parent / "assets/styles.css").read_text(encoding="utf-8")
COLORS = dict(re.findall(r"--([a-z-]+):\s*(#[0-9a-fA-F]{6})\s*;", CSS))


def save_horizontal_bar(labels, values, title, source, output, *, xlabel="Papers", ratio=False):
    names = [textwrap.fill(str(label), width=35) for label in labels]
    row_heights = [0.17 * (name.count("\n") + 1) + 0.12 for name in names]
    row_edges = list(accumulate(row_heights, initial=0))
    row_centers = [(start + end) / 2 for start, end in zip(row_edges, row_edges[1:])]
    height = max(3.4, 1.6 + row_edges[-1])
    with plt.rc_context({
        "font.family": "DejaVu Sans",
        "text.color": COLORS["ink"],
        "axes.labelcolor": COLORS["muted"],
        "xtick.color": COLORS["muted"],
        "ytick.color": COLORS["ink"],
    }):
        fig, axis = plt.subplots(figsize=(10, height), facecolor=COLORS["surface"])
        axis.set_facecolor(COLORS["surface"])
        bars = axis.barh(row_centers, values, color=COLORS["accent"], height=0.19)
        value_labels = [f"{value:.2f}×" if ratio else f"{value:,.0f}" for value in values]
        axis.bar_label(bars, labels=value_labels, padding=4, fontsize=9)
        axis.set_yticks(row_centers, names, fontsize=10)
        axis.set_ylim(max(row_edges[-1], 0.29), 0)
        axis.set_xlim(0, max(1, max(values, default=0)) * 1.15)
        axis.set_xlabel(xlabel, fontsize=10, labelpad=8)
        axis.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=not ratio))
        axis.xaxis.set_major_formatter(FuncFormatter(
            lambda value, _: f"{value:.2f}".rstrip("0").rstrip(".") if ratio else f"{value:,.0f}"
        ))
        axis.tick_params(axis="both", length=0, pad=5)
        axis.grid(axis="x", color=COLORS["line"], linewidth=0.8)
        axis.set_axisbelow(True)
        for spine in axis.spines.values():
            spine.set_visible(False)
        if ratio:
            axis.axvline(1, linestyle="--", color=COLORS["muted"], linewidth=1)
        fig.text(0.04, 1 - 0.25 / height, title, fontsize=16, fontweight="bold", va="top")
        fig.text(0.04, 1 - 0.60 / height, source, fontsize=9, color=COLORS["muted"], va="top")
        fig.tight_layout(rect=(0.02, 0.02, 0.98, 1 - 0.88 / height))
        fig.savefig(output, dpi=160)
        plt.close(fig)
