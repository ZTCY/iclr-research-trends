#!/usr/bin/env python3
"""
visualize.py — Generate chart images for the ICLR 2026 trend report.

Requires: pip install matplotlib pandas seaborn squarify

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
    import matplotlib.patches as mpatches
    import pandas as pd
    import seaborn as sns
    import numpy as np
    import json
except ImportError:
    print("Missing deps. Run: pip install matplotlib pandas seaborn numpy")
    sys.exit(1)

matplotlib.rcParams["font.family"] = ["DejaVu Sans", "SimHei", "WenQuanYi Micro Hei"]
matplotlib.rcParams["axes.unicode_minus"] = False

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
CHART_DIR = BASE_DIR / "charts"
CHART_DIR.mkdir(exist_ok=True)

sns.set_style("whitegrid")

# ─── Color palette ──────────────────────────────────────────────────────
PALETTE = {
    "LLM_General":                "#3B82F6",  # blue
    "Reinforcement_Learning":     "#10B981",  # green
    "Diffusion_Flow":             "#F59E0B",  # amber
    "Multimodal_VLM":             "#8B5CF6",  # purple
    "Alignment_Safety":           "#EF4444",  # red
    "Reasoning_CoT":              "#EC4899",  # pink
    "Efficient_Inference":        "#06B6D4",  # cyan
    "Interpretability":           "#84CC16",  # lime
    "Agents_ToolUse":             "#F97316",  # orange
    "WorldModels_Video":          "#14B8A6",  # teal
    "Robotics_Embodied":          "#A855F7",  # violet
    "Privacy_Federated":          "#64748B",  # slate
    "3D_Spatial":                 "#D946EF",  # fuchsia
    "Graph_Learning":             "#78716C",  # stone
    "TimeSeries_Forecasting":     "#0EA5E9",  # sky
    "Optimization":               "#FACC15",  # yellow
    "Scientific_ML":              "#22D3EE",  # cyan-light
}

BAR_COLOR = "#4C72B0"
ORAL_COLOR = "#C44E52"


# ═══════════════════════════════════════════════════════════════════════
# Chart 1: Top 25 Keywords (Lollipop — cleaner than bar)
# ═══════════════════════════════════════════════════════════════════════
def chart_top_keywords():
    df = pd.read_csv(DATA_DIR / "iclr2026_keywords.csv").head(25)
    df = df.sort_values("count", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.hlines(df["keyword"], xmin=0, xmax=df["count"], color="#ccc", linewidth=1.5)
    ax.scatter(df["count"], df["keyword"], color=BAR_COLOR, s=80, zorder=3)

    for _, row in df.iterrows():
        ax.text(row["count"] + 5, row["keyword"], f"{int(row['count'])}",
                va="center", fontsize=9, color="#333")

    ax.set_xlabel("Number of papers", fontsize=11)
    ax.set_title("ICLR 2026 — Top 25 Keywords (author-supplied)", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlim(0, df["count"].max() * 1.12)

    fig.tight_layout()
    out = CHART_DIR / "top_keywords.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  OK {out.name}")
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════════
# Chart 2: Thematic Groups — Treemap
# ═══════════════════════════════════════════════════════════════════════
def chart_treemap():
    """Treemap showing thematic group sizes with sub-keyword labels."""
    try:
        import squarify
    except ImportError:
        print("  ⚠ squarify not installed. Run: pip install squarify")
        print("  ⚠ Skipping treemap. Falling back to bar chart.")
        _chart_trend_groups_bar()
        return

    with open(DATA_DIR / "iclr2026_trend_groups.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    groups = data["groups"]
    total = data["total_papers"]

    # Sort by total_keyword_hits descending
    sorted_items = sorted(groups.items(), key=lambda x: -x[1]["total_keyword_hits"])

    sizes = []
    labels = []
    colors = []
    for gid, g in sorted_items:
        hits = g["total_keyword_hits"]
        pct = hits / total * 100
        sizes.append(hits)
        # Two-line label: group name + count/percentage
        labels.append(f"{g['label']}\n{hits} hits ({pct:.1f}%)")
        colors.append(PALETTE.get(gid, "#999"))

    fig, ax = plt.subplots(figsize=(14, 9))
    squarify.plot(
        sizes=sizes,
        label=labels,
        color=colors,
        alpha=0.85,
        text_kwargs={"fontsize": 10, "fontweight": "bold", "color": "white"},
        ax=ax,
    )
    ax.set_title("ICLR 2026 — Thematic Group Treemap", fontsize=14, pad=14)
    ax.axis("off")

    fig.tight_layout()
    out = CHART_DIR / "trend_groups.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  OK {out.name}")
    plt.close(fig)


def _chart_trend_groups_bar():
    """Fallback bar chart if squarify unavailable."""
    df = pd.read_csv(DATA_DIR / "iclr2026_trend_groups.csv")
    df = df.sort_values("keyword_hits", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 9))
    ax.hlines(df["group"], xmin=0, xmax=df["keyword_hits"], color="#ccc", linewidth=1.5)
    ax.scatter(df["keyword_hits"], df["group"], color=BAR_COLOR, s=80, zorder=3)
    ax.set_xlabel("Keyword hit count", fontsize=11)
    ax.set_title("ICLR 2026 — Thematic Group Keyword Hits", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for _, row in df.iterrows():
        ax.text(row["keyword_hits"] + 10, row["group"],
                f"{int(row['keyword_hits'])}", va="center", fontsize=9, color="#333")

    fig.tight_layout()
    out = CHART_DIR / "trend_groups.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  OK {out.name} (fallback bar)")
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════════
# Chart 3: Primary Area Distribution — Donut Chart
# ═══════════════════════════════════════════════════════════════════════
def chart_donut():
    df = pd.read_csv(DATA_DIR / "iclr2026_areas.csv")
    total_papers = df["count"].sum()

    # Top 8 areas + "Other"
    top = df.nlargest(8, "count").copy()
    other_count = total_papers - top["count"].sum()
    other_row = pd.DataFrame([{"area": "Other", "count": other_count, "pct": other_count / total_papers * 100}])
    plot_df = pd.concat([top, other_row], ignore_index=True)

    # Short labels for readability
    short_names = {
        "foundation or frontier models, including LLMs": "Foundation / Frontier Models",
        "applications to computer vision, audio, language, and other modalities": "CV / Audio / Language Apps",
        "generative models": "Generative Models",
        "datasets and benchmarks": "Datasets & Benchmarks",
        "alignment, fairness, safety, privacy, and societal considerations": "Alignment & Safety",
        "reinforcement learning": "Reinforcement Learning",
        "unsupervised, self-supervised, semi-supervised, and supervised representation learning": "Representation Learning",
        "applications to physical sciences (physics, chemistry, biology, etc.)": "Physical Sciences",
    }
    labels = [f"{short_names.get(a, a)}\n{int(c)} ({c/total_papers*100:.1f}%)" for a, c in zip(plot_df["area"], plot_df["count"])]

    donut_colors = [
        "#3B82F6", "#10B981", "#F59E0B", "#8B5CF6",
        "#EF4444", "#EC4899", "#06B6D4", "#84CC16", "#CBD5E1",
    ]

    fig, ax = plt.subplots(figsize=(10, 10))
    wedges, texts = ax.pie(
        plot_df["count"],
        labels=labels,
        colors=donut_colors,
        startangle=90,
        wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
        textprops={"fontsize": 9},
        pctdistance=0.8,
    )

    # Center text
    ax.text(0, 0.06, f"{int(total_papers)}", ha="center", va="center",
            fontsize=28, fontweight="bold", color="#1E293B")
    ax.text(0, -0.08, "accepted papers", ha="center", va="center",
            fontsize=11, color="#64748B")

    ax.set_title("ICLR 2026 — Primary Area Distribution", fontsize=14, pad=20)

    fig.tight_layout()
    out = CHART_DIR / "area_distribution.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  OK {out.name}")
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════════
# Chart 4: Oral Enrichment — Bubble Chart
# ═══════════════════════════════════════════════════════════════════════
def chart_bubble():
    df = pd.read_csv(DATA_DIR / "iclr2026_oral_enrichment.csv")

    # Use top 40 keywords by total count for a meaningful scatter
    df = df.nlargest(40, "total")

    fig, ax = plt.subplots(figsize=(12, 8))

    # Bubble size = total count, x = enrichment, y = total
    sizes = (df["total"] / df["total"].max()) * 800  # scale bubbles
    scatter = ax.scatter(
        df["enrichment"],
        df["total"],
        s=sizes,
        c=df["enrichment"],
        cmap="YlOrRd",
        alpha=0.7,
        edgecolors="white",
        linewidth=0.5,
        zorder=3,
    )

    # Label bubbles
    for _, row in df.iterrows():
        ax.annotate(
            row["keyword"],
            (row["enrichment"], row["total"]),
            fontsize=7.5,
            ha="center",
            va="bottom",
            alpha=0.85,
        )

    # Reference lines
    ax.axvline(1.0, color="gray", linestyle="--", linewidth=1, alpha=0.5, label="No enrichment (1.0x)")

    ax.set_xlabel("Oral Enrichment (Oral rate / Poster rate)", fontsize=11)
    ax.set_ylabel("Total keyword appearances", fontsize=11)
    ax.set_title("ICLR 2026 — Keyword Popularity vs. Oral Enrichment", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Colorbar
    cbar = fig.colorbar(scatter, ax=ax, shrink=0.6, pad=0.02)
    cbar.set_label("Enrichment", fontsize=10)

    # Size legend
    for s_val, s_label in [(20, "20 hits"), (100, "100 hits"), (400, "400 hits")]:
        ax.scatter([], [], s=(s_val / df["total"].max()) * 800,
                   c="gray", alpha=0.5, edgecolors="white", linewidth=0.5,
                   label=s_label)
    ax.legend(loc="upper right", fontsize=8, framealpha=0.8)

    fig.tight_layout()
    out = CHART_DIR / "oral_enrichment.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  OK {out.name}")
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════════
# Chart 5: Top 50 Keywords — Lollipop (cleaner than bar)
# ═══════════════════════════════════════════════════════════════════════
def chart_top50_lollipop():
    df = pd.read_csv(DATA_DIR / "iclr2026_keywords.csv").head(50)
    df = df.sort_values("count", ascending=True)

    fig, ax = plt.subplots(figsize=(12, 12))
    ax.hlines(df["keyword"], xmin=0, xmax=df["count"], color="#e0e0e0", linewidth=1.2)
    ax.scatter(df["count"], df["keyword"], color=BAR_COLOR, s=50, zorder=3)

    for _, row in df.iterrows():
        ax.text(row["count"] + 3, row["keyword"], f"{int(row['count'])}",
                va="center", fontsize=7.5, color="#555")

    ax.set_xlabel("Keyword appearances", fontsize=11)
    ax.set_title("ICLR 2026 — Top 50 Keywords", fontsize=13, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlim(0, df["count"].max() * 1.10)

    fig.tight_layout()
    out = CHART_DIR / "top50_keywords_vbar.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  OK {out.name}")
    plt.close(fig)


# ─── Run all ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating charts...\n")
    chart_top_keywords()       # 1. Lollipop (top 25)
    chart_treemap()            # 2. Treemap (thematic groups) — replaces bar
    chart_donut()              # 3. Donut (area distribution) — replaces bar
    chart_bubble()             # 4. Bubble (oral enrichment) — replaces bar
    chart_top50_lollipop()     # 5. Lollipop (top 50)
    print("\nDone. Charts saved to:", CHART_DIR)
