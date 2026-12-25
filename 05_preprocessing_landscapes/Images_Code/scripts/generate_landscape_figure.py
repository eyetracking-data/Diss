#!/usr/bin/env python3
"""
Reproduce the paper's combined pipeline-space / MDS / landscape figure.

Expected repository layout
--------------------------
results/cache/oracle_autism_512.csv
results/cache/oracle_etdd70_512.csv
results/cache/oracle_synthetic_512.csv
figures/landscape_mds_coordinates.csv

The script intentionally uses the committed MDS coordinates for the paper figure.
This makes the horizontal geometry stable across environments and library versions.
The 3D heights and colors are derived directly from the oracle Q values.

Usage
-----
python scripts/generate_landscape_figure.py

Outputs
-------
figures/fig_pipeline_matrix_mds_landscapes_repro.png
figures/fig_pipeline_matrix_mds_landscapes_repro.pdf
"""

from __future__ import annotations

from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib import patches
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable


ORACLE_FILES = {
    "Autism": "results/cache/oracle_autism_512.csv",
    "ETDD70": "results/cache/oracle_etdd70_512.csv",
    "Synthetic": "results/cache/oracle_synthetic_512.csv",
}
MDS_FILE = "figures/landscape_mds_coordinates.csv"

STAGES = ["missing", "outlier", "normalization", "capping", "filtering"]

# The example is a real configuration from the 512-candidate product space.
EXAMPLE = {
    "missing": "linear",
    "outlier": "isolation_forest",
    "normalization": "robust",
    "capping": "screen",
    "filtering": "butterworth",
}


def find_repo_root(start: Path | None = None) -> Path:
    """Find the repository root from the current directory or one of its parents."""
    start = (start or Path.cwd()).resolve()
    candidates = [start, *start.parents]
    for candidate in candidates:
        if (candidate / ORACLE_FILES["Autism"]).exists():
            return candidate
    raise FileNotFoundError(
        "Could not locate the repository root. Run this script inside the "
        "Preprocessing-Landscapes repository."
    )


def ordered_unique(series: pd.Series) -> list[str]:
    return list(dict.fromkeys(series.astype(str).tolist()))


def load_inputs(root: Path):
    """Load oracle tables and the shared MDS coordinates, then validate them."""
    tables = {
        name: pd.read_csv(root / relpath)
        for name, relpath in ORACLE_FILES.items()
    }
    mds = pd.read_csv(root / MDS_FILE)

    required_oracle = {"config_id", *STAGES, "Q"}
    for name, df in tables.items():
        missing_cols = required_oracle.difference(df.columns)
        if missing_cols:
            raise ValueError(f"{name}: missing columns {sorted(missing_cols)}")
        if len(df) != 512 or df["config_id"].nunique() != 512:
            raise ValueError(f"{name}: expected exactly 512 unique configurations.")

    if not {"config_id", "mds_x", "mds_y"}.issubset(mds.columns):
        raise ValueError("MDS file must contain config_id, mds_x, and mds_y.")
    if len(mds) != 512 or mds["config_id"].nunique() != 512:
        raise ValueError("MDS file must contain exactly 512 unique configurations.")

    # All datasets must use the same configuration mapping.
    ref = tables["Autism"][["config_id", *STAGES]].sort_values("config_id").reset_index(drop=True)
    for name, df in tables.items():
        cur = df[["config_id", *STAGES]].sort_values("config_id").reset_index(drop=True)
        if not cur.equals(ref):
            raise ValueError(f"{name}: configuration mapping differs from Autism.")

    return tables, mds


