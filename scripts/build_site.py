#!/usr/bin/env python3
"""Build the static dashboard payload from committed trend data."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SITE_DATA_DIR = ROOT / "site" / "data"
REPORT_PATH = SITE_DATA_DIR / "report.json"


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def groups_as_rows(payload: dict) -> list[dict]:
    rows = []
    if payload["total_papers"] <= 0:
        raise ValueError("Theme counts require a nonempty analysis population")
    for group_id, group in payload["groups"].items():
        if group["total_keyword_hits"] != sum(group["keywords"].values()):
            raise ValueError(f"Inconsistent keyword hits for {group_id}")
        rows.append(
            {
                "id": group_id,
                "label": group["label"],
                "hits": group["total_keyword_hits"],
                "keywords": [
                    {"keyword": keyword, "count": count}
                    for keyword, count in list(group.get("keywords", {}).items())[:5]
                ],
            }
        )
    return sorted(rows, key=lambda row: row["hits"], reverse=True)


def build_global_trends(years: dict) -> dict:
    year_order = ["2024", "2025", "2026", "2027"]
    indexes: dict[str, dict] = {}
    for year in year_order:
        indexes[year] = {
            group["id"]: group for group in years[year]["groups"]
        }

    all_group_ids = sorted(
        {
            group_id
            for year in year_order
            for group_id in indexes[year]
        }
    )
    series = []
    for style_index, group_id in enumerate(all_group_ids):
        label = next(
            (
                indexes[year][group_id]["label"]
                for year in reversed(year_order)
                if group_id in indexes[year]
            ),
            group_id,
        )
        rates = {}
        for year in year_order:
            group = indexes[year].get(group_id)
            rates[year] = (
                round(100 * group["hits"] / years[year]["paperCount"], 2)
                if group
                else 0.0
            )
        series.append(
            {
                "id": group_id,
                "label": label,
                "styleIndex": style_index,
                "rates": rates,
                "delta": round(rates[year_order[-1]] - rates[year_order[0]], 2),
            }
        )

    movers = sorted(series, key=lambda item: item["delta"], reverse=True)
    return {
        "years": [
            {
                "year": year,
                "label": years[year]["label"],
                "phase": years[year]["phase"],
                "population": years[year]["population"],
                "paperCount": years[year]["paperCount"],
            }
            for year in year_order
        ],
        "series": sorted(series, key=lambda item: item["rates"][year_order[-1]], reverse=True),
        "risers": [item for item in movers if item["delta"] > 0][:5],
        "fallers": [item for item in reversed(movers) if item["delta"] < 0][:5],
        "caveat": "Keyword hits per 100 accepted papers in each edition.",
        "changeYears": [int(year_order[0]), int(year_order[-1])],
    }


def build_readme_chart(years: dict) -> None:
    """Plot the actual analysis sample for each edition."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(12, 3.25), facecolor="#112639")
    fig.text(.05, .79, "OPENREVIEW   /   2024–2027", color="#92e0ed", weight="bold", fontsize=11)
    fig.text(.05, .51, "ICLR Research Trends", color="white", weight="bold", fontsize=28)
    fig.text(.05, .34, "Author keywords and themes in accepted papers", color="#cfdee8", fontsize=13)
    fig.text(.05, .13, "Explore the dashboard  →", color="#92e0ed", weight="bold", fontsize=12)
    fig.text(.59, .79, "ACCEPTED PAPERS IN SAMPLE", color="#cfdee8", weight="bold", fontsize=10)
    ax = fig.add_axes([.59, .12, .35, .59], frameon=False)
    counts = [entry["paperCount"] for entry in years.values()]
    ax.barh(list(years), counts, height=.50, color=["#5293af"] * (len(years) - 1) + ["#92e0ed"])
    ax.set_xlim(0, max(counts) * 1.35)
    ax.invert_yaxis()
    ax.set_axis_off()
    for i, (year, count) in enumerate(zip(years, counts)):
        ax.text(-.03, i, year, transform=ax.get_yaxis_transform(), ha="right", va="center", color="white", fontsize=11)
        ax.annotate(f"{count:,}", (count, i), xytext=(7, 0), textcoords="offset points",
                    va="center", color="white", fontsize=11, weight="bold")
    fig.savefig(ROOT / "docs" / "readme-hero.png", dpi=150)
    plt.close(fig)


