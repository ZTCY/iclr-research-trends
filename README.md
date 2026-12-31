# ICLR Research Trends

[![ICLR Research Trends, 2024–2027. Open the interactive dashboard.](docs/readme-hero.png)](https://ztcy.github.io/iclr-research-trends/)

Compare author keywords, primary areas, and research themes across **ICLR 2024–2027**.
All four editions use accepted papers. The 2027 view also shows submission
outcomes across the full OpenReview snapshot.

[📊 Open the dashboard](https://ztcy.github.io/iclr-research-trends/) · [📈 Compare themes over time](https://ztcy.github.io/iclr-research-trends/#history) · [📁 Browse the data](https://github.com/ZTCY/iclr-research-trends/tree/main/data)

## Explore the dashboard

- **Edition views** show primary areas, author keywords, and theme counts. The 2024–2026 views also report which keywords are more common in Oral papers than in other accepted papers.
- **History** plots theme keyword hits per 100 papers. Click or tap a line or point to see the theme name and highlight its trajectory. With a keyboard, focus a trajectory and press Enter or Space. The table below the plot includes every theme and its exact values.

## Data and coverage

| Edition | Analysis sample | Source |
| --- | ---: | --- |
| [2024](https://ztcy.github.io/iclr-research-trends/#2024) | 2,260 accepted papers | [ICLR2024 mirror, July 8, 2026 revision](https://huggingface.co/datasets/ai-conferences/ICLR2024/tree/e0a8df3d2eea836331c50e0deae07ab31cc6a753) |
| [2025](https://ztcy.github.io/iclr-research-trends/#2025) | 3,703 accepted papers | [ICLR2025 mirror, July 8, 2026 revision](https://huggingface.co/datasets/ai-conferences/ICLR2025/tree/0562291ff7f9fb1a7b845a7b3960177355f41a58) |
| [2026](https://ztcy.github.io/iclr-research-trends/#2026) | 5,356 accepted papers | [ICLR2026 affiliations dataset, May 9, 2026 commit](https://github.com/DmytroLopushanskyy/iclr2026-affiliations/tree/aaba2cfca6c66daf19003d9bfaace30ba61fe126) |
| [2027](https://ztcy.github.io/iclr-research-trends/#2027) | 10,876 accepted papers | [OpenReview mirror](https://huggingface.co/datasets/ngocquanofficial/iclr2027-submissions) · [Exact source revision](data/iclr2027_metadata.json) |

Sample sizes count records in each cited dataset. Conference-level figures use
different reporting counts. See the [2026 program-chair retrospective](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/)
and the [conference fact sheet](https://media.iclr.cc/Conferences/ICLR2026/ICLR2026_Fact_Sheet.pdf).

### ICLR 2027 snapshot

The [scheduled workflow](.github/workflows/update-iclr2027.yml) checks the mirror
every six hours. The revision date describes the source used for the analysis.

<!-- ICLR2027:START -->
_OpenReview mirror revision date: **2026-12-22 12:16 HKT**._

| Submission outcome | Records |
| --- | ---: |
| Reject | 22,056 |
| Accept | 10,876 |
| Withdrawn | 7,561 |
| Desk Rejected | 2,250 |
| Conditional Accept | 19 |

**Analysis population:** accepted papers (10,876 papers). **Public records:** 42,762.

Only Accept decisions enter the topic analysis. Conditional acceptances, withdrawals and rejections are excluded.
<!-- ICLR2027:END -->

The mirror's `papers_full.csv.gz` still labels reviewed papers as `under_review`.
The [updater](scripts/update_iclr2027.py) counts each OpenReview forum once,
excludes withdrawals and desk rejections, and selects only `decision == "Accept"`.
The snapshot has no Oral/Poster breakdown. See the [snapshot details](data/iclr2027_snapshot.md)
and [2027–2026 comparison](data/iclr2027_vs_iclr2026_groups.csv).

## How to interpret the numbers

| Metric | Calculation and limits |
| --- | --- |
| **Keyword prevalence** | Count papers with a keyword once per paper after trimming and lowercasing. Shares use all papers in the edition’s analysis sample. A paper can have several keywords. |
| **Theme hits per 100 papers** | Sum occurrences of keywords that match the [shared theme dictionary](scripts/trend_taxonomy.py) and divide by the sample size, then multiply by 100. One paper can contribute multiple hits to the same theme. The resulting rate measures keyword use within the sample. |
| **Oral enrichment** | Divide keyword prevalence among Oral papers by prevalence among other accepted papers, including Spotlight where present. Eligible keywords appear in at least 10 papers and have nonzero prevalence in the comparison group. A value of 1× means equal prevalence. |

History ranks changes in keyword hits per 100 accepted papers from **2024 to 2027**.
Keyword reporting, dictionary coverage, and dataset coverage can affect the comparison.

## Run locally

To browse the committed charts and data, clone the repository and serve it with
Python. Open [localhost:8000](http://localhost:8000/) in your browser.

```bash
git clone https://github.com/ZTCY/iclr-research-trends.git
cd iclr-research-trends
python -m http.server 8000 --bind 127.0.0.1
```

### Rebuild from the cited revisions

From the repository root, run the following with Python 3.12, the version used
by the scheduled workflow. The commands require network access to fetch the
source datasets.

```bash
python -m pip install -r requirements.txt
git clone https://github.com/DmytroLopushanskyy/iclr2026-affiliations.git _source/iclr2026-affiliations
git -C _source/iclr2026-affiliations checkout aaba2cfca6c66daf19003d9bfaace30ba61fe126

python scripts/analyze.py
python scripts/visualize.py
python scripts/analyze_iclr_archive.py --year 2025 --revision 0562291ff7f9fb1a7b845a7b3960177355f41a58
python scripts/analyze_iclr_archive.py --year 2024 --revision e0a8df3d2eea836331c50e0deae07ab31cc6a753
revision=$(python -c 'import json; print(json.load(open("data/iclr2027_metadata.json"))["source_revision"])')
python scripts/update_iclr2027.py --revision "$revision"
python scripts/build_site.py
```

Raw inputs go in `_source/`. Rebuilt outputs are written to [data/](data/),
[charts/](charts/), and [site/data/report.json](site/data/report.json).

## Citation and license

Cite this repository at the commit you used and cite the source dataset for
each edition in your analysis. The code is [MIT licensed](LICENSE). Source
datasets retain their own terms. The [2027 mirror](https://huggingface.co/datasets/ngocquanofficial/iclr2027-submissions#license-and-use)
credits ICLR and OpenReview for the decisions (CC BY 4.0). The repository
publishes aggregate statistics only. Individual papers retain their authors' terms.
