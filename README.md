# Research Artefacts: Preprocessing of Time-Series Data with a Focus on Eye Tracking

This repository collects the code, data, results, and documentation of all experiments in the dissertation

> Jennifer Landes. *Preprocessing of Time-Series Data with a Focus on Eye Tracking.* Dr.-Ing. dissertation, Faculty of Computer Science and Data Science, University of Regensburg.

Each experiment has its own folder with a README that describes its contents, how to reproduce the results, and where the results appear in the dissertation. The folders are copies of the original experiment repositories at the commits listed below; the original repositories remain available.

## Experiments

| Folder | Content | Dissertation section | Source repository |
|---|---|---|---|
| [`01_downstream_pipelines`](01_downstream_pipelines/) | In-house eye-tracking data, feature engineering, classifier comparison, downstream pipeline experiments | 6, 7.2 | [eyetracking_Cheating](https://github.com/eyetracking-data/eyetracking_Cheating/tree/bd30004b99cd2dd55e482bff545027a2f649272a) @ `bd30004` |
| [`02_cumulus`](02_cumulus/) | Controlled reference-based evaluation of preprocessing methods and complete configurations | 7.3 | [CUMULUS](https://github.com/eyetracking-data/CUMULUS/tree/d991d8e5aeb1860db7316f7d2dd0443a3a456537) @ `d991d8e` |
| [`03_nimbus`](03_nimbus/) | Intrinsic audit of 25 configurations on five corpora, reconstruction benchmark, synthetic ground truth | 7.4 | [Nimbus](https://github.com/eyetracking-data/Nimbus/tree/04ace7845bf7f51c1eee7fdddfb4b8b818c6c143) @ `04ace78` |
| [`04_runtime_benchmark`](04_runtime_benchmark/) | Runtime and reconstruction benchmark of ten representative pipelines | 7.5 | [RunTime](https://github.com/eyetracking-data/RunTime/tree/f8698259d672685112b20c6111ebf15953514aff) @ `f869825` |
| [`05_preprocessing_landscapes`](05_preprocessing_landscapes/) | Landscape measurements and search traces for the 512-pipeline study | 7.6 | [Preprocessing-Landscapes](https://github.com/eyetracking-data/Preprocessing-Landscapes/tree/c0279e3e22b68bf6db4d18d4b3a7497321ebae85) @ `c0279e3` |
| [`06_operator_order`](06_operator_order/) | Paired experiment on repair-stage order with fixed synthetic signals | 8.2 | [Steps_Order](https://github.com/eyetracking-data/Steps_Order/tree/f622ef1fd8a487ad1a90feb2752c3b91f2cb51d5) @ `f622ef1` |
| [`07_egid_gap_imputation`](07_egid_gap_imputation/) | Gap-aware imputation: implementation, benchmark, selectors, provenance | 8.3 | [EGID](https://github.com/eyetracking-data/EGID/tree/776d124bbeeb7f4074a860d185a9fae21ee98d41) @ `776d124` |
| [`08_stratus`](08_stratus/) | Selective local preprocessing with temporal coupling | 8.4 | [STRATUS](https://github.com/eyetracking-data/STRATUS/tree/6a13dc25090fc75de46a0e71ea3f5778c4cef045) @ `6a13dc2` |
| [`09_cirrus`](09_cirrus/) | Eye-tracking preprocessing demonstrator (predecessor of CIRRUS++) | 9 | [CIRRUS](https://github.com/eyetracking-data/CIRRUS/tree/1c4efc427225f8e474001971d39a87bac739708c) @ `1c4efc4` |
| [`10_cirrus_plus_plus`](10_cirrus_plus_plus/) | Interactive quality-aware preprocessing system and cross-domain index evaluation | 9 | [CIRRUS_Plus_Plus](https://github.com/eyetracking-data/CIRRUS_Plus_Plus/tree/53596e0a80438b226b21f4534703ee6076acfd20) @ `53596e0` |

The numbering follows the order of the dissertation: global pipeline evaluation (Chapter 7), generalisation and local adaptation (Chapter 8), and interactive operationalisation (Chapter 9).

## Using the folders

- Every folder is self-contained. Install its dependencies from the `requirements.txt` or `pyproject.toml` in that folder, ideally in a separate virtual environment per folder, because the experiments use different package versions.
- External datasets (for example GazeBase, GazeBaseVR, ZuCo 2.0, ETDD70, Hollywood Gaze, EyeT4Empathy, the DWD weather records, and LargeST) are not redistributed; the folder READMEs describe how to obtain them and where to place them.
- Some notebooks were run on local copies of the data and still show the original local paths in their stored outputs. The folder READMEs explain which path to set before rerunning them.
- The in-house eye-tracking recordings in `01_downstream_pipelines` (and the examples in `09_cirrus`) are anonymised. Participants agreed to the anonymous use of their data for research purposes.

## Licences

- **Code:** MIT licence, see [LICENSE](LICENSE).
- **Data, result tables, and figures:** CC BY 4.0, see [LICENSE-DATA.md](LICENSE-DATA.md).
- Folders with their own licence files (`03_nimbus`, `07_egid_gap_imputation`, `08_stratus`) keep them; they are compatible with the licences above.
- External datasets keep their original licences and terms.

## Citation

If you use these artefacts, please cite the dissertation and, where available, the publication of the respective experiment listed in the folder README. Citation metadata for this collection is in [CITATION.cff](CITATION.cff).

## Contact

Jennifer Landes, University of Regensburg, jennifer.landes@informatik.uni-regensburg.de
