# Reproducibility notes

## Sanitization performed for the public-repository draft

The supplied research notebook contained machine-specific Windows paths and the archived `dataset_segments.csv` contained those absolute paths. This public draft:

1. replaces machine-specific paths with repository-relative data directories plus optional environment variables;
2. clears notebook outputs/execution counts;
3. reduces `dataset_segments.csv` source paths to source filenames only;
4. preserves all numerical result values;
5. adds `global_optima.csv`, `exact_optimum_rates.csv`, and `paper_claims_check.csv` derived from the archived result tables.

## Remaining item before calling the repository fully paper-reproducible

The supplied notebook uses PCA for its landscape projection, whereas the current manuscript describes and displays a shared metric-MDS embedding and an ETDD70 Greedy-vs-SA path figure. The code/source for those final manuscript figures was not part of the supplied notebook/result ZIP.

Add the final MDS/path figure-generation code (preferred), or at minimum the final figure source files with a short note explaining how they were produced.

## Synthetic tied optimum

The archived landscape summary reports two Synthetic global optima. `KEY_RESULTS.csv` contains only one representative maximizer because the original notebook uses `idxmax()`. This is not a numerical error, but manuscript wording should avoid implying that the listed maximizer is unique.
