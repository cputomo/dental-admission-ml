# scripts

Code of this project. Run every script from the project folder, through
Pixi (`pixi run python scripts/NAME.py`), or through the tasks in
`pixi.toml`.

| Script | What it does |
|--------|--------------|
| `make_synthetic_data.py` | Makes the synthetic student table from the paper's Tables 1 and 4 |
| `get_data.py` | Makes or checks the input data (checksums), then makes it read-only |
| `merge_cohorts.py` | Merges the five real spreadsheets into one tidy table (real data only) |
| `dentalml.py` | Models, splits and metrics, shared by `evaluate.py` and the report |
| `evaluate.py` | Runs the paper's protocol, the repeated splits or the correlations |
| `compare_results.py` | Checks that two runs gave identical result tables |
| `compare_to_paper.py` | Compares the real-data results with Table 4 of the paper |