def validate_search_space(df: pd.DataFrame) -> dict[str, list[str]]:
    """
    Validate the Cartesian product and Hamming-1 topology.

    For 4 x 4 x 4 x 2 x 4 choices, every pipeline has
    3 + 3 + 3 + 1 + 3 = 13 Hamming-1 neighbors.
    """
    options = {stage: ordered_unique(df[stage]) for stage in STAGES}
    sizes = [len(options[s]) for s in STAGES]
    if sizes != [4, 4, 4, 2, 4]:
        raise ValueError(f"Unexpected stage cardinalities: {dict(zip(STAGES, sizes))}")

    expected = int(np.prod(sizes))
    if expected != 512:
        raise ValueError(f"Expected 512 configurations, got product={expected}.")

    cfg = df[STAGES].astype(str).to_numpy()
    hamming = (cfg[:, None, :] != cfg[None, :, :]).sum(axis=2)
    degree = (hamming == 1).sum(axis=1)
    if not np.all(degree == 13):
        raise ValueError(
            "Hamming-1 topology validation failed: not every node has degree 13."
        )

    return options


def normalize_quality(df: pd.DataFrame) -> pd.Series:
    q = df["Q"].astype(float)
    span = q.max() - q.min()
    if span <= 0:
        return pd.Series(np.zeros(len(q)), index=df.index)
    return (q - q.min()) / span


def example_config_id(df: pd.DataFrame) -> int:
    mask = np.ones(len(df), dtype=bool)
    for stage, value in EXAMPLE.items():
        mask &= df[stage].astype(str).eq(value).to_numpy()
    hits = df.loc[mask, "config_id"]
    if len(hits) != 1:
        raise ValueError(f"Expected exactly one example pipeline, found {len(hits)}.")
    return int(hits.iloc[0])


