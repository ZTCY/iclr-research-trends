# ICLR Research Trends

<p align="center">
  <img src="charts/iclr2027_area_distribution.png" width="92%" alt="ICLR 2027 primary areas" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Stars-1-black?logo=github&logoColor=white" alt="Stars">
  <img src="https://img.shields.io/badge/Python-3.11%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-orange" alt="License">
  <img src="https://github.com/ZTCY/iclr-research-trends/actions/workflows/update-iclr2027.yml/badge.svg" alt="ICLR 2027 updater">
</p>

Accepted-paper analysis for **ICLR 2024–2026**, plus a continuously refreshed view
of the public **ICLR 2027** submission record from OpenReview.

📊 **[Open the interactive dashboard](https://ztcy.github.io/iclr-research-trends/)** | 📋 **[Data](data/)** | 🧾 **[Latest ICLR 2027 snapshot](data/iclr2027_snapshot.md)** | 🔗 **[GitHub](https://github.com/ZTCY/iclr-research-trends)**

---

## ICLR 2027 live tracker

The 2027 report is generated from the public
[`nielsr/iclr-2027-reviews`](https://huggingface.co/datasets/nielsr/iclr-2027-reviews)
data pack, which mirrors public OpenReview submissions, reviews, and replies
under CC BY 4.0. Counts and source revisions are generated automatically below.

<!-- ICLR2027:START -->
_Last refreshed from the public OpenReview pack: **2026-12-04 20:23 HKT**._

| Snapshot status | Count |
| --- | ---: |
| Withdrawn Submission | 7,286 |
| Submission | 33,272 |
| Desk Rejected Submission | 2,204 |

**Analysis population:** active submissions (33,272 papers). **Public records:** 42,762. **Phase:** `pre_decision`.

ICLR 2027 final decisions are scheduled for 2026-12-16. Until decision venue labels appear, this report analyzes active submissions rather than accepted papers.
<!-- ICLR2027:END -->

> [!IMPORTANT]
> ICLR 2027 final decisions are scheduled for **2026-12-16**. Until accepted
> decision labels appear in OpenReview, the ICLR 2027 charts describe **active
> submissions**, not accepted papers. The updater checks each refresh and
> switches its analysis population automatically when decisions become public.

<p align="center">
  <img src="charts/iclr2027_top25_keywords.png" width="92%" alt="ICLR 2027 top author keywords" />
</p>

The GitHub Actions workflow refreshes the derived data and charts every six
hours. Exact counts, source revision, licensing, and the current decision phase
are recorded in [`data/iclr2027_metadata.json`](data/iclr2027_metadata.json).

### ICLR 2027 charts

| Primary areas | Thematic groups |
|---|---|
| <img src="charts/iclr2027_area_distribution.png" alt="ICLR 2027 primary areas" /> | <img src="charts/iclr2027_trend_groups.png" alt="ICLR 2027 thematic groups" /> |

The current snapshot shows the largest thematic clusters as LLMs, reinforcement
learning, agents/tool use, diffusion/flow models, efficient inference, and
interpretability. These are keyword-hit counts and may overlap across papers.

The comparison file
[`data/iclr2027_vs_iclr2026_groups.csv`](data/iclr2027_vs_iclr2026_groups.csv)
compares 2027 active submissions with 2026 accepted papers on a
keyword-hits-per-100-papers basis. It is useful for directional exploration,
not a like-for-like acceptance analysis.

---

## Charts Overview

The dashboard now exposes fixed ICLR 2025 and 2026 accepted-paper views, alongside
the live 2027 submission tracker.

### ICLR 2025 accepted-paper baseline

<p align="center">
  <img src="charts/iclr2025_top25_keywords.png" width="92%" alt="ICLR 2025 top author keywords" />
</p>

The 2025 baseline contains 3,703 accepted papers: 213 Oral, 380 Spotlight, and
3,110 Poster. Its source is the OpenReview-derived
[`ai-conferences/ICLR2025`](https://huggingface.co/datasets/ai-conferences/ICLR2025)
dataset. The repository commits only derived aggregates and charts. The
dashboard also includes a 2025-vs-2026 thematic comparison normalized per 100
accepted papers.

The **History** tab is the global time-series view: it compares normalized
theme intensity across 2024, 2025, 2026, and 2027 and highlights the biggest
risers and cooling themes.

### ICLR 2024 accepted-paper baseline

<p align="center">
  <img src="charts/iclr2024_top25_keywords.png" width="92%" alt="ICLR 2024 top author keywords" />
</p>

The 2024 baseline contains 2,260 accepted papers with the same normalized
analysis used across the other years.

### ICLR 2026 accepted papers

<p align="center">
  <img src="charts/keyword_wordcloud.png" width="60%" />
</p>

<p align="center"><em>Keyword frequency word cloud</em></p>

---

## Quick Takeaways

### Research Trend Groups (Treemap)

<p align="center">
  <img src="charts/trend_groups.png" width="90%" />
</p>

Thematic grouping of related keywords into 16 major research tracks. Area size represents total keyword hits within each group.

| Rank | Topic | Keyword Hits | Key Signals |
|:----:|-------|----------:|------|
| 1 | 🔥 LLM (General) | 998 | Still dominant but shifting toward depth over architecture |
| 2 | 🚀 Reinforcement Learning & RLHF | 552 | RLHF / preference learning is the hottest sub-area |
| 3 | 🔥 Diffusion & Flow Models | 409 | Flow matching is replacing DDPM as the default |
| 4 | 📈 Multimodal / VLM | 331 | Moving from modality stitching to native unified intelligence |
| 5 | 📈 Alignment / Safety | 243 | From academic curiosity to engineering necessity |
| 6 | 🔥 Reasoning / Test-Time Scaling | 218 | The hottest *incremental* direction — near-zero two years ago |
| 7 | ⚡ Efficient Training & Inference | 195 | Quantization, speculative decoding, MoE |
| 8 | 🧠 Interpretability | 169 | Mechanistic interpretability becomes a standalone track |
| 9 | 🚀 Agents / Tool Use | 152 | From novel concept to stable track |
| 10 | 🌍 World Models / Video | 104 | Still emerging (~2% coverage) — not yet red ocean |

### Most Oral-Enriched Keywords (reviewer favorites)

| Keyword | Enrichment |
|---------|-----------:|
| mamba | 6.84x |
| pre-training | 5.70x |
| optimal control | 5.70x |
| expressivity | 5.70x |
| scaling laws | 4.80x |
| agents | 4.34x |
| generative modeling | 4.34x |
| optimal transport | 4.15x |

→ **Methodological depth beats application breadth** with reviewers.

### Oral Enrichment Bubble Chart

<p align="center">
  <img src="charts/oral_enrichment.png" width="90%" />
</p>

Keywords plotted by total appearances (y-axis) vs. oral enrichment ratio (x-axis). Bubble size represents frequency. Higher enrichment indicates reviewer preference for oral presentation.

**Key insight:** Keywords in the upper-right quadrant (high frequency + high enrichment) represent both popular and prestigious research directions — scaling laws, agents, and generative modeling stand out.

### Top 25 Keywords

<p align="center">
  <img src="charts/top25_keywords.png" width="90%" />
</p>

The most frequent keywords across all 5,356 papers. LLM-related terms dominate, followed by reinforcement learning and diffusion/flow models.

---

## Repository Structure

```
iclr-research-trends/
├── README.md                  ← You are here
├── LICENSE                    ← MIT
├── .github/workflows/
│   └── update-iclr2027.yml    ← Six-hour scheduled refresh
├── data/
│   ├── iclr2025_keywords.csv           ← ICLR 2025 author keywords
│   ├── iclr2025_areas.csv              ← ICLR 2025 primary areas
│   ├── iclr2025_oral_enrichment.csv    ← ICLR 2025 Oral vs non-Oral keywords
│   ├── iclr2025_metadata.json          ← ICLR 2025 source revision
│   ├── iclr2025_snapshot.md            ← ICLR 2025 accepted-paper snapshot
│   ├── iclr2024_keywords.csv           ← ICLR 2024 author keywords
│   ├── iclr2024_areas.csv              ← ICLR 2024 primary areas
│   ├── iclr2024_oral_enrichment.csv    ← ICLR 2024 Oral vs non-Oral keywords
│   ├── iclr2024_metadata.json          ← ICLR 2024 source revision
│   ├── iclr2024_snapshot.md            ← ICLR 2024 accepted-paper snapshot
│   ├── iclr2026_keywords.csv           ← Keyword frequency table (top 200)
│   ├── iclr2026_areas.csv              ← Primary area distribution
│   ├── iclr2026_oral_enrichment.csv    ← Oral vs Poster keyword enrichment
│   ├── iclr2027_keywords.csv           ← Live public-record keyword counts
│   ├── iclr2027_areas.csv              ← Live primary-area distribution
│   ├── iclr2027_trend_groups.csv       ← Live thematic grouping
│   ├── iclr2027_metadata.json          ← Source revision and phase
│   ├── iclr2027_snapshot.md            ← Human-readable current snapshot
│   └── iclr2026_trend_groups.json      ← Thematic group definitions + counts
├── scripts/
│   ├── analyze.py             ← Main analysis script (keyword extraction + grouping)
│   ├── analyze_iclr_archive.py ← Build fixed ICLR 2024/2025 baselines
│   ├── update_iclr2027.py     ← Download and analyze the latest public pack
│   ├── trend_taxonomy.py      ← Shared keyword-to-theme mapping
│   └── visualize.py           ← Generate charts (matplotlib + AntV)
└── charts/
    ├── top25_keywords.png     ← Top 25 keyword bar chart
    ├── trend_groups.png       ← Thematic group treemap
    ├── area_distribution.png  ← Primary area donut chart
    ├── oral_enrichment.png    ← Oral enrichment bubble chart
    └── keyword_wordcloud.png  ← Keyword frequency word cloud
```

## Data Source

- **Raw dataset**: [DmytroLopushanskyy/iclr2026-affiliations](https://github.com/DmytroLopushanskyy/iclr2026-affiliations) — 5,356 ICLR 2026 accepted papers with PDF-derived affiliations, author-supplied keywords, and OpenReview primary areas.
- **Conference**: ICLR 2026, 5,356 accepted papers out of ~15,700 submissions (34.1% acceptance rate).
- **ICLR 2027 live pack**: [nielsr/iclr-2027-reviews](https://huggingface.co/datasets/nielsr/iclr-2027-reviews) — public submissions, reviews, and replies mirrored from OpenReview under CC BY 4.0 and refreshed every six hours.
- **ICLR 2025 accepted papers**: [ai-conferences/ICLR2025](https://huggingface.co/datasets/ai-conferences/ICLR2025) — 3,703 accepted papers with author keywords, primary areas, and presentation types derived from OpenReview.
- **ICLR 2024 accepted papers**: [ai-conferences/ICLR2024](https://huggingface.co/datasets/ai-conferences/ICLR2024) — 2,260 accepted papers with author keywords, primary areas, and presentation types derived from OpenReview.

## Reproduce

```bash
# 1. Clone this repo + the data source
git clone https://github.com/ZTCY/iclr-research-trends.git
cd iclr-research-trends
git clone --depth 1 https://github.com/DmytroLopushanskyy/iclr2026-affiliations.git _source

# 2. Install dependencies
pip install pandas matplotlib seaborn squarify adjustText wordcloud

# 3. Run analysis
python scripts/analyze.py
python scripts/analyze_iclr_archive.py --year 2024
python scripts/analyze_iclr_archive.py --year 2025

# 4. Generate charts
python scripts/visualize.py

# 5. Refresh the ICLR 2027 public-record snapshot
python scripts/update_iclr2027.py
```

The ICLR 2027 updater downloads the source parquet into the git-ignored
`_source/` directory. Only derived CSV/JSON/Markdown and charts are committed.

## Methodology

1. **Keyword extraction**: Author-supplied keywords from the ICLR 2026 submission form (semicolon-separated), lowercased and stripped.
2. **Thematic grouping**: Related keywords manually grouped into 16 thematic clusters (e.g., "LLM" merges "large language models", "llm", "llms", etc.).
3. **Oral enrichment**: For each keyword, computed the ratio of its appearance rate in Oral papers vs. Poster papers. Higher enrichment → reviewers value this direction more.
4. **Visualization**: Charts generated using matplotlib (bubble chart) and AntV API (treemap, donut, bar chart, word cloud) for publication-quality output.
5. **ICLR 2027 status handling**: Before decisions, 2027 statistics use records
   whose status is `Submission`, excluding withdrawals and desk rejections.
   Once OpenReview exposes accepted decision venues, the updater switches to
   the accepted population automatically.

## Citation

If you use this analysis, please cite both this repository and the original data source:

```bibtex
@misc{iclr-research-trends,
  title={ICLR 2026 Research Trends: Keyword Frequency and Topic Analysis},
  author={ZTCY},
  year={2026},
  url={https://github.com/ZTCY/iclr-research-trends}
}

@misc{iclr2026-affiliations,
  title={ICLR 2026 Institutional Affiliations Dataset},
  author={Lopushanskyy, Dmytro},
  year={2026},
  url={https://github.com/DmytroLopushanskyy/iclr2026-affiliations}
}

@misc{iclr2027-reviews,
  title={ICLR 2027 OpenReview Reviews},
  author={Niels Rogge and contributors},
  year={2026},
  url={https://huggingface.co/datasets/nielsr/iclr-2027-reviews}
}
```

## License

MIT — see [LICENSE](LICENSE).