def main() -> None:
    SITE_DATA_DIR.mkdir(parents=True, exist_ok=True)

    groups_2024 = read_json(DATA_DIR / "iclr2024_trend_groups.json")
    keywords_2024 = read_csv(DATA_DIR / "iclr2024_keywords.csv")
    areas_2024 = read_csv(DATA_DIR / "iclr2024_areas.csv")
    enrichment_2024 = read_csv(DATA_DIR / "iclr2024_oral_enrichment.csv")
    comparison_2024 = read_csv(DATA_DIR / "iclr2024_vs_iclr2025_groups.csv")
    meta_2024 = read_json(DATA_DIR / "iclr2024_metadata.json")

    groups_2025 = read_json(DATA_DIR / "iclr2025_trend_groups.json")
    keywords_2025 = read_csv(DATA_DIR / "iclr2025_keywords.csv")
    areas_2025 = read_csv(DATA_DIR / "iclr2025_areas.csv")
    enrichment_2025 = read_csv(DATA_DIR / "iclr2025_oral_enrichment.csv")
    comparison_2025 = read_csv(DATA_DIR / "iclr2025_vs_iclr2026_groups.csv")
    meta_2025 = read_json(DATA_DIR / "iclr2025_metadata.json")

    groups_2026 = read_json(DATA_DIR / "iclr2026_trend_groups.json")
    keywords_2026 = read_csv(DATA_DIR / "iclr2026_keywords.csv")
    areas_2026 = read_csv(DATA_DIR / "iclr2026_areas.csv")
    enrichment_2026 = read_csv(DATA_DIR / "iclr2026_oral_enrichment.csv")

    meta_2027 = read_json(DATA_DIR / "iclr2027_metadata.json")
    groups_2027 = read_json(DATA_DIR / "iclr2027_trend_groups.json")
    keywords_2027 = read_csv(DATA_DIR / "iclr2027_keywords.csv")
    areas_2027 = read_csv(DATA_DIR / "iclr2027_areas.csv")
    comparison_2027 = read_csv(DATA_DIR / "iclr2027_vs_iclr2026_groups.csv")
    if (
        groups_2027["total_papers"] != meta_2027["analysis_rows"]
        or meta_2027["analysis_phase"] != "accepted_papers"
        or meta_2027["status_counts"].get("Accept") != meta_2027["analysis_rows"]
        or sum(int(row["count"]) for row in areas_2027) != meta_2027["analysis_rows"]
        or sum(meta_2027["status_counts"].values()) != meta_2027["snapshot_rows"]
    ):
        raise ValueError("ICLR 2027 aggregates and snapshot metadata disagree")

    report = {
        "title": "ICLR Research Trends",
        "subtitle": "Research topics in accepted papers at ICLR 2024–2027.",
        "sourceRepository": "https://github.com/ZTCY/iclr-research-trends",
        "years": {
            "2024": {
                "year": 2024,
                "label": "ICLR 2024",
                "phase": "accepted_papers",
                "population": "accepted papers",
                "paperCount": groups_2024["total_papers"],
                "publicRecords": groups_2024["total_papers"],
                "sourceRevision": meta_2024["source_revision"],
                "sourceDate": meta_2024["source_last_modified_hkt"],
                "sourceUrl": meta_2024["source_url"],
                "description": (
                    "Accepted-paper dataset with "
                    "author-supplied keywords, OpenReview primary areas, and "
                    "presentation types."
                ),
                "status": [
                    {"label": label, "count": count}
                    for label, count in meta_2024["presentation_counts"].items()
                ],
                "areas": [
                    {
                        "label": row["area"],
                        "count": int(row["count"]),
                        "pct": float(row["pct_of_papers"]),
                    }
                    for row in areas_2024
                ],
                "keywords": [
                    {
                        "label": row["keyword"],
                        "count": int(row["count"]),
                        "pct": float(row["pct_of_papers"]),
                    }
                    for row in keywords_2024
                ],
                "groups": groups_as_rows(groups_2024),
                "enrichment": [
                    {
                        "label": row["keyword"],
                        "enrichment": float(row["enrichment"]),
                        "total": int(row["total"]),
                    }
                    for row in enrichment_2024[:25]
                ],
                "comparison": [
                    {
                        "label": row["group"],
                        "currentRate": float(row["iclr2024_hits_per_100_papers"]),
                        "baselineRate": float(row["iclr2025_hits_per_100_papers"]),
                        "delta": float(row["delta_per_100_papers"]),
                    }
                    for row in comparison_2024
                ],
                "charts": {
                    "hero": "charts/iclr2024_area_distribution.png",
                    "groups": "charts/iclr2024_trend_groups.png",
                    "enrichment": "charts/iclr2024_oral_enrichment.png",
                    "presentation": "charts/iclr2024_presentation_mix.png",
                },
            },
            "2025": {
                "year": 2025,
                "label": "ICLR 2025",
                "phase": "accepted_papers",
                "population": "accepted papers",
                "paperCount": groups_2025["total_papers"],
                "publicRecords": groups_2025["total_papers"],
                "sourceRevision": meta_2025["source_revision"],
                "sourceDate": meta_2025["source_last_modified_hkt"],
                "sourceUrl": meta_2025["source_url"],
                "description": (
                    "Accepted-paper dataset with "
                    "author-supplied keywords, OpenReview primary areas, and "
                    "presentation types."
                ),
                "status": [
                    {"label": label, "count": count}
                    for label, count in meta_2025["presentation_counts"].items()
                ],
                "areas": [
                    {
                        "label": row["area"],
                        "count": int(row["count"]),
                        "pct": float(row["pct_of_papers"]),
                    }
                    for row in areas_2025
                ],
                "keywords": [
                    {
                        "label": row["keyword"],
                        "count": int(row["count"]),
                        "pct": float(row["pct_of_papers"]),
                    }
                    for row in keywords_2025
                ],
                "groups": groups_as_rows(groups_2025),
                "enrichment": [
                    {
                        "label": row["keyword"],
                        "enrichment": float(row["enrichment"]),
                        "total": int(row["total"]),
                    }
                    for row in enrichment_2025[:25]
                ],
                "comparison": [
                    {
                        "label": row["group"],
                        "currentRate": float(row["iclr2025_hits_per_100_papers"]),
                        "baselineRate": float(row["iclr2026_hits_per_100_papers"]),
                        "delta": float(row["delta_per_100_papers"]),
                    }
                    for row in comparison_2025
                ],
                "charts": {
                    "hero": "charts/iclr2025_area_distribution.png",
                    "groups": "charts/iclr2025_trend_groups.png",
                    "enrichment": "charts/iclr2025_oral_enrichment.png",
                    "presentation": "charts/iclr2025_presentation_mix.png",
                },
            },
            "2026": {
                "year": 2026,
                "label": "ICLR 2026",
                "phase": "accepted_papers",
                "population": "accepted papers",
                "paperCount": groups_2026["total_papers"],
                "publicRecords": groups_2026["total_papers"],
                "sourceUrl": "https://github.com/DmytroLopushanskyy/iclr2026-affiliations/tree/aaba2cfca6c66daf19003d9bfaace30ba61fe126",
                "sourceRevision": "aaba2cfca6c66daf19003d9bfaace30ba61fe126",
                "sourceDate": "2026-05-09",
                "status": [
                    {"label": label, "count": count}
                    for label, count in groups_2026["presentation_counts"].items()
                ],
                "description": (
                    "Accepted-paper dataset with author keywords and OpenReview primary areas."
                ),
                "areas": [
                    {
                        "label": row["area"],
                        "count": int(row["count"]),
                        "pct": float(row["pct"]),
                    }
                    for row in areas_2026
                ],
                "keywords": [
                    {
                        "label": row["keyword"],
                        "count": int(row["count"]),
                        "pct": float(row["pct_of_papers"]),
                    }
                    for row in keywords_2026
                ],
                "groups": groups_as_rows(groups_2026),
                "enrichment": [
                    {
                        "label": row["keyword"],
                        "enrichment": float(row["enrichment"]),
                        "total": int(row["total"]),
                    }
                    for row in enrichment_2026[:25]
                ],
                "charts": {
                    "hero": "charts/area_distribution.png",
                    "groups": "charts/trend_groups.png",
                    "enrichment": "charts/oral_enrichment.png",
                    "wordcloud": "charts/keyword_wordcloud.png",
                },
            },
            "2027": {
                "year": 2027,
                "label": "ICLR 2027",
                "phase": meta_2027["analysis_phase"],
                "population": meta_2027["analysis_population"],
                "paperCount": meta_2027["analysis_rows"],
                "publicRecords": meta_2027["snapshot_rows"],
                "sourceRevision": meta_2027["source_revision"],
                "sourceDate": meta_2027["source_last_modified_hkt"],
                "sourceUrl": meta_2027["source_url"],
                "sourceLicense": meta_2027["source_license"],
                "description": meta_2027["note"],
                "status": [
                    {"label": label.replace("_", " "), "count": count}
                    for label, count in meta_2027["status_counts"].items()
                ],
                "areas": [
                    {
                        "label": row["area"],
                        "count": int(row["count"]),
                        "pct": float(row["pct_of_papers"]),
                    }
                    for row in areas_2027
                ],
                "keywords": [
                    {
                        "label": row["keyword"],
                        "count": int(row["count"]),
                        "pct": float(row["pct_of_papers"]),
                    }
                    for row in keywords_2027
                ],
                "groups": groups_as_rows(groups_2027),
                "comparison": [
                    {
                        "label": row["group"],
                        "currentRate": float(row["iclr2027_hits_per_100_papers"]),
                        "baselineRate": float(row["iclr2026_hits_per_100_papers"]),
                        "delta": float(row["delta_per_100_papers"]),
                    }
                    for row in comparison_2027
                ],
                "charts": {
                    "keywords": "charts/iclr2027_top25_keywords.png",
                    "areas": "charts/iclr2027_area_distribution.png",
                    "groups": "charts/iclr2027_trend_groups.png",
                    "status": "charts/iclr2027_status_breakdown.png",
                },
            },
        },
    }
    report["globalTrends"] = build_global_trends(report["years"])
    REPORT_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    build_readme_chart(report["years"])
    print(f"Built {REPORT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
