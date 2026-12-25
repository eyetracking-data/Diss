# Upload notes

Upload/merge the files in this ZIP into the repository root while preserving the folder structure.

Included:
- notebooks/reproduce_landscape_figure.ipynb
- scripts/generate_landscape_figure.py
- docs/FIGURE_REPRODUCIBILITY.md
- figures/landscape_mds_coordinates.csv
- requirements-figures.txt

Not included because they already exist in the repository and are read by the notebook/script:
- results/cache/oracle_autism_512.csv
- results/cache/oracle_etdd70_512.csv
- results/cache/oracle_synthetic_512.csv

After upload, run from the repository root:

    pip install -r requirements-figures.txt
    python scripts/generate_landscape_figure.py

The script writes the reproduced figure to:
- figures/fig_pipeline_matrix_mds_landscapes_repro.png
- figures/fig_pipeline_matrix_mds_landscapes_repro.pdf

Recommendation:
Run the script once in the repository and commit the generated PNG/PDF as well, so both the final figure and its reproduction code are versioned.
