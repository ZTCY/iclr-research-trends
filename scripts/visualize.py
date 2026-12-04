"""Render the charts for the ICLR 2026 accepted-paper dataset."""

from pathlib import Path

import pandas as pd
from wordcloud import WordCloud

from chart_style import COLORS, save_horizontal_bar

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"


def main():
    paper_count = pd.read_json(DATA_DIR / "iclr2026_trend_groups.json", typ="series")["total_papers"]
    source = f"iclr2026-affiliations · revision aaba2cfc · {paper_count:,} accepted papers"
    charts = [
        ("areas", "area", "count", 12, "Top 12 primary areas", "area_distribution.png", "Papers"),
        ("trend_groups", "group", "keyword_hits", 16, "Thematic keyword groups", "trend_groups.png", "Keyword hits"),
        ("keywords", "keyword", "count", 25, "Top 25 author keywords", "top25_keywords.png", "Papers"),
        ("oral_enrichment", "keyword", "enrichment", 20, "Oral-enriched keywords", "oral_enrichment.png",
         "Oral / non-Oral keyword prevalence (×)"),
    ]
    for table, label, value, limit, title, image, unit in charts:
        rows = pd.read_csv(DATA_DIR / f"iclr2026_{table}.csv").head(limit)
        save_horizontal_bar(
            rows[label].tolist(), rows[value].tolist(), f"ICLR 2026 · {title}",
            source, CHART_DIR / image, xlabel=unit, ratio=value == "enrichment",
        )
    keywords = pd.read_csv(DATA_DIR / "iclr2026_keywords.csv")
    WordCloud(
        width=1200, height=700, background_color=COLORS["surface"], random_state=42,
        color_func=lambda *args, **kwargs: COLORS["accent"],
    ).generate_from_frequencies(dict(zip(keywords["keyword"], keywords["count"]))).to_file(
        str(CHART_DIR / "keyword_wordcloud.png")
    )


if __name__ == "__main__":
    main()
