# Decision log

Choices made while rebuilding the analysis of Lestari et al. (2024), and why.

- 2026-11-30: The real student records stay out of the repository (personal
  data, IREC 2022-001). `pixi run reproduce` uses synthetic data made from
  the paper's published tables; the same pipeline runs on the real data
  locally (`pixi run reproduce-real`).
- 2026-11-30: The merge follows the notebooks: per cohort, sociodemographic
  and pre-university sheets joined on the student ID (students in both),
  exam sheets added; 286 students. Students with a missing input variable
  or grade are left out per subject, as in the paper (258 in Year 1, 252 in
  Year 2).
- 2026-11-30: 7 student IDs appear in two cohorts (6 of them with the same
  admission record). Kept, as in the paper; a later analysis could keep one
  record per student.
- 2026-11-30: 9 Pharmacology and 3 Dental Material Science marks are
  written as "x > y" in the spreadsheets. We keep x. The grade is the same
  either way; the correlations change by less than 0.01.
- 2026-11-30: Macro precision, recall and F1 use `zero_division=0` (a grade
  that is never predicted counts as 0), which is what the paper's tables
  report. The notebooks also printed versions with `zero_division=1`, for
  example a precision of 0.89 instead of 0.14 for Oral Biology.
- 2026-11-30: The paper rounded accuracy, precision, recall and F1, but cut
  off the false positive rate and log loss after two decimals.
  `scripts/compare_to_paper.py` applies the same rules.
- 2026-11-30: Logistic regression keeps scikit-learn's default
  `max_iter: 100`, as in the paper, although it never converges on these
  data (the report prints how often it does).
- 2026-11-30: Added a baseline that always predicts the most common grade of
  the training set (fitted before SMOTE), to show what the admission
  variables add.
- 2026-11-30: Same `pixi.lock`, same seeds, different processor: results of
  single splits differ between macOS (Apple silicon), Linux arm64 and Linux
  x86_64. On the synthetic data, 11 of the 40 rows of `paper.tsv` differ
  between macOS and Linux x86_64 (accuracy by up to 0.02), mostly logistic
  regression, whose unfinished optimisation magnifies the last-digit
  differences of the numerical libraries; SMOTE gives identical training
  sets everywhere. Means over 100 splits differ by at most 0.0034, so the
  conclusions hold. On the real data, Linux x86_64 (as Colab) reproduces
  all 32 accuracies of Table 4, macOS 31 (Microbiology LR 0.31 instead of
  0.34). We report summaries over many splits, and say which system a
  single-split number comes from.
- 2026-11-30: Repeated splits are stratified, so every training set has
  enough students of each grade for SMOTE: without stratification, SMOTE
  fails on some splits (the Break it of lesson 09). The paper's single split
  is kept as it was, not stratified.
- 2026-11-30: The paper's correlations (r, computed in SPSS) could not be
  reproduced: Pearson r of the final or the average CGPA with the mark, or
  with the grade, gives other values. We report r for both CGPAs.