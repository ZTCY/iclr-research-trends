# ICLR Research Trends

A reproducible analysis of research topics across ICLR 2024–2027 using versioned
OpenReview-derived datasets. The 2024–2026 editions cover accepted-paper datasets.
The 2027 edition covers the public submission record, with its analysis
population identified below.

[Interactive dashboard](https://ztcy.github.io/iclr-research-trends/) ·
[Derived data](data/) · [Chart exports](charts/)

## Data and coverage

| Edition | Analysis sample | Source | Source revision date |
| --- | ---: | --- | --- |
| 2024 | 2,260 accepted papers | [ai-conferences/ICLR2024](https://huggingface.co/datasets/ai-conferences/ICLR2024/tree/e0a8df3d2eea836331c50e0deae07ab31cc6a753) | 2026-07-08 |
| 2025 | 3,703 accepted papers | [ai-conferences/ICLR2025](https://huggingface.co/datasets/ai-conferences/ICLR2025/tree/0562291ff7f9fb1a7b845a7b3960177355f41a58) | 2026-07-08 |
| 2026 | 5,356 accepted papers | [DmytroLopushanskyy/iclr2026-affiliations](https://github.com/DmytroLopushanskyy/iclr2026-affiliations/tree/aaba2cfca6c66daf19003d9bfaace30ba61fe126) | 2026-05-09 |
| 2027 | See the versioned public record below | [nielsr/iclr-2027-reviews](https://huggingface.co/datasets/nielsr/iclr-2027-reviews) | [Source metadata](data/iclr2027_metadata.json) |

Counts refer to the rows in the cited sources. The [ICLR 2026 program-chair
retrospective](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/)
reports 19,525 valid submissions and 5,355 accept decisions. The
[conference fact sheet](https://media.iclr.cc/Conferences/ICLR2026/ICLR2026_Fact_Sheet.pdf)
lists 5,357 accepted for 2026 and 3,704 for 2025.

### ICLR 2027 public submission record

The public archive mirrors OpenReview records under CC BY 4.0. The workflow is
scheduled to check the mirror every six hours. The date below identifies the
mirrored source revision used for these counts.

<!-- ICLR2027:START -->
_OpenReview mirror revision date: **2026-12-05 02:23 HKT**._

| Public record status | Records |
| --- | ---: |
| Withdrawn Submission | 7,290 |
| Submission | 33,268 |
| Desk Rejected Submission | 2,204 |

**Analysis population:** active submissions (33,268 papers). **Public records:** 42,762.

Final decisions are scheduled for 2026-12-16 (AOE). This snapshot analyzes active submissions until acceptance labels appear.
<!-- ICLR2027:END -->

[Status and sample details](data/iclr2027_snapshot.md) ·
[Official decision schedule](https://iclr.cc/Conferences/2027/CallForPapers) ·
[2027–2026 comparison](data/iclr2027_vs_iclr2026_groups.csv)

## Reading the charts

![ICLR 2027 top 25 author keywords by paper count](charts/iclr2027_top25_keywords.png)

The bars count papers with each keyword in the stated source sample. A paper
can contribute to several bars. [Keyword counts and shares](data/iclr2027_keywords.csv)

The [History chart](https://ztcy.github.io/iclr-research-trends/#history) shows
keyword hits per 100 papers. Increase and decrease rankings use the 2024–2026
accepted-paper samples. The dashed segment connects the 2027 public record to
2026. Before final decisions, the 2027 sample uses active submissions on
different selection criteria.

The [Oral enrichment chart](charts/oral_enrichment.png) ranks eligible keywords
by their Oral-to-non-Oral prevalence ratio in the 2026 accepted-paper sample.
The dashed line marks equal prevalence. [Underlying table](data/iclr2026_oral_enrichment.csv)

## Methodology

1. **Keyword counts.** Author keywords are lowercased, stripped and deduplicated within each paper. Percentages use all papers in the named analysis sample. Papers can have multiple keywords.
2. **Theme rates.** All editions use the same [exact-match dictionary](scripts/trend_taxonomy.py). Matching keyword hits are summed per theme and divided by the analysis sample size for rates per 100 papers. Multiple matches on one paper can contribute to the same theme. Rates depend on author keyword reporting, dictionary coverage and sample selection.
3. **Oral enrichment.** Keyword prevalence in Oral papers divided by prevalence in other accepted papers. Non-Oral includes Spotlight where present. Ranked keywords occur in at least 10 papers and have a nonzero reference prevalence. The ratio is descriptive within the analyzed sample.
4. **Status and missing labels.** The 2027 status chart counts all public records in the cited mirror revision. The topic analysis uses labeled active submissions before accepted labels appear, then switches to records labeled accepted. Unavailable primary-area labels are displayed as Unknown when present.
5. **Precision.** Counts are integers. Rates, ratios and differences are reported to two decimal places. Rounding can lead to small differences when subtracting displayed values.

## Reproduce

```bash
git clone https://github.com/ZTCY/iclr-research-trends.git
cd iclr-research-trends
git clone https://github.com/DmytroLopushanskyy/iclr2026-affiliations.git _source/iclr2026-affiliations
git -C _source/iclr2026-affiliations checkout aaba2cfca6c66daf19003d9bfaace30ba61fe126
pip install -r requirements.txt

python scripts/analyze.py
python scripts/visualize.py
python scripts/analyze_iclr_archive.py --year 2025 --revision 0562291ff7f9fb1a7b845a7b3960177355f41a58
python scripts/analyze_iclr_archive.py --year 2024 --revision e0a8df3d2eea836331c50e0deae07ab31cc6a753
python scripts/update_iclr2027.py --revision SOURCE_REVISION
python scripts/build_site.py
python -m http.server 8000
```

Replace `SOURCE_REVISION` with the value of `source_revision` in the checked-out
[data metadata](data/iclr2027_metadata.json). Raw inputs are kept in `_source/`.
The derived tables, chart exports and dashboard payload are in
[`data/`](data/), [`charts/`](charts/) and [`site/data/`](site/data/).

## Citation

If you use this analysis, please cite both this repository and the original data source:

```bibtex
@misc{iclr-research-trends,
  title={ICLR Research Trends: Keyword Frequency and Topic Analysis, 2024–2027},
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
