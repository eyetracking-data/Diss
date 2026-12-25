# Eye-Tracking Preprocessing Runtime Benchmark — Complete Package

This archive contains **all files produced for the benchmark**, plus an exact copy of the original project folder.

## Start here

- `01_Notebook/benchmark_eye_tracking_EXECUTED.ipynb` — executed Jupyter notebook with stored outputs.
- `01_Notebook/benchmark_eye_tracking_EXECUTED.html` — browser-viewable notebook export (if available).
- `02_Report_and_Dissertation/Eye_Tracking_Preprocessing_Runtime_Benchmark.pdf` — complete English report.
- `02_Report_and_Dissertation/dissertation_section.tex` — dissertation-ready English LaTeX subsection.
- `03_Results/benchmark_raw.csv` — all raw benchmark results.
- `03_Results/benchmark_summary.csv` — aggregated benchmark results.
- `03_Results/experiment_design.csv` — experimental design.
- `03_Results/pipeline_definitions.csv` — definitions of all ten preprocessing pipelines.
- `04_Data/` — clean synthetic ground-truth datasets and all corrupted variants.
- `05_Figures/` — all figures as PNG and PDF.
- `06_Code_and_Reproducibility/run_benchmark.py` — reproducible benchmark script.
- `06_Code_and_Reproducibility/requirements.txt` — Python dependencies.
- `07_Project_Documentation/` — README, result notes and original manifest.
- `08_Original_Project_Exact_Copy/` — exact copy of the complete original project directory, included so that no generated file is omitted.

## Results files included

The `03_Results` folder contains:

- `benchmark_raw.csv`
- `benchmark_summary.csv`
- `experiment_design.csv`
- `pipeline_definitions.csv`
- `gap_structure_quality.csv`
- `missingness_sensitivity_n10000_random.csv`
- `selected_n10000_m10.csv`
- `system_info.json`

## Data included

- Clean synthetic datasets for 2,500 / 5,000 / 10,000 samples.
- Corrupted versions for 5%, 10%, and 20% missingness.
- Random missingness and block-gap missingness variants.

The notebook is already executed: all 9 code cells have execution counts and stored outputs where applicable.
