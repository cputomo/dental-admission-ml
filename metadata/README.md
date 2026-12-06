# metadata

Files that describe the data. They are small, written by hand (or recorded
once) and committed. None of them contains personal data.

## sources.tsv

Where each dataset comes from. Columns: `name`; `source`; `identifier`
(DOI or ethics approval); `access`; `license`; `files` (where it goes in the
project); `checksums` (the file that lists its SHA-256 checksums).

## checksums.sha256 and checksums-real.sha256

SHA-256 checksum of every input file: the synthetic table, and the five
real spreadsheets. Check with `pixi run get-data` and `pixi run
get-real-data`, or `shasum -a 256 -c metadata/checksums.sha256`. A checksum
reveals nothing about the content of a file.

## paper-table1.tsv and paper-table4.tsv

Numbers copied from Lestari et al. (2024), <https://doi.org/10.1002/jdd.13673>,
on 2026-11-30. Table 1: number of students per grade in each subject
(columns `subject`, `year`, `A`, `B`, `C`, `F`). Table 4: test metrics of
each model on the paper's split (columns `subject`, `model` (`lr`, `dt`,
`rf`, `svm`), `accuracy`, macro-averaged `precision`, `recall`, `f1` and
`fpr` (false positive rate), `log_loss`, and `r`, the Pearson correlation
between pre-university CGPA and the subject). The synthetic data is made
from these numbers; `scripts/compare_to_paper.py` compares our results with
Table 4.

## The student table (data dictionary)

`data/raw/synthetic/students.tsv` and `data/processed/real/students.tsv`
have the same columns, one row per student. Tab-separated; empty cells are
missing values.

| Column | Meaning |
|--------|---------|
| student | running number, `001` to `286` (not a student ID) |
| cohort | year of admission, `2012/13` to `2016/17` |
| age | age at admission, years |
| total_sem | number of pre-university (matriculation) semesters |
| average_cgpa | mean of the CGPA of all pre-university semesters (0 to 4) |
| final_cgpa | CGPA of the last pre-university semester (0 to 4) |
| mark_SUBJECT | mark in the Professional Exam, percent |
| grade_SUBJECT | grade from the mark: A 75–100, B 60–74, C 50–59, F 0–49 |

SUBJECT is one of `anatomy`, `physiology`, `biochemistry` and
`oral_biology` (Year 1, Professional I Exam) and `pathology`,
`microbiology`, `pharmacology` and `dental_material_science` (Year 2,
Professional II Exam).

## cohorts.tsv and raw-columns.tsv

The layout of the real spreadsheets, read by `scripts/merge_cohorts.py`.
`cohorts.tsv`: one row per cohort, with the file name and the number of
rows above the header in each sheet (`skip_sociodemo`, `skip_preuni`,
`skip_pro1`, `skip_pro2`), as in the original notebooks. `raw-columns.tsv`:
which column of which sheet becomes which column of the tidy table.