# Eye-Tracking Preprocessing Runtime Benchmark

> Note: this is the README of the original project. Its paths refer to the original layout, which is preserved in [`../08_Original_Project_Exact_Copy/`](../08_Original_Project_Exact_Copy/); the same files are also sorted into the numbered folders of this package.


Compact, dissertation-oriented benchmark of computational cost and reconstruction quality for ten eye-tracking preprocessing pipelines.

## Scope

The benchmark is intentionally modest: it is designed as supporting evidence for a dissertation section, not as a stand-alone paper. It isolates three factors that are directly relevant to preprocessing cost:

- sample count: 2,500 / 5,000 / 10,000 samples;
- missingness: 5% / 10% / 20%;
- missingness structure: random points versus contiguous block gaps.

All data are synthetic and therefore have a known clean reference. A fixed 0.5% rate of gross measurement outliers is added to each corrupted condition. Ten preprocessing pipelines are evaluated. Each pipeline-condition is timed five times after one warm-up run.

## Main files

- `benchmark_eye_tracking.ipynb` - guided notebook for inspection and reproduction.
- `run_benchmark.py` - complete benchmark runner.
- `data/clean/` - synthetic clean reference datasets.
- `data/corrupted/` - all corrupted benchmark inputs (`.csv.gz`).
- `results/benchmark_raw.csv` - all 180 condition-level results.
- `results/benchmark_summary.csv` - aggregated per-pipeline results.
- `results/experiment_design.csv` - compact experimental design table.
- `results/pipeline_definitions.csv` - exact pipeline definitions.
- `figures/` - publication-ready PNG and PDF figures.
- `report/Eye_Tracking_Preprocessing_Runtime_Benchmark.pdf` - full English benchmark report.
- `dissertation_section.tex` - dissertation-ready English subsection draft.

## Reproduction

Create an environment and install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_benchmark.py
```

The benchmark overwrites the generated data, result tables and figures using the fixed seed `20260914`.

## Interpretation boundary

Absolute runtimes depend on hardware, operating-system scheduling, library versions and thread settings. The reliable result is therefore the **relative computational profile within the benchmark environment**, not the exact millisecond value on another machine. Reconstruction quality is a controlled synthetic sanity check and should not be interpreted as a universal ranking on real eye-tracking data.
