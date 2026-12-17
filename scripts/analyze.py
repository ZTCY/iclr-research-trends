#!/usr/bin/env python3
"""
analyze.py — ICLR 2026 Keyword & Topic Trend Analysis
Generates CSV tables for the report and JSON for further processing.

Usage:
    python analyze.py
    → produces files in ../data/
"""

import csv
import json
from collections import Counter
from pathlib import Path

from trend_taxonomy import TREND_GROUPS, normalize_keywords

BASE_DIR = Path(__file__).parent.parent
SOURCE_CSV = BASE_DIR / "_source" / "iclr2026-affiliations" / "data" / "iclr2026_public.csv"
OUT_DIR = BASE_DIR / "data"
OUT_DIR.mkdir(exist_ok=True)

# ─── Load ──────────────────────────────────────────────────────────────────
papers = []
with open(SOURCE_CSV, "r", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        papers.append(row)

print(f"Loaded {len(papers)} papers from ICLR 2026 dataset.")

# ─── 1. Primary Area distribution ────────────────────────────────────────
area_counter = Counter()
for p in papers:
    area = p.get("Primary_Area", "").strip()
    if area:
        area_counter[area] += 1

with open(OUT_DIR / "iclr2026_areas.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["area", "count", "pct"])
    for area, count in area_counter.most_common():
        pct = count / len(papers) * 100
        w.writerow([area, count, round(pct, 2)])

print(f"  → data/iclr2026_areas.csv ({len(area_counter)} areas)")

# ─── 2. Keyword frequency ─────────────────────────────────────────────────
keyword_counter = Counter()
for p in papers:
    kws = p.get("Keywords", "").strip()
    if not kws:
        continue
    keyword_counter.update(normalize_keywords(kws))

with open(OUT_DIR / "iclr2026_keywords.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["keyword", "count", "pct_of_papers"])
    for kw, count in keyword_counter.most_common(300):
        pct = count / len(papers) * 100
        w.writerow([kw, count, round(pct, 2)])

print(f"  → data/iclr2026_keywords.csv (top {len(keyword_counter)} keywords)")

# ─── 3. Thematic groups ──────────────────────────────────────────────────

# Count matches and build JSON
group_results = {}
for group_id, g in TREND_GROUPS.items():
    matched_kws = {kw: keyword_counter[kw] for kw in g["keywords"] if keyword_counter[kw]}
    group_results[group_id] = {
        "label": g["label"],
        "total_keyword_hits": sum(matched_kws.values()),
        "keywords": matched_kws,
    }

# Sort by total hits
sorted_groups = sorted(group_results.items(), key=lambda x: -x[1]["total_keyword_hits"])

with open(OUT_DIR / "iclr2026_trend_groups.json", "w", encoding="utf-8") as f:
    json.dump(
        {
            "total_papers": len(papers),
            "presentation_counts": dict(Counter(paper["Decision"].strip() for paper in papers)),
            "groups": dict(sorted_groups),
        },
        f,
        ensure_ascii=False,
        indent=2,
    )

print(f"  → data/iclr2026_trend_groups.json")

# Also write CSV for easy GitHub viewing
with open(OUT_DIR / "iclr2026_trend_groups.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rank", "group", "keyword_hits", "top_keywords"])
    for rank, (gid, g) in enumerate(sorted_groups, 1):
        top_kws = ", ".join(f"{kw}({c})" for kw, c in list(g["keywords"].items())[:5])
        w.writerow([rank, g["label"], g["total_keyword_hits"], top_kws])

print(f"  → data/iclr2026_trend_groups.csv")

# ─── 4. Oral enrichment ───────────────────────────────────────────────────
oral_kws = Counter()
poster_kws = Counter()
oral_total = sum(1 for p in papers if p.get("Decision", "").strip() == "Oral")
poster_total = len(papers) - oral_total

for p in papers:
    kws = p.get("Keywords", "").strip()
    decision = p.get("Decision", "").strip()
    if not kws:
        continue
    counts = oral_kws if decision == "Oral" else poster_kws
    counts.update(normalize_keywords(kws))

enrichment_rows = []
for kw, count in keyword_counter.most_common(500):
    o = oral_kws.get(kw, 0)
    p_count = poster_kws.get(kw, 0)
    if count < 10 or not p_count or not oral_total:
        continue
    oral_rate = o / oral_total
    poster_rate = p_count / poster_total
    enrichment = oral_rate / poster_rate
    enrichment_rows.append({
        "keyword": kw,
        "total": count,
        "oral": o,
        "poster": p_count,
        "oral_rate": round(oral_rate, 6),
        "poster_rate": round(poster_rate, 6),
        "enrichment": round(enrichment, 2),
    })

enrichment_rows.sort(key=lambda x: -x["enrichment"])

with open(OUT_DIR / "iclr2026_oral_enrichment.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["keyword", "total", "oral", "poster", "oral_rate", "poster_rate", "enrichment"])
    w.writeheader()
    for row in enrichment_rows[:100]:
        w.writerow(row)

print(f"  → data/iclr2026_oral_enrichment.csv (top 100 by enrichment)")
print(f"\nDone. Oral papers: {oral_total}, Poster: {poster_total}")
