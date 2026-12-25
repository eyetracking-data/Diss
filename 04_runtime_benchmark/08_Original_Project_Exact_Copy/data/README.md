# Benchmark data

`clean/` contains the synthetic reference traces. `corrupted/` contains one corrupted version for every combination of sample count, missingness rate and missingness structure. Missingness is marked by `is_missing`; injected gross outliers are marked by `is_outlier`. All files use gzip-compressed CSV.

The synthetic trajectory contains fixation-like periods, smooth-pursuit-like periods and short saccade-like transitions at 120 Hz on a 1920 x 1080 coordinate system. The generator is implemented in `run_benchmark.py`.
