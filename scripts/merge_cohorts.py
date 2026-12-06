"""Merge the five real cohort spreadsheets into one tidy table.

Reads   data/raw/real/*.xlsx        (private, see metadata/sources.tsv)
        metadata/cohorts.tsv         file name and header row of each sheet
        metadata/raw-columns.tsv     which raw column becomes which tidy column
Writes  data/processed/real/students.tsv, one row per student, with the same
        columns as the synthetic table.

The merge follows the original notebooks: per cohort, the sociodemographic
and pre-university sheets are joined on the student ID (students in both),
then the exam results (sheets pro1 and pro2) are added; cohorts are stacked
in order. Student IDs, names and other personal data are dropped: students
get a running number instead.

Usage (from the project folder):
    python scripts/merge_cohorts.py [OUTPUT_FILE]
"""

import sys
import warnings
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "real"
ID = "STUDENT'S IDENTITY NO."


def mark_value(value):
    """Marks are numbers, except a few written as '76 > 85'; keep the first number."""
    if isinstance(value, str):
        return float(value.split(">")[0])
    return value


def read_sheet(path, sheet, header_row):
    with warnings.catch_warnings():  # openpyxl warns about Excel features it ignores
        warnings.simplefilter("ignore")
        table = pd.read_excel(path, sheet_name=sheet, skiprows=header_row)
    table.columns = [str(c).strip() for c in table.columns]  # 'MARK ' and ' SEM 1' in some sheets
    return table.dropna(subset=[ID])  # some sheets have a million empty rows


def merge(cohorts, columns):
    parts = []
    for _, c in cohorts.iterrows():
        path = RAW / c["file"]
        sheets = {s: read_sheet(path, s, c[f"skip_{s}"]) for s in ["sociodemo", "preuni", "pro1", "pro2"]}
        table = sheets["sociodemo"][[ID]]
        for sheet in ["sociodemo", "preuni", "pro1", "pro2"]:
            cols = columns[columns["sheet"] == sheet]
            part = sheets[sheet][[ID] + list(cols["raw_column"])]
            part = part.rename(columns=dict(zip(cols["raw_column"], cols["column"])))
            # both admission sheets are required; exam results are added where present
            table = table.merge(part, on=ID, how="inner" if sheet == "preuni" else "left")
        table.insert(0, "cohort", c["cohort"])
        parts.append(table)
        print(f"{c['cohort']}: {len(table)} students")
    tidy = pd.concat(parts, ignore_index=True)
    print(f"{tidy[ID].duplicated().sum()} student IDs appear in two cohorts (kept, as in the paper)")
    tidy = tidy.drop(columns=ID)
    tidy.insert(0, "student", [f"{i:03d}" for i in range(1, len(tidy) + 1)])
    for column in tidy.columns:
        if column.startswith("mark_"):
            n_text = tidy[column].map(lambda v: isinstance(v, str)).sum()
            if n_text:
                print(f"{column}: {n_text} marks written as 'x > y'; kept x")
            tidy[column] = tidy[column].map(mark_value).astype(float).round(4)
    for column in ["age", "total_sem"]:
        tidy[column] = tidy[column].astype("Int64")
    return tidy


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "processed" / "real" / "students.tsv"
    cohorts = pd.read_csv(ROOT / "metadata" / "cohorts.tsv", sep="\t")
    columns = pd.read_csv(ROOT / "metadata" / "raw-columns.tsv", sep="\t")
    tidy = merge(cohorts, columns)
    order = ["student", "cohort"] + list(columns["column"])
    out.parent.mkdir(parents=True, exist_ok=True)
    tidy[order].to_csv(out, sep="\t", index=False, lineterminator="\n")
    print(f"wrote {out.resolve().relative_to(ROOT)} ({len(tidy)} students)")


if __name__ == "__main__":
    main()