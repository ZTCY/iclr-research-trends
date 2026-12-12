# ICLR Research Trends

[![ICLR Research Trends, 2024–2027. Open the interactive dashboard.](docs/readme-hero.png)](https://ztcy.github.io/iclr-research-trends/)

Explore what authors study and how research topics change across ICLR editions.
The dashboard analyzes accepted-paper datasets for **2024–2026** and a versioned
mirror of the **2027 public submission record**.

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
| [2027](https://ztcy.github.io/iclr-research-trends/#2027) | See the snapshot below | [OpenReview mirror](https://huggingface.co/datasets/nielsr/iclr-2027-reviews) · [Exact source revision](data/iclr2027_metadata.json) |

Sample sizes count records in each cited dataset. Conference-level figures use
different reporting counts. See the [2026 program-chair retrospective](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/)
and the [conference fact sheet](https://media.iclr.cc/Conferences/ICLR2026/ICLR2026_Fact_Sheet.pdf).

### ICLR 2027 snapshot

The [scheduled workflow](.github/workflows/update-iclr2027.yml) checks the mirror
every six hours. The revision date describes the source used for the analysis.

<!-- ICLR2027:START -->
_OpenReview mirror revision date: **2026-12-12 14:23 HKT**._

| Public record status | Records |
| --- | ---: |
| Withdrawn Submission | 7,415 |
| Submission | 33,143 |
| Desk Rejected Submission | 2,204 |

**Analysis population:** active submissions (33,143 papers). **Public records:** 42,762.

Final decisions are scheduled for 2026-12-16 (AOE). This snapshot analyzes active submissions until acceptance labels appear.
<!-- ICLR2027:END -->

The status table counts all public records in the cited revision. Topic analysis
uses active submissions until the mirror contains acceptance labels, then uses
records labeled accepted. See the [snapshot details](data/iclr2027_snapshot.md) and
the [2027–2026 comparison](data/iclr2027_vs_iclr2026_groups.csv).

## How to interpret the numbers

| Metric | Calculation and limits |
| --- | --- |
| **Keyword prevalence** | Count papers with a keyword once per paper after trimming and lowercasing. Shares use all papers in the edition’s analysis sample. A paper can have several keywords. |
| **Theme hits per 100 papers** | Sum occurrences of keywords that match the [shared theme dictionary](scripts/trend_taxonomy.py) and divide by the sample size, then multiply by 100. One paper can contribute multiple hits to the same theme. The resulting rate measures keyword use within the sample. |
| **Oral enrichment** | Divide keyword prevalence among Oral papers by prevalence among other accepted papers, including Spotlight where present. Eligible keywords appear in at least 10 papers and have nonzero prevalence in the comparison group. A value of 1× means equal prevalence. |

History ranks increases and decreases across **2024–2026 accepted-paper samples**.
The dashed segment adds the 2027 snapshot for context. Comparisons with active
submissions reflect a different selection stage. Keyword reporting, dictionary
coverage, and dataset coverage also affect year-to-year rates.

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
datasets retain their own terms. The [2027 public mirror](https://huggingface.co/datasets/nielsr/iclr-2027-reviews)
is distributed under CC BY 4.0.
