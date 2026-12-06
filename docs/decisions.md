# Decision log

Choices made while rebuilding the analysis of Lestari et al. (2024), and why.

- 2026-11-30: The real student records stay out of the repository (personal
  data, IREC 2022-001). `pixi run reproduce` uses synthetic data made from
  the paper's published tables; the same pipeline runs on the real data
  locally (`pixi run reproduce-real`).