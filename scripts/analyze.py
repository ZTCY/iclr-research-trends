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
    for kw in kws.split(";"):
        kw = kw.strip().lower()
        if kw and len(kw) > 1:
            keyword_counter[kw] += 1

with open(OUT_DIR / "iclr2026_keywords.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["keyword", "count", "pct_of_papers"])
    for kw, count in keyword_counter.most_common(300):
        pct = count / len(papers) * 100
        w.writerow([kw, count, round(pct, 2)])

print(f"  → data/iclr2026_keywords.csv (top {len(keyword_counter)} keywords)")

# ─── 3. Thematic groups ──────────────────────────────────────────────────
trend_groups = {
    "LLM_General": {
        "label": "LLM (General)",
        "icon": "🔥",
        "keywords": [
            "large language model", "large language models", "llm", "llms",
            "language model", "language models", "language modeling",
        ],
    },
    "Reasoning_CoT": {
        "label": "Reasoning / CoT / Test-Time Scaling",
        "icon": "🔥",
        "keywords": [
            "reasoning", "chain-of-thought", "cot", "test-time compute",
            "test-time scaling", "inference-time", "self-reflection", "step-by-step",
        ],
    },
    "Reinforcement_Learning": {
        "label": "Reinforcement Learning & RLHF",
        "icon": "🚀",
        "keywords": [
            "reinforcement learning", "rl", "rlhf", "ppo", "reward",
            "preference", "preference learning", "preference alignment",
            "offline reinforcement learning", "offline rl", "imitation learning",
        ],
    },
    "Diffusion_Flow": {
        "label": "Diffusion & Flow Models",
        "icon": "🔥",
        "keywords": [
            "diffusion", "diffusion model", "diffusion models", "flow matching",
            "rectified flow", "consistency model", "denoising", "score-based",
            "discrete diffusion",
        ],
    },
    "Multimodal_VLM": {
        "label": "Multimodal / Vision-Language",
        "icon": "📈",
        "keywords": [
            "multimodal", "vision-language", "vlm", "visual question answering",
            "image-text", "cross-modal", "multimodal learning",
            "multimodal large language model", "multimodal large language models",
            "vision language model", "vision language models", "vision-language model",
            "vision-language models", "multimodal reasoning",
        ],
    },
    "Alignment_Safety": {
        "label": "Alignment / Safety",
        "icon": "📈",
        "keywords": [
            "alignment", "safety", "ai safety", "jailbreak", "red teaming",
            "robustness", "adversarial", "backdoor", "fairness", "bias",
            "guardrail", "machine unlearning",
        ],
    },
    "Efficient_Inference": {
        "label": "Efficient Training & Inference",
        "icon": "⚡",
        "keywords": [
            "efficient", "compression", "pruning", "quantization", "distillation",
            "knowledge distillation", "sparse", "moe", "mixture-of-experts",
            "low-rank", "lora", "parameter-efficient", "speculative decoding",
            "inference efficiency", "training efficiency",
        ],
    },
    "Interpretability": {
        "label": "Interpretability",
        "icon": "🧠",
        "keywords": [
            "interpretability", "mechanistic interpretability", "explainability",
            "explainable", "attribution",
        ],
    },
    "Agents_ToolUse": {
        "label": "Agents / Tool Use",
        "icon": "🚀",
        "keywords": [
            "agent", "agents", "multi-agent", "tool use", "tool-using",
            "tool learning", "agentic", "llm agent", "llm agents",
        ],
    },
    "WorldModels_Video": {
        "label": "World Models / Video Generation",
        "icon": "🌍",
        "keywords": [
            "world model", "world models", "video generation", "video prediction",
            "video", "dynamics", "latent dynamics",
        ],
    },
    "Robotics_Embodied": {
        "label": "Robotics / Embodied AI",
        "icon": "🤖",
        "keywords": [
            "robotics", "robot", "embodied", "embodied ai", "manipulation",
            "autonomous driving",
        ],
    },
    "TimeSeries_Forecasting": {
        "label": "Time Series / Forecasting",
        "icon": "📊",
        "keywords": [
            "time series", "time series forecasting", "forecasting",
        ],
    },
    "3D_Spatial": {
        "label": "3D / Spatial / Neural Rendering",
        "icon": "🎨",
        "keywords": [
            "3d", "nerf", "3d gaussian splatting", "gaussian splatting",
            "point cloud", "3d reconstruction", "neural rendering", "spatial",
        ],
    },
    "Graph_Learning": {
        "label": "Graph Learning",
        "icon": "🔗",
        "keywords": [
            "graph neural network", "graph neural networks", "gnn",
            "graph transformer",
        ],
    },
    "Privacy_Federated": {
        "label": "Privacy / Federated",
        "icon": "🔒",
        "keywords": [
            "privacy", "differential privacy", "differential privacy",  # catch typos
            "differential privacy", "federated learning", "federated",
        ],
    },
    "Scientific_ML": {
        "label": "Scientific ML / AI4Science",
        "icon": "🔬",
        "keywords": [
            "protein", "drug", "ai for science", "physics-informed",
            "pde", "climate", "materials science",
        ],
    },
}

# Count matches and build JSON
group_results = {}
for group_id, g in trend_groups.items():
    matched_kws = {}
    total = 0
    for kw in g["keywords"]:
        if kw in keyword_counter:
            matched_kws[kw] = keyword_counter[kw]
            total += keyword_counter[kw]
    group_results[group_id] = {
        "label": g["label"],
        "icon": g["icon"],
        "total_keyword_hits": total,
        "keywords": matched_kws,
    }

# Sort by total hits
sorted_groups = sorted(group_results.items(), key=lambda x: -x[1]["total_keyword_hits"])

with open(OUT_DIR / "iclr2026_trend_groups.json", "w", encoding="utf-8") as f:
    json.dump(
        {"total_papers": len(papers), "groups": dict(sorted_groups)},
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
    for kw in kws.split(";"):
        kw = kw.strip().lower()
        if kw and len(kw) > 1:
            if decision == "Oral":
                oral_kws[kw] += 1
            else:
                poster_kws[kw] += 1

enrichment_rows = []
for kw, count in keyword_counter.most_common(500):
    if count < 10:
        continue
    o = oral_kws.get(kw, 0)
    p_count = poster_kws.get(kw, 0)
    oral_rate = o / max(oral_total, 1)
    poster_rate = p_count / max(poster_total, 1)
    enrichment = (oral_rate / max(poster_rate, 0.0001))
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
