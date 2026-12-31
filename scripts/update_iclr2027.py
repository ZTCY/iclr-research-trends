#!/usr/bin/env python3
"""Summarize ICLR 2027 decisions without redistributing paper or review text."""

from __future__ import annotations

import argparse
import csv
import http.client
import json
import re
import shutil
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import pandas as pd

from chart_style import save_horizontal_bar
from trend_taxonomy import TREND_GROUPS, normalize_keywords

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"
SOURCE_DIR = ROOT / "_source" / "iclr2027"
SOURCE_FILE = SOURCE_DIR / "papers_full.csv.gz"

DATASET_ID = "ngocquanofficial/iclr2027-submissions"
DATASET_API = f"https://huggingface.co/api/datasets/{DATASET_ID}"
DATASET_URL = f"https://huggingface.co/datasets/{DATASET_ID}"


def read_source(request, timeout, consume):
    """Retry transient errors during both connection and response transfer."""
    for delay in (30, 60, 120, 180, 0):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return consume(response)
        except urllib.error.HTTPError as exc:
            exc.close()
            if delay == 0 or exc.code not in (408, 429, 500, 502, 503, 504):
                raise
            retry = exc.headers.get("Retry-After")
            if retry:
                try:
                    seconds = int(retry) if retry.isdigit() else parsedate_to_datetime(retry).timestamp() - time.time()
                    delay = max(delay, seconds)
                except (ValueError, TypeError, OverflowError):
                    pass
            if delay > 600:
                raise
            reason = f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.IncompleteRead) as exc:
            if delay == 0:
                raise
            reason = type(exc).__name__
        print(f"{reason}, retrying in {delay:.0f}s", flush=True)
        time.sleep(delay)


def request_json(url: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ZTCY/iclr-research-trends"},
    )
    return read_source(request, timeout=60, consume=json.load)


def download_papers(revision: str | None) -> dict:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    metadata = request_json(f"{DATASET_API}/revision/{revision}" if revision else DATASET_API)
    temporary = SOURCE_FILE.with_suffix(".gz.tmp")
    request = urllib.request.Request(
        f"{DATASET_URL}/resolve/{metadata['sha']}/data/{SOURCE_FILE.name}?download=true",
        headers={"User-Agent": "ZTCY/iclr-research-trends"},
    )

    def save(response):
        # A sized read can return EOF without raising IncompleteRead.
        length = response.headers.get("Content-Length")
        with temporary.open("wb") as output:
            shutil.copyfileobj(response, output)
            if length is not None and output.tell() != int(length):
                raise http.client.IncompleteRead(b"", int(length) - output.tell())

    read_source(request, timeout=120, consume=save)
    temporary.replace(SOURCE_FILE)
    return metadata


def select_population(frame: pd.DataFrame) -> tuple[pd.DataFrame, Counter]:
    """Use decisions for reviewed papers. The mirror still labels them under_review."""
    ids = frame["forum"].fillna("").str.strip()
    if ids.eq("").any() or not ids.is_unique:
        raise ValueError("Expected one record per OpenReview forum")

    status = frame["status"].fillna("").str.strip().str.lower()
    decision = frame["decision"].fillna("").str.strip()
    excluded = status.map({"withdrawn": "Withdrawn", "desk_rejected": "Desk Rejected"})
    outcome = excluded.fillna(decision)
    reviewed = excluded.isna()
    if not status[reviewed].isin(["under_review", "accepted", "rejected", "conditional_accept"]).all():
        raise ValueError("Unrecognized submission status")
    if not decision[reviewed].isin(["Accept", "Reject", "Conditional Accept"]).all():
        raise ValueError("Missing or unknown decision for a reviewed submission")
    if not outcome.eq("Accept").any() or not outcome.eq("Reject").any():
        raise ValueError("Incomplete decision snapshot")
    return frame.loc[outcome.eq("Accept")].copy(), Counter(outcome)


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


