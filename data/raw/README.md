# data/raw

Input data exactly as received or made. Never edit these files: fix
problems in code and write the result to `data/processed/`. Nothing here is
committed to Git (see `.gitignore`); the scripts and the checksums are.

- `synthetic/students.tsv`: made by `pixi run get-data` (public, CC0).
- `real/*.xlsx`: the five cohort spreadsheets (private). Copy them here by
  hand from the authors' copy, then run `pixi run get-real-data`, which
  checks them against `metadata/checksums-real.sha256` and makes them
  read-only. Never put them anywhere else in the project, and never commit
  them: they are personal data.