# Reproducing the preprocessing-landscape figure

This folder documents the data-driven construction of the paper figure that combines the pipeline configuration space, the shared MDS embedding, and the three dataset-specific landscapes.

## 1. Search space

Each pipeline is a five-stage categorical configuration

\[
p=(M,O,N,C,F)
\]

with:

- 4 missing-value methods,
- 4 outlier methods,
- 4 normalization methods,
- 2 capping choices,
- 4 filtering methods.

Therefore,

\[
4\times4\times4\times2\times4=512
\]

unique pipeline configurations are evaluated.

The oracle tables in `results/cache/` are the authoritative mapping between `config_id` and the five stage choices.

## 2. Neighborhood topology

Two pipelines are neighbors when they differ in exactly one stage choice:

\[
d_H(p_i,p_j)=1.
\]

Because the stage cardinalities are \(4,4,4,2,4\), each node has

\[
3+3+3+1+3=13
\]

Hamming-1 neighbors.

The reproduction script verifies this directly from the oracle configuration table before drawing the figure.

## 3. Shared MDS embedding

`figures/landscape_mds_coordinates.csv` contains one shared 2D coordinate pair for each of the 512 `config_id` values.

These coordinates were derived from pairwise Hamming distances and are reused for every dataset. They are committed so the paper geometry remains stable across software/library versions.

The MDS axes are projection coordinates only. They do not represent individual preprocessing stages.

## 4. Dataset-specific landscape heights

The script reads the actual intrinsic quality value `Q` from:

- `results/cache/oracle_autism_512.csv`
- `results/cache/oracle_etdd70_512.csv`
- `results/cache/oracle_synthetic_512.csv`

For visualization only, `Q` is normalized separately within each dataset:

\[
Q_D^{norm}(p)=
\frac{Q_D(p)-Q_D^{min}}
{Q_D^{max}-Q_D^{min}}.
\]

The shared MDS coordinates define the horizontal position; normalized quality defines height and color.

## 5. Figure panels

### Panel (a): pipeline configuration space

The figure shows one capping slice (`screen`):

- rows = normalization methods,
- columns = filtering methods,
- each macro cell = a 4 × 4 mini-grid of missing-value × outlier choices.

Hence one capping slice contains \(4\times4\times16=256\) pipelines. The second capping choice has the same structure, giving \(2\times256=512\).

A real example pipeline is highlighted:

`linear | isolation_forest | robust | screen | butterworth`

The script resolves its `config_id` from the oracle table rather than hard-coding the ID.

### Panel (b): shared MDS embedding

All 512 committed MDS coordinates are plotted directly. The highlighted example pipeline is shown at its exact shared position.

### Panels (c)–(e): Autism, ETDD70, Synthetic

For each dataset, the exact `Q` values from the corresponding oracle table are merged by `config_id` with the same MDS coordinates.

A single shared colorbar is used for normalized \(Q_D\).

The triangulated surface is a visual interpolation only. Local optima, plateaus, neutrality, ruggedness, basins, and FDC are defined and computed on the discrete Hamming-1 graph, not on the interpolated surface.

## 6. Run

From the repository root:

```bash
pip install -r requirements-figures.txt
python scripts/generate_landscape_figure.py
```

The script writes:

- `figures/fig_pipeline_matrix_mds_landscapes_repro.png`
- `figures/fig_pipeline_matrix_mds_landscapes_repro.pdf`

The notebook in `notebooks/reproduce_landscape_figure.ipynb` walks through the same construction interactively.