def build_charts(
    status_counts: Counter,
    area_counts: Counter,
    keyword_counts: Counter,
    group_results: dict,
    population_label: str,
    source_revision: str,
    population_count: int,
) -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    status_source = f"{DATASET_ID} · revision {source_revision[:8]} · {sum(status_counts.values()):,} public records"
    analysis_source = f"{DATASET_ID} · revision {source_revision[:8]} · {population_count:,} {population_label}"
    status_items = status_counts.most_common()
    save_horizontal_bar(
        [key.replace("_", " ") for key, _ in status_items],
        [count for _, count in status_items],
        "ICLR 2027 submission outcomes",
        status_source,
        CHART_DIR / "iclr2027_status_breakdown.png",
        xlabel="Public records",
    )

    area_items = area_counts.most_common(12)
    save_horizontal_bar(
        [label for label, _ in area_items],
        [count for _, count in area_items],
        "ICLR 2027 · Top 12 primary areas",
        analysis_source,
        CHART_DIR / "iclr2027_area_distribution.png",
    )

    keyword_items = keyword_counts.most_common(25)
    save_horizontal_bar(
        [label for label, _ in keyword_items],
        [count for _, count in keyword_items],
        "ICLR 2027 top author keywords",
        analysis_source,
        CHART_DIR / "iclr2027_top25_keywords.png",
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
        analysis_source,
        CHART_DIR / "iclr2027_trend_groups.png",
        xlabel="Keyword hits",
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
                f"_OpenReview mirror revision date: "
                f"**{snapshot['source_last_modified_hkt']}**._"
            ),
            "",
            "| Submission outcome | Records |",
            "| --- | ---: |",
            status_rows,
            "",
            (
                f"**Analysis population:** {snapshot['analysis_population']} "
                f"({snapshot['analysis_rows']:,} papers). "
                f"**Public records:** {snapshot['snapshot_rows']:,}."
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
    if substitutions != 1:
        raise ValueError("Expected one ICLR 2027 README block")
    updated, rows = re.subn(
        r"(\| \[2027\]\([^\n]+?\) \| )[^|]+\|",
        lambda match: f"{match[1]}{snapshot['analysis_rows']:,} accepted papers |",
        updated,
    )
    if rows != 1:
        raise ValueError("Expected one ICLR 2027 coverage row")
    readme_path.write_text(updated, encoding="utf-8")


def main(revision: str | None = None) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    metadata = download_papers(revision)
    frame = pd.read_csv(
        SOURCE_FILE,
        usecols=["forum", "status", "decision", "primary_area", "keywords"],
        keep_default_na=False,
        dtype=str,
    )
    population, status_counts = select_population(frame)
    # Guard scheduled refreshes against a truncated but otherwise valid export.
    if len(frame) < 42_762:
        raise ValueError("Fewer forums than in the December 2026 decision snapshot")
    population["keywords_list"] = population["keywords"].map(normalize_keywords)
    population_label = "accepted papers"

    area_counts = Counter(
        population["primary_area"].fillna("").str.strip().replace("", "Unknown")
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
            for group_id, group in sorted_groups:
                label = group["label"]
                old_group = previous_groups.get(group_id)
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
        metadata["sha"],
        len(population),
    )

    source_license = "Mixed terms (OpenReview decisions: CC BY 4.0)"
    decision_note = (
        "Only Accept decisions enter the topic analysis. Conditional acceptances, "
        "withdrawals and rejections are excluded."
    )
    snapshot = {
        "conference": "ICLR 2027",
        "source_dataset": DATASET_ID,
        "source_url": DATASET_URL,
        "source_file": f"data/{SOURCE_FILE.name}",
        "source_license": source_license,
        "source_revision": metadata.get("sha"),
        "source_last_modified": source_date,
        "source_last_modified_hkt": source_date_display,
        "snapshot_rows": len(frame),
        "analysis_phase": "accepted_papers",
        "analysis_population": population_label,
        "analysis_rows": len(population),
        "status_counts": dict(status_counts.most_common()),
        "note": decision_note,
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
        "# ICLR 2027 decisions and accepted papers",
        "",
        f"- **Source:** [{DATASET_ID}]({DATASET_URL}/tree/{metadata['sha']})",
        f"- **Source revision:** `{snapshot['source_revision']}`",
        f"- **Source last modified:** `{source_date_display}`",
        f"- **Public records:** {len(frame):,}",
        f"- **Analysis population:** {population_label} ({len(population):,})",
        f"- **Selection:** {decision_note}",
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--revision", help="Source mirror commit SHA")
    main(parser.parse_args().revision)
