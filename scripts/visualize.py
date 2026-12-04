"""ICLR 2026 — Oral Enrichment Bubble Chart (Beautified)"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from adjustText import adjust_text

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHART_DIR = os.path.join(BASE_DIR, "charts")

def chart_bubble():
    df = pd.read_csv(os.path.join(DATA_DIR, "iclr2026_oral_enrichment.csv"))
    df = df.nlargest(40, "total").copy()

    fig, ax = plt.subplots(figsize=(14, 10), facecolor="#F5F5F5")
    ax.set_facecolor("#F5F5F5")

    # Bubble size
    sizes = (df["total"] / df["total"].max()) * 900 + 60

    # Scatter with custom colormap (warm: yellow → orange → red → purple)
    scatter = ax.scatter(
        df["enrichment"],
        df["total"],
        s=sizes,
        c=df["enrichment"],
        cmap="YlOrRd",
        alpha=0.72,
        edgecolors="white",
        linewidth=0.8,
        zorder=3,
    )

    # Colorbar
    cbar = fig.colorbar(scatter, ax=ax, shrink=0.75, aspect=28, pad=0.02)
    cbar.set_label("Enrichment", fontsize=11, color="#333333", labelpad=8)
    cbar.ax.yaxis.set_tick_params(color="#999999")
    cbar.outline.set_edgecolor("#CCCCCC")
    plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color="#555555", fontsize=9)

    # Labels — skip very dense bottom-left area to avoid clutter
    texts = []
    for _, row in df.iterrows():
        # Skip labels in the dense lower-left region
        if row["total"] < 30 and row["enrichment"] < 1.7:
            continue
        txt = ax.text(
            row["enrichment"], row["total"], row["keyword"],
            fontsize=9, fontweight="medium", color="#1a1a1a",
            ha="center", va="center",
            zorder=4,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="#FFFFFF",
                      edgecolor="none", alpha=0.65),
        )
        texts.append(txt)

    adjust_text(texts,
                 force_text=(0.35, 0.55),
                 force_points=(0.15, 0.25),
                 expand_points=(1.6, 1.8),
                 lim=800,
                 arrowprops=dict(arrowstyle="-", color="#AAAAAA", lw=0.6,
                                 connectionstyle="arc3,rad=0.15"))

    # Grid & spines
    ax.grid(True, linestyle="--", alpha=0.35, color="#BBBBBB", linewidth=0.6)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax.spines[spine].set_color("#CCCCCC")
        ax.spines[spine].set_linewidth(0.8)

    # Reference line at enrichment = 1.0
    ax.axvline(x=1.0, color="#999999", linestyle=":", linewidth=1.0, alpha=0.5, zorder=1)
    ax.text(1.01, ax.get_ylim()[1] * 0.97, "No enrichment (1.0×)",
            fontsize=8, color="#888888", style="italic")

    # Axis labels
    ax.set_xlabel("Oral Enrichment (Oral rate / Poster rate)",
                   fontsize=12, fontweight="bold", color="#333333", labelpad=10)
    ax.set_ylabel("Total Keyword Appearances",
                   fontsize=12, fontweight="bold", color="#333333", labelpad=10)

    # Title
    ax.set_title("ICLR 2026 — Keyword Popularity vs. Oral Enrichment",
                 fontsize=15, fontweight="bold", color="#333333", pad=16)

    # Legend — bubble size reference
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#AAAAAA',
               markersize=np.sqrt(20), markeredgecolor='white', markeredgewidth=0.5,
               label='20 hits'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#AAAAAA',
               markersize=np.sqrt(100), markeredgecolor='white', markeredgewidth=0.5,
               label='100 hits'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#AAAAAA',
               markersize=np.sqrt(400), markeredgecolor='white', markeredgewidth=0.5,
               label='400 hits'),
    ]
    leg = ax.legend(handles=legend_elements, loc='upper right', frameon=True,
                    fontsize=9, title_fontsize=10,
                    edgecolor="#DDDDDD", fancybox=True, shadow=False)
    leg.get_frame().set_facecolor("#FAFAFA")
    leg.get_frame().set_alpha(0.95)
    plt.setp(leg.get_title(), color="#444444")

    fig.tight_layout()
    out = os.path.join(CHART_DIR, "oral_enrichment.png")
    fig.savefig(out, dpi=170, bbox_inches="tight", facecolor="#F5F5F5")
    print(f"  OK {out}")
    plt.close(fig)


if __name__ == "__main__":
    chart_bubble()
