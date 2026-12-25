# Eye-Tracking Preprocessing Runtime Benchmark

> **Dissertation artefact.** This folder contains the runtime and cost--quality benchmark, reported in Section 7.5 (Runtime and Cost-Quality Benchmark) of the dissertation *Preprocessing of Time-Series Data with a Focus on Eye Tracking* (Jennifer Landes, University of Regensburg). It was taken from [eyetracking-data/RunTime](https://github.com/eyetracking-data/RunTime) at commit [`f869825`](https://github.com/eyetracking-data/RunTime/tree/f8698259d672685112b20c6111ebf15953514aff) (2026-09-15). Licences: see [LICENSE](../LICENSE) and [LICENSE-DATA.md](../LICENSE-DATA.md) unless this folder states otherwise. Overview of all experiments: [../README.md](../README.md).

Controlled benchmark of runtime and reconstruction quality for ten representative preprocessing pipelines on synthetic 120-Hz gaze trajectories with known ground truth, varying sequence length, missingness rate, and gap structure (random vs. block gaps).

## Start here

[`00_START_HERE.md`](00_START_HERE.md) describes every folder. In short:

| Folder | Content |
|---|---|
| `01_Notebook/` | Executed Jupyter notebook with stored outputs (and HTML export). |
| `02_Report_and_Dissertation/` | Complete English report (PDF) and the LaTeX subsection used for the dissertation. |
| `03_Results/` | Raw and aggregated benchmark results, experimental design, pipeline definitions, system information. |
| `04_Data/` | Clean synthetic datasets (2,500 / 5,000 / 10,000 samples) and corrupted variants (5 %, 10 %, 20 % missingness; random and block gaps). |
| `05_Figures/` | All figures as PNG and PDF. |
| `06_Code_and_Reproducibility/` | `run_benchmark.py` and `requirements.txt`. |
| `07_Project_Documentation/` | Original README, result notes, and manifest. The paths in `README_original.md` refer to the original project layout preserved in `08_Original_Project_Exact_Copy/`. |
| `08_Original_Project_Exact_Copy/` | Exact copy of the original project directory. |

`00_COMPLETE_FILE_LIST.csv` / `.txt` list every file with its size.

## Reproduce

```bash
pip install -r 06_Code_and_Reproducibility/requirements.txt
python 06_Code_and_Reproducibility/run_benchmark.py
```

## License

Code in this folder is released under the MIT licence ([../LICENSE](../LICENSE)); data, result tables, and figures are released under CC BY 4.0 ([../LICENSE-DATA.md](../LICENSE-DATA.md)). External datasets keep their original licences and terms.
