# CIRRUS – Clean Intelligent Refinement for Real-time User Sight Data

> **Dissertation artefact.** This folder contains CIRRUS, the eye-tracking preprocessing demonstrator that preceded CIRRUS++, reported in Chapter 9 (Interactive Quality-Aware Preprocessing) of the dissertation *Preprocessing of Time-Series Data with a Focus on Eye Tracking* (Jennifer Landes, University of Regensburg). It was taken from [eyetracking-data/CIRRUS](https://github.com/eyetracking-data/CIRRUS) at commit [`1c4efc4`](https://github.com/eyetracking-data/CIRRUS/tree/1c4efc427225f8e474001971d39a87bac739708c) (2026-06-14). Licences: see [LICENSE](../LICENSE) and [LICENSE-DATA.md](../LICENSE-DATA.md) unless this folder states otherwise. Overview of all experiments: [../README.md](../README.md).

CIRRUS is a Streamlit application that provides an interactive and transparent workflow for preprocessing eye-tracking signals. It implements empirically grounded heuristics for missing-value imputation, outlier detection, and normalisation and visualises the effect of different preprocessing strategies in real time. It replaces trial-and-error preprocessing with a structured and explainable process.

## Features

- Automated profiling of eye-tracking features (missingness, outlier rate, skewness, kurtosis)
- Rule-based recommendations for imputation, outlier handling, and normalisation
- Interactive visualisation of several preprocessing methods for direct comparison
- Configurable pipeline execution (missing values → outliers → scaling)
- Summary statistics before and after processing
- CSV export of the cleaned data
- Optional visual smoothing (Butterworth filter, Fourier smoothing, clipping)

## Files in this folder

| Path | Content |
|---|---|
| `eye_tracking_app2.py` | The CIRRUS application (CIRRUS 1.0, demo-paper version). |
| `Eye-Tracking Preprocessing Tool.pdf` | Printout of the application interface (four pages). |
| `Frage 1–3_001_Anonymous 09-05-23 12h04m.csv` | Example recordings from the in-house eye-tracking study (see [`../01_downstream_pipelines`](../01_downstream_pipelines)). |
| `evaluation/` | Preliminary evaluation (recommendations on two datasets, controlled degradation, downstream comparison); see [`evaluation/evaluation.md`](evaluation/evaluation.md). |
| `Cirrus++/` | Early CIRRUS++ prototype (`cirrus++.py`) with synthetic test data; see [`Cirrus++/README_CIRRUS_++.md`](Cirrus++/README_CIRRUS_++.md). The full CIRRUS++ system is in [`../10_cirrus_plus_plus`](../10_cirrus_plus_plus). |

## Installation

Python 3.11 is recommended.

```bash
pip install -r requirements.txt
```

## Running the application

```bash
streamlit run eye_tracking_app2.py
```

The application opens in the browser at `http://localhost:8501`.

## Usage

1. Upload a CSV file.
2. Inspect data quality (missing rate, outlier rate, skewness, kurtosis).
3. View the heuristic recommendations for
   - missing-value imputation (LOCF, KNN, MICE, etc.),
   - outlier detection (z-score, IQR, MAD, winsorisation, Isolation Forest),
   - normalisation (z-score, min–max, RobustScaler).
4. Compare methods in interactive plots.
5. Apply the chosen preprocessing pipeline.
6. Export the cleaned data as CSV.

## Methodology

CIRRUS implements domain-specific preprocessing heuristics based on prior empirical studies:

- Low missingness (< 5 %): LOCF or mean imputation
- Moderate missingness (5–20 %): KNN or MICE
- Gaussian-like distributions with few outliers: z-score
- Heavy skew or high outlier rate (> 15 %): MAD or Isolation Forest
- Normalisation chosen by distribution shape: z-score for near-Gaussian data, min–max for gaze features, RobustScaler for pupil or heavy-tailed features

These rules form a three-dimensional decision space reflecting the interaction between missingness, outliers, and skewness. The rules of this early version were later revised and extended in CIRRUS++.

## Evaluation notebook

`evaluation/cirrus_evaluation.ipynb` was run on local copies of the autism dataset and the in-house dataset. Before rerunning it, set `AUTISM_DIR` and the cheating/non-cheating folders at the top of the notebook to your local data folders; the stored paths (`C:\Users\...`) refer to the original working copy.

## Extensibility

CIRRUS is built from modular helper functions for imputation, outlier detection, normalisation, visualisation, and heuristic decisions. New techniques or metrics can be added by extending these components, and the functions can be reused in other analysis workflows or scikit-learn pipelines.

## License

Code in this folder is released under the MIT licence ([../LICENSE](../LICENSE)); data, result tables, and figures are released under CC BY 4.0 ([../LICENSE-DATA.md](../LICENSE-DATA.md)). External datasets keep their original licences and terms.

## Contact

Jennifer Landes, University of Regensburg, jennifer.landes@informatik.uni-regensburg.de