def draw_matrix_panel(ax, options, df):
    """
    Draw one 256-pipeline capping slice.

    Rows: normalization (4)
    Columns: filtering (4)
    Each macro cell: 4x4 dots = missing-value x outlier combinations.
    """
    ax.set_axis_off()
    ax.set_xlim(0, 10.9)
    ax.set_ylim(0, 8.4)

    norm_opts = options["normalization"]
    filt_opts = options["filtering"]
    miss_opts = options["missing"]
    out_opts = options["outlier"]

    # Prefer the paper's display order if available.
    preferred_norm = ["none", "robust", "zscore", "minmax"]
    preferred_filt = ["none", "butterworth", "savgol", "fourier"]
    norm_opts = [x for x in preferred_norm if x in norm_opts] or norm_opts
    filt_opts = [x for x in preferred_filt if x in filt_opts] or filt_opts

    x0, y0 = 1.65, 1.25
    cell_w, cell_h = 1.48, 1.33
    grid_w, grid_h = 4 * cell_w, 4 * cell_h

    # Light panel background.
    ax.add_patch(
        patches.FancyBboxPatch(
            (0.05, 0.15), 7.62, 7.75,
            boxstyle="round,pad=0.04",
            facecolor="#fff8e8", edgecolor="#d2b36a", linewidth=1.0
        )
    )

    ax.text(0.18, 8.10, "(a) Pipeline configuration space (capping = screen)",
            fontsize=13.5, fontweight="bold", va="top")

    # Headers.
    ax.text(x0 + grid_w / 2, y0 + grid_h + 0.55, "Filtering method",
            ha="center", va="center", fontsize=10.5, fontweight="bold")
    ax.text(0.45, y0 + grid_h / 2, "Normalization method",
            ha="center", va="center", rotation=90, fontsize=10.5, fontweight="bold")

    # Macro cells and labels.
    for r, norm in enumerate(norm_opts):
        y = y0 + (3 - r) * cell_h
        ax.text(x0 - 0.12, y + cell_h / 2, norm.replace("zscore", "z-score").replace("minmax", "min-max"),
                ha="right", va="center", fontsize=9)
        for c, filt in enumerate(filt_opts):
            x = x0 + c * cell_w
            if r == 0:
                ax.text(x + cell_w / 2, y0 + grid_h + 0.12, filt,
                        ha="center", va="center", fontsize=8.4)
            ax.add_patch(
                patches.Rectangle(
                    (x, y), cell_w, cell_h,
                    facecolor="white", edgecolor="#c6a75f", linewidth=0.8
                )
            )

            # Inner 4x4 missing x outlier dots.
            pad_x, pad_y = 0.25, 0.23
            xs = np.linspace(x + pad_x, x + cell_w - pad_x, 4)
            ys = np.linspace(y + cell_h - pad_y, y + pad_y, 4)  # missing rows top -> bottom
            for iy in range(4):
                for ix in range(4):
                    ax.plot(xs[ix], ys[iy], "o", ms=3.6, color="#969696", zorder=3)

    # Example position: linear x isolation_forest within robust / butterworth.
    norm_r = norm_opts.index(EXAMPLE["normalization"])
    filt_c = filt_opts.index(EXAMPLE["filtering"])
    miss_i = miss_opts.index(EXAMPLE["missing"])
    out_i = out_opts.index(EXAMPLE["outlier"])
    x = x0 + filt_c * cell_w
    y = y0 + (3 - norm_r) * cell_h
    xs = np.linspace(x + 0.25, x + cell_w - 0.25, 4)
    ys = np.linspace(y + cell_h - 0.23, y + 0.23, 4)
    ex_x, ex_y = xs[out_i], ys[miss_i]
    ax.plot(ex_x, ex_y, "o", ms=7.0, color="#c72d1c", mec="white", mew=1.0, zorder=5)

    # Arrow + complete five-stage example.
    box_x, box_y = 7.88, 5.20
    ax.annotate(
        "", xy=(ex_x, ex_y), xytext=(box_x + 0.15, box_y + 0.60),
        arrowprops=dict(arrowstyle="->", lw=1.6, color="#c72d1c")
    )
    ax.add_patch(
        patches.FancyBboxPatch(
            (box_x, box_y), 2.72, 2.35,
            boxstyle="round,pad=0.08",
            facecolor="#fff0ed", edgecolor="#d96a5e", linewidth=0.9
        )
    )
    example_id = example_config_id(df)
    ax.text(box_x + 0.15, box_y + 2.10, "Example pipeline",
            fontsize=10.5, fontweight="bold", color="#9f1d14")
    lines = [
        f"config_id = {example_id}",
        f"M: {EXAMPLE['missing']}",
        f"O: {EXAMPLE['outlier'].replace('_', ' ')}",
        f"N: {EXAMPLE['normalization']}",
        f"C: {EXAMPLE['capping']}",
        f"F: {EXAMPLE['filtering']}",
    ]
    ax.text(box_x + 0.15, box_y + 1.78, "\n".join(lines),
            fontsize=8.4, va="top", family="monospace")

    # Count / cell-info box.
    info_y = 1.25
    ax.add_patch(
        patches.FancyBboxPatch(
            (7.88, info_y), 2.72, 3.45,
            boxstyle="round,pad=0.08",
            facecolor="#f5f5f5", edgecolor="#b9b9b9", linewidth=0.8
        )
    )
    info = (
        "Each cell:\n"
        "4 × 4 = 16 pipelines\n"
        "(missing × outlier)\n\n"
        "One capping setting:\n"
        "4 × 4 × 16 = 256\n\n"
        "Two capping choices:\n"
        "2 × 256 = 512"
    )
    ax.text(8.05, info_y + 3.18, info, fontsize=8.9, va="top")

    ax.text(x0 + grid_w / 2, 0.68,
            "Each macro cell contains all 4 × 4 missing-value × outlier combinations.",
            ha="center", va="center", fontsize=8.2)


def draw_mds_panel(ax, mds, example_id):
    ax.scatter(
        mds["mds_x"], mds["mds_y"],
        s=13, facecolor="#8f8f8f", edgecolor="#3f3f3f", linewidth=0.3, alpha=0.9
    )
    ex = mds.loc[mds["config_id"].eq(example_id)].iloc[0]
    ax.scatter(
        [ex["mds_x"]], [ex["mds_y"]],
        s=55, marker="o", facecolor="#c72d1c", edgecolor="white", linewidth=0.8, zorder=5
    )
    ax.set_title("(b) Shared MDS embedding of the pipeline space",
                 loc="left", fontsize=13.5, fontweight="bold")
    ax.set_xlabel("MDS 1")
    ax.set_ylabel("MDS 2")
    ax.grid(False)
    ax.set_aspect("equal", adjustable="box")


