#!/usr/bin/env python3
"""Download and summarize the public ICLR 2027 OpenReview snapshot.

The source dataset is refreshed independently on Hugging Face. This script
keeps the raw parquet out of Git and commits only reproducible aggregates.
Before the decision release it analyzes active submissions. After decisions
appear, it automatically switches to accepted papers when they can be
identified from the venue/status fields.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import textwrap
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from trend_taxonomy import TREND_GROUPS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"
SOURCE_DIR = ROOT / "_source" / "iclr2027"
SOURCE_FILE = SOURCE_DIR / "submissions.parquet"

DATASET_ID = "nielsr/iclr-2027-reviews"
DATASET_API = f"https://huggingface.co/api/datasets/{DATASET_ID}"
DATASET_PARQUET = (
    f"https://huggingface.co/datasets/{DATASET_ID}"
    "/resolve/main/data/submissions.parquet?download=true"
)

BG = "#F7F5EF"
INK = "#17202A"
MUTED = "#667085"
ACCENT = "#26666B"
ACCENT_2 = "#D47A53"
GRID = "#D7D9D2"


def request_json(url: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ZTCY/iclr-research-trends"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def download_parquet() -> dict:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    metadata = request_json(DATASET_API)
    temporary = SOURCE_FILE.with_suffix(".parquet.tmp")
    request = urllib.request.Request(
        DATASET_PARQUET,
        headers={"User-Agent": "ZTCY/iclr-research-trends"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        with temporary.open("wb") as output:
            shutil.copyfileobj(response, output)
    temporary.replace(SOURCE_FILE)
    return metadata


def normalize_keywords(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [item.strip().lower() for item in value.split(";") if item.strip()]
    if isinstance(value, Iterable):
        return [
            str(item).strip().lower()
            for item in value
            if str(item).strip()
        ]
    return []


def write_counter_csv(
    path: Path,
    counter: Counter,
    total: int,
    first_header: str,
    percentage_header: str,
    limit: int | None = None,
) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([first_header, "count", percentage_header])
        items = counter.most_common(limit)
        for key, count in items:
            writer.writerow([key, count, round(100 * count / max(total, 1), 2)])


def common_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": GRID,
            "axes.labelcolor": MUTED,
            "axes.titlecolor": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "text.color": INK,
        }
    )


def save_horizontal_bar(
    labels: list[str],
    values: list[int],
    title: str,
    subtitle: str,
    output: Path,
    color: str = ACCENT,
    figsize: tuple[float, float] = (12, 8),
) -> None:
    fig, ax = plt.subplots(figsize=figsize, facecolor=BG)
    ax.set_facecolor(BG)
    y_positions = range(len(labels))
    ax.barh(y_positions, values, color=color, alpha=0.9)
    ax.set_yticks(list(y_positions), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Papers")
    ax.grid(axis="x", color=GRID, linewidth=0.8, alpha=0.8)
    ax.set_axisbelow(True)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.set_title(title, loc="left", fontsize=17, fontweight="bold", pad=22)
    ax.text(
        0,
        1.01,
        subtitle,
        transform=ax.transAxes,
        fontsize=9.5,
        color=MUTED,
    )
    fig.tight_layout()
    fig.savefig(output, dpi=180, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def build_charts(
    status_counts: Counter,
    area_counts: Counter,
    keyword_counts: Counter,
    group_results: dict,
    population_label: str,
    source_date: str,
) -> None:
    common_style()
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    status_labels = [key.replace("_", " ") for key in status_counts]
    save_horizontal_bar(
        status_labels,
        list(status_counts.values()),
        "ICLR 2027 public submission status",
        f"OpenReview snapshot: {source_date}",
        CHART_DIR / "iclr2027_status_breakdown.png",
        color=ACCENT_2,
        figsize=(10, 4.8),
    )

    area_items = area_counts.most_common()
    area_labels = [
        textwrap.shorten(label, width=64, placeholder="...")
        for label, _ in area_items
    ]
    save_horizontal_bar(
        area_labels,
        [count for _, count in area_items],
        "ICLR 2027 primary areas",
        f"{population_label}; OpenReview snapshot: {source_date}",
        CHART_DIR / "iclr2027_area_distribution.png",
    )

    keyword_items = keyword_counts.most_common(25)
    save_horizontal_bar(
        [label for label, _ in keyword_items],
        [count for _, count in keyword_items],
        "ICLR 2027 top author keywords",
        f"{population_label}; OpenReview snapshot: {source_date}",
        CHART_DIR / "iclr2027_top25_keywords.png",
        figsize=(12, 7.5),
    )

    group_items = sorted(
        group_results.items(),
        key=lambda item: item[1]["total_keyword_hits"],
        reverse=True,
    )
    save_horizontal_bar(
        [item[1]["label"] for item in group_items],
        [item[1]["total_keyword_hits"] for item in group_items],
        "ICLR 2027 thematic keyword groups",
        f"Keyword hits; {population_label}; OpenReview snapshot: {source_date}",
        CHART_DIR / "iclr2027_trend_groups.png",
        figsize=(12, 7),
    )


def update_readme_snapshot(readme_path: Path, snapshot: dict) -> None:
    if not readme_path.exists():
        return

    status_rows = "\n".join(
        f"| {status.replace('_', ' ')} | {count:,} |"
        for status, count in snapshot["status_counts"].items()
    )
    block = "\n".join(
        [
            "<!-- ICLR2027:START -->",
            (
                f"_Last refreshed from the public OpenReview pack: "
                f"**{snapshot['source_last_modified_hkt']}**._"
            ),
            "",
            "| Snapshot status | Count |",
            "| --- | ---: |",
            status_rows,
            "",
            (
                f"**Analysis population:** {snapshot['analysis_population']} "
                f"({snapshot['analysis_rows']:,} papers). "
                f"**Public records:** {snapshot['snapshot_rows']:,}. "
                f"**Phase:** `{snapshot['analysis_phase']}`."
            ),
            "",
            snapshot["note"],
            "<!-- ICLR2027:END -->",
        ]
    )
    readme = readme_path.read_text(encoding="utf-8")
    updated, substitutions = re.subn(
        r"<!-- ICLR2027:START -->.*?<!-- ICLR2027:END -->",
        block,
        readme,
        flags=re.DOTALL,
    )
    if substitutions:
        readme_path.write_text(updated, encoding="utf-8")


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    metadata = download_parquet()
    frame = pd.read_parquet(SOURCE_FILE)
    frame["keywords_list"] = frame["keywords"].map(normalize_keywords)
    frame["venue_text"] = frame["venue"].fillna("").astype(str).str.lower()
    frame["status_text"] = frame["status"].fillna("").astype(str).str.lower()

    accepted_mask = frame["venue_text"].str.contains(
        r"\b(?:accepted|oral|poster|spotlight)\b", regex=True
    ) | frame["status_text"].str.contains(
        r"\b(?:accepted|oral|poster)\b", regex=True
    )
    active_mask = frame["status_text"].eq("submission")
    decisions_available = bool(accepted_mask.any())
    population = frame[accepted_mask] if decisions_available else frame[active_mask]
    population_label = "accepted papers" if decisions_available else "active submissions"

    status_counts = Counter(frame["status"].fillna("Unknown").astype(str))
    area_counts = Counter(
        population["primary_area"].fillna("Unknown").astype(str).str.strip()
    )
    keyword_counts: Counter = Counter()
    for keywords in population["keywords_list"]:
        keyword_counts.update(keywords)

    write_counter_csv(
        DATA_DIR / "iclr2027_areas.csv",
        area_counts,
        len(population),
        "area",
        "pct_of_papers",
    )
    write_counter_csv(
        DATA_DIR / "iclr2027_keywords.csv",
        keyword_counts,
        len(population),
        "keyword",
        "pct_of_papers",
        limit=300,
    )

    status_rows = [
        {
            "status": status,
            "count": count,
            "pct_of_snapshot": round(100 * count / max(len(frame), 1), 2),
        }
        for status, count in status_counts.most_common()
    ]
    with (DATA_DIR / "iclr2027_status_summary.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["status", "count", "pct_of_snapshot"]
        )
        writer.writeheader()
        writer.writerows(status_rows)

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
    with (DATA_DIR / "iclr2027_trend_groups.json").open("w", encoding="utf-8") as handle:
        json.dump(
            {
                "conference": "ICLR 2027",
                "population": population_label,
                "total_papers": len(population),
                "groups": dict(sorted_groups),
            },
            handle,
            ensure_ascii=False,
            indent=2,
        )
        handle.write("\n")

    with (DATA_DIR / "iclr2027_trend_groups.csv").open(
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

    previous_path = DATA_DIR / "iclr2026_trend_groups.json"
    if previous_path.exists():
        previous = json.loads(previous_path.read_text(encoding="utf-8"))
        previous_groups = previous.get("groups", {})
        previous_total = int(previous.get("total_papers", 0))
        with (DATA_DIR / "iclr2027_vs_iclr2026_groups.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.writer(handle)
            writer.writerow(
                [
                    "group",
                    "iclr2027_hits_per_100_papers",
                    "iclr2026_hits_per_100_papers",
                    "delta_per_100_papers",
                ]
            )
            rows = []
            for _, group in sorted_groups:
                label = group["label"]
                old_group = next(
                    (
                        value
                        for value in previous_groups.values()
                        if value.get("label") == label
                    ),
                    None,
                )
                new_rate = 100 * group["total_keyword_hits"] / max(len(population), 1)
                old_rate = (
                    100 * old_group["total_keyword_hits"] / max(previous_total, 1)
                    if old_group
                    else 0.0
                )
                rows.append(
                    (
                        label,
                        round(new_rate, 2),
                        round(old_rate, 2),
                        round(new_rate - old_rate, 2),
                    )
                )
            writer.writerows(sorted(rows, key=lambda row: row[3], reverse=True))

    source_date = metadata.get("lastModified", "unknown")
    try:
        source_datetime = datetime.fromisoformat(source_date.replace("Z", "+00:00"))
        source_date_display = source_datetime.astimezone(
            timezone(timedelta(hours=8))
        ).strftime("%Y-%m-%d %H:%M HKT")
    except ValueError:
        source_date_display = source_date
    build_charts(
        status_counts,
        area_counts,
        keyword_counts,
        group_results,
        population_label,
        source_date,
    )

    source_license = "CC BY 4.0"
    snapshot = {
        "conference": "ICLR 2027",
        "source_dataset": DATASET_ID,
        "source_url": f"https://huggingface.co/datasets/{DATASET_ID}",
        "source_license": source_license,
        "source_revision": metadata.get("sha"),
        "source_last_modified": source_date,
        "source_last_modified_hkt": source_date_display,
        "snapshot_rows": len(frame),
        "analysis_phase": (
            "decisions_available" if decisions_available else "pre_decision"
        ),
        "analysis_population": population_label,
        "analysis_rows": len(population),
        "status_counts": dict(status_counts),
        "note": (
            "ICLR 2027 final decisions are scheduled for 2026-12-16. "
            "Until decision venue labels appear, this report analyzes active "
            "submissions rather than accepted papers."
        ),
    }
    with (DATA_DIR / "iclr2027_metadata.json").open("w", encoding="utf-8") as handle:
        json.dump(snapshot, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    update_readme_snapshot(ROOT / "README.md", snapshot)

    top_areas = area_counts.most_common(5)
    top_keywords = keyword_counts.most_common(10)
    top_groups = [
        (group["label"], group["total_keyword_hits"])
        for _, group in sorted_groups[:10]
    ]
    snapshot_md = [
        "# ICLR 2027 live snapshot",
        "",
        f"- **Source:** [{DATASET_ID}]({snapshot['source_url']})",
        f"- **Source revision:** `{snapshot['source_revision']}`",
        f"- **Source last modified:** `{source_date_display}`",
        f"- **Public records:** {len(frame):,}",
        f"- **Analysis population:** {population_label} ({len(population):,})",
        "- **Decision status:** not released; final decisions are scheduled for 2026-12-16",
        "",
        "## Status",
        "",
        "| Status | Count |",
        "| --- | ---: |",
    ]
    snapshot_md.extend(
        f"| {status} | {count:,} |" for status, count in status_counts.most_common()
    )
    snapshot_md.extend(
        ["", "## Top primary areas", "", "| Area | Papers |", "| --- | ---: |"]
    )
    snapshot_md.extend(f"| {area} | {count:,} |" for area, count in top_areas)
    snapshot_md.extend(
        ["", "## Top keywords", "", "| Keyword | Papers |", "| --- | ---: |"]
    )
    snapshot_md.extend(
        f"| {keyword} | {count:,} |" for keyword, count in top_keywords
    )
    snapshot_md.extend(
        [
            "",
            "## Top thematic groups",
            "",
            "| Theme | Keyword hits |",
            "| --- | ---: |",
        ]
    )
    snapshot_md.extend(f"| {label} | {hits:,} |" for label, hits in top_groups)
    (DATA_DIR / "iclr2027_snapshot.md").write_text(
        "\n".join(snapshot_md) + "\n", encoding="utf-8"
    )

    print(
        f"Updated ICLR 2027 snapshot: {len(frame):,} public records, "
        f"{len(population):,} {population_label}."
    )


if __name__ == "__main__":
    main()
