#!/usr/bin/env python3
"""
visualize.py — Generate chart images for the ICLR 2026 trend report.

Requires: pip install matplotlib pandas seaborn

Usage:
    python visualize.py
    → produces PNGs in ../charts/
"""

import sys
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")  # non-interactive backend for headless
    import matplotlib.pyplot as plt
    import pandas as pd
    import seaborn as sns
except ImportError:
    print("Missing deps. Run: pip install matplotlib pandas seaborn")
    sys.exit(1)

matplotlib.rcParams["font.family"] = ["DejaVu Sans", "SimHei", "WenQuanYi Micro Hei"]
matplotlib.rcParams["axes.unicode_minus"] = False

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
CHART_DIR = BASE_DIR / "charts"
CHART_DIR.mkdir(exist_ok=True)

sns.set_style("whitegrid")
COLORS = ["#4C72B0", "#55A868", "#C44E52", "#8172B3", "#CCB974", "#64B5CD"]
BAR_COLOR = "#4C72B0"
ORAL_COLOR = "#C44E52"

# ─── Chart 1: Top 25 Keywords ──────────────────────────────────────────
def chart_top_keywords():
    df = pd.read_csv(DATA_DIR / "iclr2026_keywords.csv").head(25)
    df = df.sort_values("count")

    fig, ax = plt.subplots(figsize=(10, 8))
    bars = ax.barh(df["keyword"], df["count"], color=BAR_COLOR, height=0.7)
    ax.set_xlabel("Number of papers", fontsize=11)
    ax.set_title("ICLR 2026 — Top 25 Keywords (author-supplied)", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Annotate values
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 5, bar.get_y() + bar.get_height() / 2,
                f"{int(w)}", va="center", fontsize=9, color="#333")

    fig.tight_layout()
    out = CHART_DIR / "top_keywords.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  ✔ {out.name}")
    plt.close(fig)


# ─── Chart 2: Thematic Groups ───────────────────────────────────────────
def chart_trend_groups():
    df = pd.read_csv(DATA_DIR / "iclr2026_trend_groups.csv")
    df = df.sort_values("keyword_hits")

    # Extract icon from label for coloring (optional)
    fig, ax = plt.subplots(figsize=(10, 9))
    bars = ax.barh(df["group"], df["keyword_hits"], color=BAR_COLOR, height=0.65)
    ax.set_xlabel("Keyword hit count", fontsize=11)
    ax.set_title("ICLR 2026 — Thematic Group Keyword Hits", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 10, bar.get_y() + bar.get_height() / 2,
                f"{int(w)}", va="center", fontsize=9, color="#333")

    fig.tight_layout()
    out = CHART_DIR / "trend_groups.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  ✔ {out.name}")
    plt.close(fig)


# ─── Chart 3: Primary Area Distribution ────────────────────────────────
def chart_areas():
    df = pd.read_csv(DATA_DIR / "iclr2026_areas.csv")
    df = df.sort_values("count")

    fig, ax = plt.subplots(figsize=(10, 9))
    bars = ax.barh(df["area"], df["count"], color=BAR_COLOR, height=0.65)
    ax.set_xlabel("Number of papers", fontsize=11)
    ax.set_title("ICLR 2026 — Primary Area Distribution", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 10, bar.get_y() + bar.get_height() / 2,
                f"{int(w)}", va="center", fontsize=9, color="#333")

    fig.tight_layout()
    out = CHART_DIR / "area_distribution.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  ✔ {out.name}")
    plt.close(fig)


# ─── Chart 4: Oral Enrichment (top 20) ───────────────────────────────
def chart_oral_enrichment():
    df = pd.read_csv(DATA_DIR / "iclr2026_oral_enrichment.csv").head(20)
    df = df.sort_values("enrichment")

    fig, ax = plt.subplots(figsize=(10, 7))
    bars = ax.barh(df["keyword"], df["enrichment"], color=ORAL_COLOR, height=0.65)
    ax.set_xlabel("Enrichment (Oral rate / Poster rate)", fontsize=11)
    ax.set_title("ICLR 2026 — Oral Enrichment (top 20)", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.axvline(1.0, color="gray", linestyle="--", linewidth=1)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.1, bar.get_y() + bar.get_height() / 2,
                f"{w:.2f}x", va="center", fontsize=9, color="#333")

    fig.tight_layout()
    out = CHART_DIR / "oral_enrichment.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  ✔ {out.name}")
    plt.close(fig)


# ─── Chart 5: Keyword frequency (top 50, vertical, for report) ───────
def chart_top50_vbar():
    df = pd.read_csv(DATA_DIR / "iclr2026_keywords.csv").head(50)
    df = df.sort_values("count")

    fig, ax = plt.subplots(figsize=(12, 10))
    bars = ax.barh(df["keyword"], df["count"], color=BAR_COLOR, height=0.6)
    ax.set_xlabel("Keyword appearances", fontsize=11)
    ax.set_title("ICLR 2026 — Top 50 Keywords", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 3, bar.get_y() + bar.get_height() / 2,
                f"{int(w)}", va="center", fontsize=8, color="#333")

    fig.tight_layout()
    out = CHART_DIR / "top50_keywords_vbar.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  ✔ {out.name}")
    plt.close(fig)


# ─── Run all ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating charts...\n")
    chart_top_keywords()
    chart_trend_groups()
    chart_areas()
    chart_oral_enrichment()
    chart_top50_vbar()
    print("\nDone. Charts saved to:", CHART_DIR)
