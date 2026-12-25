# Result notes

The primary timing statistic is the median of five timed runs after one warm-up execution. Absolute runtime values are machine- and implementation-dependent; comparisons should therefore be interpreted within the benchmark environment.

The reconstruction metrics use the known synthetic clean trace. `nrmse_missing_pct_diag` is the RMSE over x/y values at synthetically removed samples, expressed as a percentage of the 1920 x 1080 screen diagonal. It is included as a sanity check for the runtime-quality trade-off, not as a universal ranking of preprocessing methods.

`pareto` is calculated separately within each of the 18 scenarios. A pipeline is Pareto-optimal if no alternative in that scenario is both faster and lower-error.
