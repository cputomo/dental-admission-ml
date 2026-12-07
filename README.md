[![DOI](https://sandbox.zenodo.org/badge/github/1477002061.svg)](https://handle.test.datacite.org/10.5072/zenodo.656245)

# Predicting dental student grades from pre-university results# Predicting dental student grades from pre-university results

A reproducible, privacy-safe rebuild of Lestari et al. (2024). Can four
admission variables (age, average and final pre-university CGPA, number of
pre-university semesters) predict the pre-clinical grades (A, B, C, F) of
dental students in eight subjects? And are the paper's accuracies and model
rankings stable when its single 60/40 train/test split is replaced by 100
stratified splits?

The project runs by default on **synthetic data** with the same columns and
grade counts as the real student records, which are private. The same
pipeline runs on the real data where it is available (see *Data*).

Author: Chandra Prasetyo Utomo ([ORCID 0000-0001-5123-311X](https://orcid.org/0000-0001-5123-311X))

## Publication

Lestari W, Abdullah AS, Amin AMA, et al. (2024). Artificial intelligence to
predict pre-clinical dental student academic performance based on
pre-university results: A preliminary study. *Journal of Dental Education*
88(12):1681–1695. <https://doi.org/10.1002/jdd.13673>. Original code: eight
Colab notebooks, <https://github.com/YARSIAICenter/AI_Education>.

## Reproduce the results

Requirements: [Pixi](https://pixi.prefix.dev/latest/) and an internet
connection, on Linux (`linux-64`) or macOS with Apple silicon (`osx-arm64`).
No other installation is needed.

```bash
git clone https://github.com/cputomo/dental-admission-ml.git
cd dental-admission-ml
pixi run reproduce
```

`pixi run reproduce` installs the exact software versions in `pixi.lock`,
makes the synthetic data and checks its checksum, runs the Snakemake
workflow and renders the report, `reports/dental-report.html`. A GitHub
Action runs the same command on every push.

Other entry points (`pixi task list` shows all):

| Command | What it does |
|---------|--------------|
| `pixi run compare-to-script` | Runs the analysis a second time as one script and checks that it gives the same tables as Snakemake |
| `pixi run reproduce-real` | The same analysis on the real data, if you have it in `data/raw/real/` (see *Data*); compares the results with the paper's Table 4 and renders the report into `results/real/report/` |

A container image of the environment can be built from
`containers/Dockerfile` (see `containers/README.md`).

## Hardware

Any recent laptop. Measured on 2026-11-30 on an Apple M3 Pro (Snakemake
uses 4 cores): 1.4 GB of disk for the software environment, under 1 MB for
the data and the results; `pixi run reproduce` takes about 50 seconds once
the environment is installed, and less than 1 GB of memory.

## Outputs

| Path | Content |
|------|---------|
| `reports/dental-report.html` | The report: data, the paper's single split, the repeated splits, model rankings, correlations, software versions |
| `results/synthetic/paper.tsv` | Test metrics of each model on the paper's single split, per subject |
| `results/synthetic/repeated.tsv` | Test metrics of each model on each of the 100 stratified splits |
| `results/synthetic/correlations.tsv` | Pearson correlation between pre-university CGPA and each subject's mark |

Expected on the synthetic data (the report computes these): the middle 95%
of the splits span a median of 18 percentage points of accuracy; the best
of the four models beats the most-common-grade baseline on 11% to 12% of the
splits; macro-F1 is 0.26 for the best model and 0.17 for the baseline
(averages over subjects). These agree on macOS (Apple silicon) and Linux x86_64. Values of single splits do not always agree between these
systems, even with the same `pixi.lock` (see `docs/decisions.md`).

On the real data, 191 of the 192 values in Table 4 of the paper, including
all 32 accuracies, are reproduced exactly on Linux x86_64 (the system of
Google Colab, where the paper's notebooks ran); 187 of 192 on macOS.

## Data

**Real data (private).** Academic records of five cohorts (2012/13 to
2016/17) of the Kulliyyah of Dentistry, International Islamic University
Malaysia, used under ethics approval IREC 2022-001. They are personal
student records without an open license and are not in this repository.
Access is on request to the authors, subject to the data owner's approval.
Their checksums are in `metadata/checksums-real.sha256`, so a copy can be
checked.

**Synthetic data (public, CC0).** `data/raw/synthetic/students.tsv` is made
by `scripts/make_synthetic_data.py` from published numbers only: the grade
counts of Table 1 and the correlations of Table 4 of the paper. It has the
columns of the real table and no real student. Its checksum is in
`metadata/checksums.sha256`.

Details: `metadata/README.md` (data dictionary) and `metadata/sources.tsv`.

**Data availability statement.** The student records analysed in Lestari et
al. (2024) are not publicly available because they are personal data; they
are available from the authors on reasonable request with the approval of
the Kulliyyah of Dentistry, IIUM. A synthetic dataset with the same
structure and the published grade distributions, and the code that makes it
and runs every analysis, are available at
<https://github.com/cputomo/dental-admission-ml> (code MIT, synthetic data
CC0).

## Repository contents

See `docs/structure.md` (each folder also has its own README) and the
decisions made in the rebuild in `docs/decisions.md`.

## Cite

See `CITATION.cff` (GitHub: "Cite this repository"). Please also cite the
paper.

## License

Code: MIT (`LICENSE`). Report text and figures: CC BY 4.0. Synthetic data:
CC0 1.0. The real data is not covered by these licenses (see *Data*).

## Contact

Questions and problems: open an issue on GitHub. Contributions: see
`CONTRIBUTING.md`. Everyone taking part follows `CODE_OF_CONDUCT.md`.