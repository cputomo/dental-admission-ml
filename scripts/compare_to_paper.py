"""Compare our results on the real data with Table 4 of the paper.

Usage (from the project folder):
    python scripts/compare_to_paper.py [results/real/paper.tsv]

The paper gives two decimals. Accuracy, precision, recall and F1 were
rounded; false positive rate and log loss were cut off after two decimals
(0.239 became 0.23). We apply the same rule to our values, so a match means
the paper printed exactly this number. Prints the mismatches and a summary.
"""

import sys

import numpy as np
import pandas as pd

METRICS = {"accuracy": "round", "precision": "round", "recall": "round", "f1": "round", "fpr": "truncate", "log_loss": "truncate"}


def as_printed(values, rule):
    if rule == "round":
        return np.round(values, 2)
    return np.floor(values * 100 + 1e-9) / 100


def compare(ours, paper):
    both = paper.merge(ours, on=["subject", "model"], suffixes=("_paper", ""))
    rows = []
    for metric, rule in METRICS.items():
        printed = as_printed(both[metric], rule)
        for (_, row), value in zip(both.iterrows(), printed):
            rows.append({"subject": row["subject"], "model": row["model"], "metric": metric,
                         "paper": row[f"{metric}_paper"], "ours": round(float(value), 2),
                         "match": bool(np.isclose(value, row[f"{metric}_paper"]))})
    return pd.DataFrame(rows)


def main():
    ours = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "results/real/paper.tsv", sep="\t")
    paper = pd.read_csv("metadata/paper-table4.tsv", sep="\t")
    table = compare(ours, paper)
    bad = table[~table["match"]]
    if len(bad):
        print(bad.to_string(index=False))
    for metric, part in table.groupby("metric", sort=False):
        print(f"{metric:10s} {part['match'].sum():3d} of {len(part)} match the paper")
    print(f"total      {table['match'].sum():3d} of {len(table)} values match Table 4")


if __name__ == "__main__":
    main()