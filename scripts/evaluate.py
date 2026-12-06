"""Run one analysis for one subject (or all) and save a table of results.

Usage (from the project folder):
    python scripts/evaluate.py PROTOCOL [--subject NAME] [--dataset NAME] [--out FILE]

PROTOCOL is one of
    paper         the paper's single 60/40 split (one row per model)
    repeated      many stratified 60/40 splits (one row per model and split)
    correlations  Pearson r between pre-university CGPA and the marks

--subject defaults to all subjects in config/config.yaml, --dataset to the
config's `dataset`, and --out to results/DATASET/PROTOCOL.tsv.
"""

import argparse
import time
from pathlib import Path

import pandas as pd

from dentalml import PROTOCOLS, load_config, load_students


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("protocol", choices=sorted(PROTOCOLS))
    parser.add_argument("--subject", default="all")
    parser.add_argument("--dataset")
    parser.add_argument("--config", default="config/config.yaml")
    parser.add_argument("--out")
    args = parser.parse_args()

    config = load_config(args.config)
    dataset = args.dataset or config["dataset"]
    students = load_students(config["students"][dataset])
    subjects = config["subjects"] if args.subject == "all" else [args.subject]
    out = Path(args.out or f"results/{dataset}/{args.protocol}.tsv")

    start = time.time()
    table = pd.concat([PROTOCOLS[args.protocol](students, config, s) for s in subjects], ignore_index=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, sep="\t", index=False, float_format="%.6f", lineterminator="\n")
    print(f"{args.protocol} ({dataset}, {len(subjects)} subject(s)): {len(table)} rows in {out}, {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()