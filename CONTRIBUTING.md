# Contributing

Thank you for helping. This is a small research project, so the process is simple:

1. Open an issue describing the problem or idea before larger changes.
2. Fork the repository, make a branch, and check that `pixi run reproduce`
   still works on your computer.
3. Open a pull request. The *Reproduce* check must pass before merging.

Never commit student records or anything derived from them row by row:
`data/` and `results/` are not committed, and `.gitignore` blocks
spreadsheets. Commit `pixi.toml` and `pixi.lock` together, and record
analysis decisions in `docs/decisions.md`.