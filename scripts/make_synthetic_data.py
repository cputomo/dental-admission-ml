"""Make the synthetic student table: the same columns as the real one and the
paper's grade counts, but no real student in it.

It uses only published numbers: the grade counts of each subject (Table 1 of
Lestari et al. 2024, in metadata/paper-table1.tsv) and the correlation
between pre-university CGPA and each subject (Table 4, column r, in
metadata/paper-table4.tsv). Everything else (ages, semesters, the spread of
the CGPA) is made up to look plausible.

Usage (from the project folder):
    python scripts/make_synthetic_data.py [OUTPUT_FILE]

The seed and the number of students come from config/config.yaml. The same
seed gives the same file, byte for byte; metadata/checksums.sha256 checks it.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
COHORTS = ["2012/13", "2013/14", "2014/15", "2015/16", "2016/17"]
GRADES = ["F", "C", "B", "A"]  # lowest to highest
BANDS = {"F": (25.0, 50.0), "C": (50.0, 60.0), "B": (60.0, 75.0), "A": (75.0, 90.0)}  # marks, %


def make_table(seed, n_students):
    rng = np.random.default_rng(seed)
    counts = pd.read_csv(ROOT / "metadata" / "paper-table1.tsv", sep="\t", index_col="subject")
    r = pd.read_csv(ROOT / "metadata" / "paper-table4.tsv", sep="\t").groupby("subject")["r"].first()

    students = pd.DataFrame({
        "student": [f"{i:03d}" for i in range(1, n_students + 1)],
        "cohort": np.sort(rng.choice(COHORTS, size=n_students)),
        "age": rng.choice([18, 19, 20, 21], size=n_students, p=[0.15, 0.55, 0.25, 0.05]),
        "total_sem": rng.choice([3, 4, 5, 6], size=n_students, p=[0.25, 0.55, 0.15, 0.05]),
    })
    average = 3.3 + 0.7 * rng.beta(3.0, 1.5, size=n_students)
    final = np.clip(average + rng.normal(0, 0.08, size=n_students), 3.4, 4.0)
    students["average_cgpa"] = average.round(2)
    students["final_cgpa"] = final.round(2)
    ability = rng.normal(size=n_students)  # shared by all subjects of a student

    # Who has complete records: chosen so that the analysis rows of each year
    # match the paper's totals (Table 1).
    totals = counts.assign(n=counts[GRADES].sum(axis=1)).groupby("year")["n"].first()
    order = rng.permutation(n_students)
    year_rows = {year: np.sort(order[:n]) for year, n in totals.items()}
    no_cgpa = order[max(totals):]  # these students lack pre-university results
    students.loc[no_cgpa, ["total_sem", "average_cgpa", "final_cgpa"]] = np.nan

    z = (final - final.mean()) / final.std()
    for subject, row in counts.iterrows():
        rows = year_rows[row["year"]]
        rho = r[subject]
        latent = rho * z[rows] + np.sqrt(1 - rho**2) * (0.5 * ability[rows] + np.sqrt(0.75) * rng.normal(size=len(rows)))
        ranked = rows[np.argsort(latent)]
        marks = pd.Series(np.nan, index=students.index)
        grades = pd.Series(pd.NA, index=students.index, dtype="string")
        start = 0
        for grade in GRADES:  # lowest latent values get F, the highest A
            n = int(row[grade])
            low, high = BANDS[grade]
            within = (np.arange(n) + rng.uniform(0.05, 0.95, size=n)) / n
            marks[ranked[start:start + n]] = low + (high - low) * within
            grades[ranked[start:start + n]] = grade
            start += n
        students[f"mark_{subject}"] = np.floor(marks * 10) / 10  # 74.99 stays a B: 74.9
        students[f"grade_{subject}"] = grades

    for column in ["age", "total_sem"]:
        students[column] = students[column].astype("Int64")
    return students


def write_synthetic(out, config_file=ROOT / "config" / "config.yaml"):
    settings = yaml.safe_load(open(config_file))["synthetic"]
    table = make_table(settings["seed"], settings["n_students"])
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, sep="\t", index=False, lineterminator="\n")
    shown = out.resolve().relative_to(ROOT) if out.resolve().is_relative_to(ROOT) else out
    print(f"wrote {shown} ({len(table)} synthetic students, seed {settings['seed']})")


if __name__ == "__main__":
    write_synthetic(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "raw" / "synthetic" / "students.tsv")