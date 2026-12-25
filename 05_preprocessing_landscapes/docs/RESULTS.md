# Results mapped to the manuscript

The archived result bundle supports the quantitative claims in RQ2–RQ4.

## RQ2 — Landscape structure

- Autism: 1 local-optimum node, 1 plateau, 1 basin; normalized ruggedness 0.088; neutrality 0.004; FDC -0.638.
- ETDD70: 16 local-optimum nodes, 2 plateaus, 2 basins; largest basin fraction 0.516; normalized ruggedness 0.135; neutrality 0.320; FDC -0.331.
- Synthetic: 5 local-optimum nodes, 4 plateaus, 3 basins; normalized ruggedness 0.080; neutrality 0.087; FDC -0.330.

Primary source: `results/tables/landscape_summary.csv`.

## RQ3 — Search

At budget 64:

- Autism: Random mean normalized regret 0.109; Greedy/SA/BO reach near-optimal success 1.0. Greedy uses 41.6 evaluations on average.
- ETDD70: Random 0.014 / 1.000; Greedy 0.126 / 0.400; SA 0.047 / 0.767; BO 0.092 / 0.567 (mean normalized regret / near-optimal success).
- Synthetic: Random 0.00112; Greedy 0.00152; SA 0.00044; BO 0.0000148 mean normalized regret; all have near-optimal success 1.0.

Exact-optimum hit rates are stored separately in `exact_optimum_rates.csv`.

Primary sources: `final_budget_summary.csv`, `evaluation_usage_summary.csv`, `pairwise_wilcoxon_holm.csv`, and `search_trajectories.csv`.

## RQ4 — Synthetic external validation

- Spearman rho(Q, -RMSE) = 0.571.
- Spearman rho(Q, -MAE) = 0.578.
- Two pipelines tie for the maximum intrinsic score Q = 0.88995; both have RMSE 60.76 px.
- The minimum-RMSE pipeline reaches 53.14 px and ranks 339th by intrinsic Q.

Primary sources: `synthetic_objective_alignment.csv`, `oracle_synthetic_512.csv`, and `global_optima.csv`.
