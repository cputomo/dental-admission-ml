"""Get the input data and check that it is exactly what we expect.

synthetic (default)
    Makes data/raw/synthetic/students.tsv with scripts/make_synthetic_data.py
    if it is missing, and checks it against metadata/checksums.sha256.
real
    Checks that the five cohort spreadsheets are in data/raw/real/ and match
    metadata/checksums-real.sha256. Nothing is downloaded: the real data is
    not public (see metadata/sources.tsv for how to request it).

Then makes the files read-only: raw data is never edited.

Usage (from the project folder):
    python scripts/get_data.py [synthetic|real] [--verify-only]
"""

import argparse
import hashlib
import os
import stat
import sys
from pathlib import Path

from make_synthetic_data import write_synthetic

ROOT = Path(__file__).resolve().parent.parent
CHECKSUMS = {
    "synthetic": ROOT / "metadata" / "checksums.sha256",
    "real": ROOT / "metadata" / "checksums-real.sha256",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def expected(checksum_file):
    pairs = (line.split(maxsplit=1) for line in checksum_file.read_text().splitlines() if line.strip())
    return {name.strip().lstrip("*"): value for value, name in pairs}


def problems(files):
    bad = []
    for name, value in files.items():
        path = ROOT / name
        if not path.exists():
            bad.append((name, "missing"))
        elif sha256(path) != value:
            bad.append((name, "checksum differs"))
    return bad


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dataset", nargs="?", default="synthetic", choices=["synthetic", "real"])
    parser.add_argument("--verify-only", action="store_true", help="only check the files")
    args = parser.parse_args()

    files = expected(CHECKSUMS[args.dataset])
    bad = problems(files)
    if bad and args.dataset == "synthetic" and not args.verify_only:
        for name, _ in bad:
            path = ROOT / name
            if path.exists():  # a changed file: replace it
                os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
                path.unlink()
            write_synthetic(path)
        bad = problems(files)

    for name, problem in bad:
        print(f"FAILED {name}: {problem}")
    if bad:
        if args.dataset == "real":
            print("The real data is not public: see metadata/sources.tsv and data/raw/README.md.")
        sys.exit(f"{len(bad)} of {len(files)} {args.dataset} data files are missing or changed")
    for name in files:
        path = ROOT / name
        os.chmod(path, path.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    print(f"OK: all {len(files)} {args.dataset} data files present, sha256 verified, read-only")


if __name__ == "__main__":
    main()