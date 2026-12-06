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