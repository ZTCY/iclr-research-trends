#!/usr/bin/env python3
"""Analyze the accepted-paper datasets for ICLR 2024 and 2025."""

from __future__ import annotations

import csv
import argparse
import json
import shutil
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from chart_style import save_horizontal_bar

from trend_taxonomy import TREND_GROUPS, normalize_keywords

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"


def request_json(url: str) -> dict:
    request = urllib.request.Request(
        url, headers={"User-Agent": "ZTCY/iclr-research-trends"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def download_source(dataset_id: str, source_file: Path, revision: str | None) -> dict:
    source_file.parent.mkdir(parents=True, exist_ok=True)
    dataset_api = f"https://huggingface.co/api/datasets/{dataset_id}"
    if revision:
        dataset_api += f"/revision/{revision}"
    dataset_parquet = (
        f"https://huggingface.co/datasets/{dataset_id}"
        "/resolve/main/data/train-00000-of-00001.parquet?download=true"
    )
    metadata = request_json(dataset_api)
    temporary = source_file.with_suffix(".parquet.tmp")
    request = urllib.request.Request(
        dataset_parquet.replace("/resolve/main/", f"/resolve/{metadata['sha']}/"),
        headers={"User-Agent": "ZTCY/iclr-research-trends"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        with temporary.open("wb") as output:
            shutil.copyfileobj(response, output)
    temporary.replace(source_file)
    return metadata


def write_counter_csv(
    path: Path,
    counter: Counter,
    total: int,
    key_header: str,
    limit: int | None = None,
) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([key_header, "count", "pct_of_papers"])
        for key, count in counter.most_common(limit):
            writer.writerow([key, count, round(100 * count / max(total, 1), 2)])


def main(year: int, revision: str | None = None) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    prefix = f"iclr{year}"
    dataset_id = f"ai-conferences/ICLR{year}"
    source_file = ROOT / "_source" / prefix / "papers.parquet"
    baseline_year = year + 1
    baseline_prefix = f"iclr{baseline_year}"

    metadata = download_source(dataset_id, source_file, revision)
    frame = pd.read_parquet(source_file)
    frame["keywords_list"] = frame["keywords"].map(normalize_keywords)
    frame["primary_area"] = frame["primary_area"].fillna("").str.strip().replace("", "Unknown")
    frame["type"] = frame["type"].fillna("Unknown").astype(str).str.strip()

    total = len(frame)
    area_counts = Counter(frame["primary_area"])
    type_counts = Counter(frame["type"])
    keyword_counts: Counter = Counter()
    for keywords in frame["keywords_list"]:
        keyword_counts.update(keywords)

    write_counter_csv(
        DATA_DIR / f"{prefix}_areas.csv", area_counts, total, "area"
    )
    write_counter_csv(
        DATA_DIR / f"{prefix}_keywords.csv",
        keyword_counts,
        total,
        "keyword",
        limit=300,
    )

    group_results: dict[str, dict] = {}
    for group_id, group in TREND_GROUPS.items():
        matched = {
            keyword: keyword_counts[keyword]
            for keyword in group["keywords"]
            if keyword in keyword_counts
        }
        group_results[group_id] = {
            "label": group["label"],
            "total_keyword_hits": sum(matched.values()),
            "keywords": matched,
        }
    sorted_groups = sorted(
        group_results.items(),
        key=lambda item: item[1]["total_keyword_hits"],
        reverse=True,
    )
    with (DATA_DIR / f"{prefix}_trend_groups.json").open(
        "w", encoding="utf-8"
    ) as handle:
        json.dump(
            {
                "conference": f"ICLR {year}",
                "population": "accepted papers",
                "total_papers": total,
                "groups": dict(sorted_groups),
            },
            handle,
            ensure_ascii=False,
            indent=2,
        )
        handle.write("\n")

    with (DATA_DIR / f"{prefix}_trend_groups.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["rank", "group", "keyword_hits", "top_keywords"])
        for rank, (_, group) in enumerate(sorted_groups, 1):
            top_keywords = ", ".join(
                f"{keyword} ({count})"
                for keyword, count in list(group["keywords"].items())[:5]
            )
            writer.writerow(
                [rank, group["label"], group["total_keyword_hits"], top_keywords]
            )

    baseline_path = DATA_DIR / f"{baseline_prefix}_trend_groups.json"
    if baseline_path.exists():
        baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
        baseline_groups = baseline.get("groups", {})
        baseline_total = int(baseline.get("total_papers", 0))
        with (
            DATA_DIR / f"{prefix}_vs_{baseline_prefix}_groups.csv"
        ).open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.writer(handle)
            writer.writerow(
                [
                    "group",
                    f"{prefix}_hits_per_100_papers",
                    f"{baseline_prefix}_hits_per_100_papers",
                    "delta_per_100_papers",
                ]
            )
            comparison_rows = []
            for group_id, group in sorted_groups:
                old_group = baseline_groups.get(group_id)
                current_rate = 100 * group["total_keyword_hits"] / max(total, 1)
                baseline_rate = (
                    100 * old_group["total_keyword_hits"] / max(baseline_total, 1)
                    if old_group
                    else 0.0
                )
                comparison_rows.append(
                    (
                        group["label"],
                        round(current_rate, 2),
                        round(baseline_rate, 2),
                        round(current_rate - baseline_rate, 2),
                    )
                )
            writer.writerows(
                sorted(comparison_rows, key=lambda row: row[3], reverse=True)
            )

    oral_rows = frame[frame["type"].str.lower().eq("oral")]
    other_rows = frame[~frame["type"].str.lower().eq("oral")]
    oral_counts: Counter = Counter()
    other_counts: Counter = Counter()
    for keywords in oral_rows["keywords_list"]:
        oral_counts.update(keywords)
    for keywords in other_rows["keywords_list"]:
        other_counts.update(keywords)
    enrichment_rows = []
    for keyword, count in keyword_counts.most_common(500):
        oral = oral_counts.get(keyword, 0)
        other = other_counts.get(keyword, 0)
        if count < 10 or not other or oral_rows.empty:
            continue
        oral_rate = oral / len(oral_rows)
        other_rate = other / len(other_rows)
        enrichment_rows.append(
            {
                "keyword": keyword,
                "total": count,
                "oral": oral,
                "other": other,
                "oral_rate": round(oral_rate, 6),
                "other_rate": round(other_rate, 6),
                "enrichment": round(oral_rate / other_rate, 2),
            }
        )
    enrichment_rows.sort(key=lambda row: row["enrichment"], reverse=True)
    with (DATA_DIR / f"{prefix}_oral_enrichment.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "keyword",
                "total",
                "oral",
                "other",
                "oral_rate",
                "other_rate",
                "enrichment",
            ],
        )
        writer.writeheader()
        writer.writerows(enrichment_rows[:100])

    source_date = metadata.get("lastModified", "unknown")
    try:
        source_display = datetime.fromisoformat(
            source_date.replace("Z", "+00:00")
        ).astimezone(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M HKT")
    except ValueError:
        source_display = source_date

    snapshot = {
        "conference": f"ICLR {year}",
        "source_dataset": dataset_id,
        "source_url": f"https://huggingface.co/datasets/{dataset_id}",
        "openreview_url": (
            f"https://openreview.net/group?id=ICLR.cc/{year}/Conference"
        ),
        "source_revision": metadata.get("sha"),
        "source_last_modified": source_date,
        "source_last_modified_hkt": source_display,
        "paper_count": total,
        "presentation_counts": dict(type_counts),
    }
    with (DATA_DIR / f"{prefix}_metadata.json").open(
        "w", encoding="utf-8"
    ) as handle:
        json.dump(snapshot, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    chart_source = f"{dataset_id} · revision {metadata['sha'][:8]} · {total:,} accepted papers"
    area_items = area_counts.most_common(12)
    save_horizontal_bar(
        [key for key, _ in area_items],
        [value for _, value in area_items],
        f"ICLR {year} · Top 12 primary areas",
        chart_source,
        CHART_DIR / f"{prefix}_area_distribution.png",
    )
    save_horizontal_bar(
        [key for key, _ in keyword_counts.most_common(25)],
        [value for _, value in keyword_counts.most_common(25)],
        f"ICLR {year} top author keywords",
        chart_source,
        CHART_DIR / f"{prefix}_top25_keywords.png",
    )
    save_horizontal_bar(
        [group["label"] for _, group in sorted_groups],
        [group["total_keyword_hits"] for _, group in sorted_groups],
        f"ICLR {year} thematic keyword groups",
        chart_source,
        CHART_DIR / f"{prefix}_trend_groups.png",
        xlabel="Keyword hits",
    )
    save_horizontal_bar(
        [row["keyword"] for row in enrichment_rows[:20]],
        [row["enrichment"] for row in enrichment_rows[:20]],
        f"ICLR {year} oral-enriched keywords",
        chart_source,
        CHART_DIR / f"{prefix}_oral_enrichment.png",
        xlabel="Oral / non-Oral keyword prevalence (×)",
        ratio=True,
    )
    save_horizontal_bar(
        [key for key, _ in type_counts.most_common()],
        [value for _, value in type_counts.most_common()],
        f"ICLR {year} presentation mix",
        chart_source,
        CHART_DIR / f"{prefix}_presentation_mix.png",
    )

    top_areas = area_counts.most_common(5)
    top_keywords = keyword_counts.most_common(10)
    top_groups = [
        (group["label"], group["total_keyword_hits"])
        for _, group in sorted_groups[:10]
    ]
    lines = [
        f"# ICLR {year} accepted-paper analysis",
        "",
        f"- **Source:** [{dataset_id}]({snapshot['source_url']})",
        f"- **OpenReview venue:** {snapshot['openreview_url']}",
        f"- **Source revision:** `{snapshot['source_revision']}`",
        f"- **Source last modified:** `{source_display}`",
        f"- **Accepted papers:** {total:,}",
        "",
        "## Presentation types",
        "",
        "| Type | Count |",
        "| --- | ---: |",
    ]
    lines.extend(f"| {key} | {value:,} |" for key, value in type_counts.most_common())
    lines.extend(["", "## Top primary areas", "", "| Area | Papers |", "| --- | ---: |"])
    lines.extend(f"| {key} | {value:,} |" for key, value in top_areas)
    lines.extend(["", "## Top keywords", "", "| Keyword | Papers |", "| --- | ---: |"])
    lines.extend(f"| {key} | {value:,} |" for key, value in top_keywords)
    lines.extend(
        ["", "## Top thematic groups", "", "| Theme | Keyword hits |", "| --- | ---: |"]
    )
    lines.extend(f"| {label} | {hits:,} |" for label, hits in top_groups)
    (DATA_DIR / f"{prefix}_snapshot.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    print(f"Built ICLR {year} accepted-paper analysis for {total:,} papers.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, choices=[2024, 2025], default=2025)
    parser.add_argument("--revision", help="Source mirror commit SHA")
    arguments = parser.parse_args()
    main(arguments.year, arguments.revision)
