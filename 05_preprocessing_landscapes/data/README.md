# Data setup

Raw real-world data are intentionally not included in this repository.

## Autism eye-tracking dataset

Dataset: *Eye-Tracking Dataset to Support the Research on Autism Spectrum Disorder*  
DOI: https://doi.org/10.6084/m9.figshare.20113592

Place the CSV experiment files in:

```text
data/autism/
```

## ETDD70

Dataset: *ETDD70: Eye-Tracking Dyslexia Dataset*  
DOI used in the study: https://doi.org/10.5281/zenodo.13332134

After extracting `data.zip`, place the relevant CSV files in:

```text
data/etdd70/
```

## Alternative paths

Instead of copying the data into this repository, set:

```text
AUTISM_DIR=<path to autism CSV directory>
ETDD70_DIR=<path to ETDD70 CSV directory>
```

The notebook selects the same deterministic 30-second segments using the fixed master seed and records the selected source filenames in `results/tables/dataset_segments.csv`.
