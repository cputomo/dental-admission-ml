# Project structure

| Folder | What goes in it | Rule |
|--------|-----------------|------|
| `data/raw/` | Synthetic table (made by `scripts/get_data.py`) and the private spreadsheets (copied by hand) | Read-only, not committed |
| `data/processed/` | The tidy table made from the real spreadsheets | Rebuilt by the workflow, not committed |
| `metadata/` | Sources, checksums, the paper's tables, the spreadsheet layout, data dictionary | Committed |
| `scripts/` | Data, analysis, comparison and helper code | Committed |
| `config/` | Analysis settings (`config.yaml`) | Committed |
| `workflow/` | `Snakefile` | Committed |
| `notebooks/` | Exploration (`explore-students.ipynb`), outputs cleared | Committed |
| `reports/` | Quarto report source and bibliography | Source committed, HTML not |
| `results/` | Everything the workflow produces | Rebuilt, not committed |
| `docs/` | This file, the decision log, software versions, the rule graph | Committed |
| `envs/` | Conda exports of the Pixi environment | Generated |
| `containers/` | `Dockerfile` and `apptainer.def`, built from `pixi.lock` | Committed |
| `.github/workflows/` | The reproduce-from-a-clean-clone check | Committed |