def draw_landscape_panel(ax, merged, title, panel_letter, cmap="viridis"):
    x = merged["mds_x"].to_numpy()
    y = merged["mds_y"].to_numpy()
    z = merged["Q_norm"].to_numpy()

    tri = mtri.Triangulation(x, y)
    ax.plot_trisurf(
        tri, z, cmap=cmap, norm=Normalize(0, 1),
        linewidth=0.10, antialiased=True, alpha=0.88
    )
    ax.scatter(
        x, y, z, c=z, cmap=cmap, norm=Normalize(0, 1),
        s=7, depthshade=False, edgecolors="none"
    )

    ax.set_title(f"({panel_letter}) {title}", loc="left", fontsize=13.0, fontweight="bold")
    ax.set_xlabel("MDS 1", labelpad=3)
    ax.set_ylabel("MDS 2", labelpad=3)
    ax.set_zlabel(r"$Q_D$", labelpad=3)
    ax.set_zlim(0, 1)
    ax.view_init(elev=24, azim=-55)

    # Make panes visually light.
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_alpha(0.06)


def build_figure(root: Path, output_stem: Path | None = None):
    tables, mds = load_inputs(root)
    options = validate_search_space(tables["Autism"])
    ex_id = example_config_id(tables["Autism"])

    merged = {}
    for name, df in tables.items():
        cur = df[["config_id", "Q"]].copy()
        cur["Q_norm"] = normalize_quality(df)
        merged[name] = mds.merge(cur, on="config_id", how="one_to_one").sort_values("config_id")

    fig = plt.figure(figsize=(15.6, 9.1), constrained_layout=False)
    gs = fig.add_gridspec(
        nrows=2, ncols=12,
        height_ratios=[1.03, 0.97],
        left=0.035, right=0.965, top=0.955, bottom=0.065,
        hspace=0.27, wspace=0.46
    )

    ax_a = fig.add_subplot(gs[0, :7])
    ax_b = fig.add_subplot(gs[0, 7:12])
    draw_matrix_panel(ax_a, options, tables["Autism"])
    draw_mds_panel(ax_b, mds, ex_id)

    ax_c = fig.add_subplot(gs[1, 0:4], projection="3d")
    ax_d = fig.add_subplot(gs[1, 4:8], projection="3d")
    ax_e = fig.add_subplot(gs[1, 8:12], projection="3d")
    draw_landscape_panel(ax_c, merged["Autism"], "Autism", "c")
    draw_landscape_panel(ax_d, merged["ETDD70"], "ETDD70", "d")
    draw_landscape_panel(ax_e, merged["Synthetic"], "Synthetic", "e")

    # One shared colorbar for all three landscapes.
    sm = ScalarMappable(norm=Normalize(0, 1), cmap="viridis")
    sm.set_array([])
    cbar_ax = fig.add_axes([0.972, 0.105, 0.012, 0.305])
    cbar = fig.colorbar(sm, cax=cbar_ax)
    cbar.set_label(r"Normalized $Q_D$")

    if output_stem is None:
        output_stem = root / "figures" / "fig_pipeline_matrix_mds_landscapes_repro"

    output_stem = Path(output_stem)
    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".png"), dpi=300, bbox_inches="tight")
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight")
    return fig, options, ex_id


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root", type=Path, default=None,
        help="Repository root. By default it is discovered automatically."
    )
    parser.add_argument(
        "--output", type=Path, default=None,
        help="Output stem without extension."
    )
    args = parser.parse_args()

    root = args.root.resolve() if args.root else find_repo_root()
    fig, options, ex_id = build_figure(root, args.output)

    print("Search-space cardinalities:")
    for stage in STAGES:
        print(f"  {stage:14s}: {len(options[stage])} -> {options[stage]}")
    print("Total configurations: 512")
    print("Hamming-1 degree per node: 13")
    print(f"Example pipeline config_id: {ex_id}")
    print("Saved exact data-driven figure as PNG and PDF.")


if __name__ == "__main__":
    main()
