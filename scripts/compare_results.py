"""Check that two runs of the analysis gave identical result tables.

Usage: python scripts/compare_results.py results/script/synthetic results/synthetic

Compares paper.tsv, repeated.tsv and correlations.tsv in the two folders,
line by line. Prints one line per table and exits with 1 if any differs, so
it can be used as a test. When a table differs, it also prints how much the
mean accuracy of each model and subject differs, which shows whether the
conclusions differ.
"""

import sys
from pathlib import Path

import pandas as pd

TABLES = ["paper.tsv", "repeated.tsv", "correlations.tsv"]


def mean_accuracy_difference(a, b):
    means = [pd.read_csv(p, sep="\t").groupby(["subject", "model"])["accuracy"].mean() for p in (a, b)]
    return (means[0] - means[1]).abs().max()


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    first, second = Path(sys.argv[1]), Path(sys.argv[2])
    differ = 0
    for name in TABLES:
        a, b = first / name, second / name
        if not a.exists() or not b.exists():
            print(f"{name}: missing in {a.parent if not a.exists() else b.parent}")
            differ += 1
            continue
        lines_a, lines_b = a.read_text().splitlines(), b.read_text().splitlines()
        if lines_a == lines_b:
            print(f"{name}: identical ({len(lines_a) - 1} rows)")
            continue
        changed = sum(x != y for x, y in zip(lines_a, lines_b)) + abs(len(lines_a) - len(lines_b))
        note = ""
        if name != "correlations.tsv":
            note = f"; mean accuracy per subject and model differs by at most {mean_accuracy_difference(a, b):.4f}"
        print(f"{name}: DIFFERENT ({changed} of {max(len(lines_a), len(lines_b)) - 1} rows differ{note})")
        differ += 1
    sys.exit(1 if differ else 0)


if __name__ == "__main__":
    main()