from __future__ import annotations

import json
import math
import os
import platform
import sys
import time
from pathlib import Path

# Reduce benchmark noise from implicit BLAS thread pools where possible.
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')
os.environ.setdefault('NUMEXPR_NUM_THREADS', '1')

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import median_filter
from scipy.signal import butter, filtfilt
from sklearn.ensemble import IsolationForest
from sklearn.impute import KNNImputer

ROOT = Path(__file__).resolve().parent
DATA_CLEAN = ROOT / 'data' / 'clean'
DATA_CORRUPT = ROOT / 'data' / 'corrupted'
RESULTS = ROOT / 'results'
FIGURES = ROOT / 'figures'
for p in [DATA_CLEAN, DATA_CORRUPT, RESULTS, FIGURES]:
    p.mkdir(parents=True, exist_ok=True)

FS = 120.0
SCREEN_W = 1920.0
SCREEN_H = 1080.0
SCREEN_DIAG = float(np.hypot(SCREEN_W, SCREEN_H))
SIZES = [2500, 5000, 10000]
MISSING_RATES = [0.05, 0.10, 0.20]
GAP_TYPES = ['random', 'block']
REPEATS = 5
BASE_SEED = 20260914


def smoothstep(u: np.ndarray) -> np.ndarray:
    return u * u * (3.0 - 2.0 * u)


def generate_clean_et(n: int, fs: float, seed: int) -> pd.DataFrame:
    """Generate a reproducible synthetic gaze trace with fixations, pursuits and saccades."""
    rng = np.random.default_rng(seed)
    x = np.empty(n, dtype=float)
    y = np.empty(n, dtype=float)
    state = np.empty(n, dtype=object)
    i = 0
    current = np.array([SCREEN_W / 2, SCREEN_H / 2], dtype=float)

    while i < n:
        mode = 'fixation' if rng.random() < 0.68 else 'pursuit'
        if mode == 'fixation':
            dur = int(rng.uniform(0.35, 1.20) * fs)
            dur = max(8, min(dur, n - i))
            target = np.array([
                rng.uniform(0.12 * SCREEN_W, 0.88 * SCREEN_W),
                rng.uniform(0.12 * SCREEN_H, 0.88 * SCREEN_H),
            ])
            # short saccade from current point to target
            if i > 0 and dur > 10:
                sdur = min(int(rng.uniform(0.025, 0.065) * fs), dur // 3)
                if sdur >= 2:
                    u = np.linspace(0, 1, sdur)
                    w = smoothstep(u)[:, None]
                    path = current[None, :] * (1 - w) + target[None, :] * w
                    path += rng.normal(0, 2.0, size=path.shape)
                    x[i:i+sdur], y[i:i+sdur] = path[:, 0], path[:, 1]
                    state[i:i+sdur] = 'saccade'
                    i += sdur
                    dur -= sdur
                    if i >= n:
                        break
            dur = min(dur, n - i)
            if dur > 0:
                jitter = rng.normal(0, [4.5, 4.0], size=(dur, 2))
                # mild correlated drift during fixation
                drift = np.cumsum(rng.normal(0, [0.10, 0.10], size=(dur, 2)), axis=0)
                pts = target + jitter + drift
                x[i:i+dur], y[i:i+dur] = pts[:, 0], pts[:, 1]
                state[i:i+dur] = 'fixation'
                current = pts[-1]
                i += dur
        else:
            dur = int(rng.uniform(0.55, 1.80) * fs)
            dur = max(12, min(dur, n - i))
            end = np.array([
                rng.uniform(0.15 * SCREEN_W, 0.85 * SCREEN_W),
                rng.uniform(0.15 * SCREEN_H, 0.85 * SCREEN_H),
            ])
            u = np.linspace(0, 1, dur)
            # smooth pursuit path with low-amplitude curvature
            w = smoothstep(u)[:, None]
            pts = current[None, :] * (1 - w) + end[None, :] * w
            curve = np.sin(np.pi * u)[:, None] * rng.normal(0, [28, 20], size=(1, 2))
            pts += curve + rng.normal(0, 3.5, size=(dur, 2))
            x[i:i+dur], y[i:i+dur] = pts[:, 0], pts[:, 1]
            state[i:i+dur] = 'pursuit'
            current = pts[-1]
            i += dur

    x = np.clip(x, 0, SCREEN_W)
    y = np.clip(y, 0, SCREEN_H)
    t = np.arange(n) / fs
    pupil = 3.25 + 0.22 * np.sin(2 * np.pi * 0.035 * t) + 0.08 * np.sin(2 * np.pi * 0.11 * t)
    pupil += np.random.default_rng(seed + 999).normal(0, 0.035, size=n)
    return pd.DataFrame({
        'sample': np.arange(n, dtype=int),
        'time_s': t,
        'x': x,
        'y': y,
        'pupil': pupil,
        'state': state,
    })


def make_missing_mask(n: int, rate: float, gap_type: str, fs: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    target = int(round(n * rate))
    mask = np.zeros(n, dtype=bool)
    if gap_type == 'random':
        mask[rng.choice(n, size=target, replace=False)] = True
        return mask

    # Block gaps: 0.10-0.80 s, trimmed until approximately exact target count.
    attempts = 0
    while mask.sum() < target and attempts < 10000:
        length = int(rng.uniform(0.10, 0.80) * fs)
        length = max(2, min(length, target - int(mask.sum())))
        start = int(rng.integers(0, max(1, n - length)))
        mask[start:start+length] = True
        attempts += 1
    if mask.sum() > target:
        idx = np.flatnonzero(mask)
        drop = rng.choice(idx, size=int(mask.sum() - target), replace=False)
        mask[drop] = False
    elif mask.sum() < target:
        available = np.flatnonzero(~mask)
        add = rng.choice(available, size=int(target - mask.sum()), replace=False)
        mask[add] = True
    return mask


def corrupt(clean: pd.DataFrame, rate: float, gap_type: str, seed: int) -> pd.DataFrame:
    out = clean.copy()
    n = len(out)
    miss = make_missing_mask(n, rate, gap_type, FS, seed)
    out['is_missing'] = miss
    out.loc[miss, ['x', 'y', 'pupil']] = np.nan

    # Fixed 0.5% gross measurement outliers, excluding missing samples.
    rng = np.random.default_rng(seed + 1234)
    valid = np.flatnonzero(~miss)
    k = max(1, int(round(0.005 * n)))
    idx = rng.choice(valid, size=min(k, len(valid)), replace=False)
    out['is_outlier'] = False
    out.loc[idx, 'is_outlier'] = True
    out.loc[idx, 'x'] += rng.normal(0, 550, size=len(idx))
    out.loc[idx, 'y'] += rng.normal(0, 420, size=len(idx))
    out.loc[idx, 'pupil'] += rng.normal(0, 0.8, size=len(idx))
    return out


def linear_interpolate(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    cols = ['x', 'y', 'pupil']
    out[cols] = out[cols].interpolate(method='linear', limit_direction='both')
    return out


def mean_impute(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    cols = ['x', 'y', 'pupil']
    out[cols] = out[cols].fillna(out[cols].mean())
    return out


def forward_fill(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    cols = ['x', 'y', 'pupil']
    out[cols] = out[cols].ffill().bfill()
    return out


def knn_impute(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    # time is always observed; scaling makes temporal proximity useful in nan-euclidean distance.
    z = out[['time_s', 'x', 'y', 'pupil']].copy()
    z['time_s'] = (z['time_s'] - z['time_s'].min()) / max(1e-12, z['time_s'].max() - z['time_s'].min())
    z['x'] = z['x'] / SCREEN_W
    z['y'] = z['y'] / SCREEN_H
    z['pupil'] = z['pupil'] / 5.0
    arr = KNNImputer(n_neighbors=5).fit_transform(z)
    out['x'] = arr[:, 1] * SCREEN_W
    out['y'] = arr[:, 2] * SCREEN_H
    out['pupil'] = arr[:, 3] * 5.0
    return out


def winsorize(df: pd.DataFrame, q: float = 0.01) -> pd.DataFrame:
    out = df.copy()
    for c in ['x', 'y', 'pupil']:
        lo, hi = out[c].quantile([q, 1-q])
        out[c] = out[c].clip(lo, hi)
    return out


def robust_clip(df: pd.DataFrame, k: float = 6.0) -> pd.DataFrame:
    out = df.copy()
    for c in ['x', 'y', 'pupil']:
        med = float(out[c].median())
        mad = float(np.median(np.abs(out[c].to_numpy() - med)))
        scale = 1.4826 * mad if mad > 1e-12 else float(out[c].std())
        out[c] = out[c].clip(med - k*scale, med + k*scale)
    return out


def median_smooth(df: pd.DataFrame, window: int = 5) -> pd.DataFrame:
    out = df.copy()
    for c in ['x', 'y']:
        out[c] = median_filter(out[c].to_numpy(), size=window, mode='nearest')
    return out


def butter_smooth(df: pd.DataFrame, cutoff_hz: float = 12.0) -> pd.DataFrame:
    out = df.copy()
    b, a = butter(3, cutoff_hz / (FS / 2.0), btype='low')
    for c in ['x', 'y']:
        out[c] = filtfilt(b, a, out[c].to_numpy())
    return out


def isolation_repair(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    features = out[['x', 'y', 'pupil']].to_numpy()
    model = IsolationForest(
        n_estimators=60,
        contamination=0.005,
        random_state=BASE_SEED,
        n_jobs=1,
    )
    labels = model.fit_predict(features)
    bad = labels == -1
    if bad.any():
        out.loc[bad, ['x', 'y', 'pupil']] = np.nan
        out[['x', 'y', 'pupil']] = out[['x', 'y', 'pupil']].interpolate(limit_direction='both')
    return out


PIPELINES = {
    'P1 Linear interpolation': lambda d: linear_interpolate(d),
    'P2 Mean imputation': lambda d: mean_impute(d),
    'P3 Forward/backward fill': lambda d: forward_fill(d),
    'P4 Linear + Winsor': lambda d: winsorize(linear_interpolate(d)),
    'P5 Linear + robust clip': lambda d: robust_clip(linear_interpolate(d)),
    'P6 Linear + median filter': lambda d: median_smooth(linear_interpolate(d)),
    'P7 Linear + Butterworth': lambda d: butter_smooth(linear_interpolate(d)),
    'P8 Linear + robust clip + Butterworth': lambda d: butter_smooth(robust_clip(linear_interpolate(d))),
    'P9 Linear + Isolation Forest + Butterworth': lambda d: butter_smooth(isolation_repair(linear_interpolate(d))),
    'P10 KNN + Winsor + Butterworth': lambda d: butter_smooth(winsorize(knn_impute(d))),
}


def quality_metrics(clean: pd.DataFrame, corrupted: pd.DataFrame, processed: pd.DataFrame) -> dict:
    miss = corrupted['is_missing'].to_numpy(dtype=bool)
    outlier = corrupted['is_outlier'].to_numpy(dtype=bool)
    true_xy = clean[['x', 'y']].to_numpy()
    pred_xy = processed[['x', 'y']].to_numpy()
    err2 = (pred_xy - true_xy) ** 2
    rmse_all = float(np.sqrt(err2.mean()))
    rmse_missing = float(np.sqrt(err2[miss].mean())) if miss.any() else np.nan
    mae_missing = float(np.abs(pred_xy[miss] - true_xy[miss]).mean()) if miss.any() else np.nan
    rmse_outlier = float(np.sqrt(err2[outlier].mean())) if outlier.any() else np.nan

    true_v = np.diff(true_xy, axis=0) * FS
    pred_v = np.diff(pred_xy, axis=0) * FS
    velocity_rmse = float(np.sqrt(((pred_v - true_v) ** 2).mean()))

    return {
        'rmse_all_px': rmse_all,
        'rmse_missing_px': rmse_missing,
        'mae_missing_px': mae_missing,
        'nrmse_missing_pct_diag': 100.0 * rmse_missing / SCREEN_DIAG,
        'rmse_outlier_px': rmse_outlier,
        'velocity_rmse_px_s': velocity_rmse,
        'remaining_nan_count': int(processed[['x','y','pupil']].isna().sum().sum()),
    }


def benchmark_one(clean: pd.DataFrame, corrupt_df: pd.DataFrame, pipeline_name: str, fn) -> dict:
    # One warm-up run outside timing.
    _ = fn(corrupt_df)
    times_ms = []
    last = None
    for _ in range(REPEATS):
        t0 = time.perf_counter_ns()
        last = fn(corrupt_df)
        t1 = time.perf_counter_ns()
        times_ms.append((t1 - t0) / 1e6)
    times = np.array(times_ms, dtype=float)
    q = quality_metrics(clean, corrupt_df, last)
    return {
        'pipeline': pipeline_name,
        'runtime_mean_ms': float(times.mean()),
        'runtime_median_ms': float(np.median(times)),
        'runtime_std_ms': float(times.std(ddof=1)),
        'runtime_q1_ms': float(np.quantile(times, 0.25)),
        'runtime_q3_ms': float(np.quantile(times, 0.75)),
        'runtime_min_ms': float(times.min()),
        'runtime_max_ms': float(times.max()),
        'repeats': REPEATS,
        **q,
    }


def pareto_mask(runtime: np.ndarray, error: np.ndarray) -> np.ndarray:
    n = len(runtime)
    keep = np.ones(n, dtype=bool)
    for i in range(n):
        dominated = np.any((runtime <= runtime[i]) & (error <= error[i]) & ((runtime < runtime[i]) | (error < error[i])))
        keep[i] = not dominated
    return keep


def make_figures(raw: pd.DataFrame, summary: pd.DataFrame):
    # Figure 1: overall runtime by pipeline (median across conditions)
    s = summary.sort_values('median_runtime_ms')
    plt.figure(figsize=(9.2, 5.5))
    plt.barh(s['pipeline'], s['median_runtime_ms'])
    plt.xscale('log')
    plt.xlabel('Median runtime across benchmark conditions [ms, log scale]')
    plt.ylabel('Pipeline')
    plt.title('Overall computational cost of preprocessing pipelines')
    plt.tight_layout()
    plt.savefig(FIGURES / 'fig1_overall_runtime.png', dpi=220)
    plt.savefig(FIGURES / 'fig1_overall_runtime.pdf')
    plt.close()

    # Figure 2: scaling with n at 10% random missingness
    d = raw[(raw['missing_rate'] == 0.10) & (raw['gap_type'] == 'random')]
    plt.figure(figsize=(9.3, 6.0))
    for name in PIPELINES:
        g = d[d['pipeline'] == name].sort_values('n_samples')
        plt.plot(g['n_samples'], g['runtime_median_ms'], marker='o', label=name)
    plt.yscale('log')
    plt.xlabel('Number of samples')
    plt.ylabel('Median runtime [ms, log scale]')
    plt.title('Runtime scaling at 10% random missingness')
    plt.legend(fontsize=7.2, bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(FIGURES / 'fig2_runtime_scaling.png', dpi=220)
    plt.savefig(FIGURES / 'fig2_runtime_scaling.pdf')
    plt.close()

    # Figure 3: missingness sensitivity at n=10,000 random
    d = raw[(raw['n_samples'] == 10000) & (raw['gap_type'] == 'random')]
    plt.figure(figsize=(9.3, 6.0))
    for name in PIPELINES:
        g = d[d['pipeline'] == name].sort_values('missing_rate')
        plt.plot(g['missing_rate'] * 100, g['runtime_median_ms'], marker='o', label=name)
    plt.yscale('log')
    plt.xlabel('Missing samples [%]')
    plt.ylabel('Median runtime [ms, log scale]')
    plt.title('Runtime sensitivity to missingness (n=10,000; random points)')
    plt.xticks([5, 10, 20])
    plt.legend(fontsize=7.2, bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(FIGURES / 'fig3_runtime_missingness.png', dpi=220)
    plt.savefig(FIGURES / 'fig3_runtime_missingness.pdf')
    plt.close()

    # Figure 4: reconstruction quality overall by pipeline
    ordered = summary.sort_values('median_nrmse_missing_pct_diag')
    plt.figure(figsize=(9.2, 5.5))
    plt.barh(ordered['pipeline'], ordered['median_nrmse_missing_pct_diag'])
    plt.xlabel('Median missing-sample nRMSE [% of screen diagonal]')
    plt.ylabel('Pipeline')
    plt.title('Reconstruction error on synthetically removed gaze samples')
    plt.tight_layout()
    plt.savefig(FIGURES / 'fig4_reconstruction_quality.png', dpi=220)
    plt.savefig(FIGURES / 'fig4_reconstruction_quality.pdf')
    plt.close()

    # Figure 5: runtime-quality trade-off, summary medians
    plt.figure(figsize=(8.5, 6.2))
    x = summary['median_runtime_ms'].to_numpy()
    y = summary['median_nrmse_missing_pct_diag'].to_numpy()
    plt.scatter(x, y, s=58)
    for _, r in summary.iterrows():
        plt.annotate(r['pipeline'].split()[0], (r['median_runtime_ms'], r['median_nrmse_missing_pct_diag']),
                     xytext=(4, 3), textcoords='offset points', fontsize=8)
    plt.xscale('log')
    plt.xlabel('Median runtime [ms, log scale]')
    plt.ylabel('Median missing-sample nRMSE [% screen diagonal]')
    plt.title('Runtime-quality trade-off')
    plt.tight_layout()
    plt.savefig(FIGURES / 'fig5_runtime_quality_tradeoff.png', dpi=220)
    plt.savefig(FIGURES / 'fig5_runtime_quality_tradeoff.pdf')
    plt.close()

    # Figure 6: gap structure effect on quality
    q = raw.groupby(['pipeline', 'gap_type'], as_index=False)['nrmse_missing_pct_diag'].median()
    pivot = q.pivot(index='pipeline', columns='gap_type', values='nrmse_missing_pct_diag').reindex(list(PIPELINES.keys()))
    yidx = np.arange(len(pivot))
    h = 0.36
    plt.figure(figsize=(9.6, 6.1))
    plt.barh(yidx - h/2, pivot['random'], height=h, label='Random points')
    plt.barh(yidx + h/2, pivot['block'], height=h, label='Block gaps')
    plt.yticks(yidx, pivot.index)
    plt.xlabel('Median missing-sample nRMSE [% screen diagonal]')
    plt.title('Effect of missingness structure on reconstruction quality')
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES / 'fig6_gap_structure_quality.png', dpi=220)
    plt.savefig(FIGURES / 'fig6_gap_structure_quality.pdf')
    plt.close()


def main():
    system = {
        'python': sys.version,
        'platform': platform.platform(),
        'processor': platform.processor(),
        'machine': platform.machine(),
        'numpy': np.__version__,
        'pandas': pd.__version__,
        'fs_hz': FS,
        'screen_resolution': [int(SCREEN_W), int(SCREEN_H)],
        'sizes': SIZES,
        'missing_rates': MISSING_RATES,
        'gap_types': GAP_TYPES,
        'repeats': REPEATS,
        'seed': BASE_SEED,
    }
    try:
        import sklearn, scipy
        system['scikit_learn'] = sklearn.__version__
        system['scipy'] = scipy.__version__
    except Exception:
        pass
    (RESULTS / 'system_info.json').write_text(json.dumps(system, indent=2), encoding='utf-8')

    rows = []
    total_conditions = len(SIZES) * len(MISSING_RATES) * len(GAP_TYPES) * len(PIPELINES)
    done = 0
    print(f'Running {total_conditions} pipeline conditions, {REPEATS} timed repeats each...', flush=True)

    for n in SIZES:
        clean = generate_clean_et(n, FS, BASE_SEED + n)
        clean_path = DATA_CLEAN / f'clean_n{n}.csv.gz'
        clean.to_csv(clean_path, index=False, compression='gzip')

        for rate in MISSING_RATES:
            for gap_type in GAP_TYPES:
                seed = BASE_SEED + n + int(rate * 1000) + (0 if gap_type == 'random' else 50000)
                corr = corrupt(clean, rate, gap_type, seed)
                corr_path = DATA_CORRUPT / f'corrupt_n{n}_m{int(rate*100):02d}_{gap_type}.csv.gz'
                corr.to_csv(corr_path, index=False, compression='gzip')

                for name, fn in PIPELINES.items():
                    result = benchmark_one(clean, corr, name, fn)
                    result.update({
                        'n_samples': n,
                        'duration_s': n / FS,
                        'missing_rate': rate,
                        'gap_type': gap_type,
                        'outlier_rate': 0.005,
                    })
                    rows.append(result)
                    done += 1
                    if done % 10 == 0 or done == total_conditions:
                        print(f'  completed {done}/{total_conditions}', flush=True)

    raw = pd.DataFrame(rows)
    raw.to_csv(RESULTS / 'benchmark_raw.csv', index=False)

    # Condition-wise Pareto status (lower runtime and lower reconstruction error are better).
    raw['pareto'] = False
    for _, idx in raw.groupby(['n_samples', 'missing_rate', 'gap_type']).groups.items():
        sub = raw.loc[idx]
        pm = pareto_mask(sub['runtime_median_ms'].to_numpy(), sub['nrmse_missing_pct_diag'].to_numpy())
        raw.loc[idx, 'pareto'] = pm
    raw.to_csv(RESULTS / 'benchmark_raw.csv', index=False)

    # Estimate empirical runtime scaling exponent beta in T ~ n^beta, pooling missingness/gap conditions.
    scaling = []
    for name in PIPELINES:
        g = raw[raw['pipeline'] == name].groupby('n_samples', as_index=False)['runtime_median_ms'].median()
        beta, intercept = np.polyfit(np.log(g['n_samples']), np.log(g['runtime_median_ms']), 1)
        scaling.append((name, float(beta)))
    scaling_df = pd.DataFrame(scaling, columns=['pipeline', 'runtime_scaling_beta'])

    summary = raw.groupby('pipeline', as_index=False).agg(
        median_runtime_ms=('runtime_median_ms', 'median'),
        mean_runtime_ms=('runtime_median_ms', 'mean'),
        median_nrmse_missing_pct_diag=('nrmse_missing_pct_diag', 'median'),
        median_rmse_missing_px=('rmse_missing_px', 'median'),
        median_rmse_all_px=('rmse_all_px', 'median'),
        median_velocity_rmse_px_s=('velocity_rmse_px_s', 'median'),
        pareto_conditions=('pareto', 'sum'),
    ).merge(scaling_df, on='pipeline', how='left')
    summary['pareto_share_pct'] = 100 * summary['pareto_conditions'] / (len(SIZES)*len(MISSING_RATES)*len(GAP_TYPES))
    summary = summary.sort_values('median_runtime_ms').reset_index(drop=True)
    summary.to_csv(RESULTS / 'benchmark_summary.csv', index=False)

    # Selected interpretable tables.
    selected = raw[(raw['n_samples'] == 10000) & (raw['missing_rate'] == 0.10)].copy()
    selected.to_csv(RESULTS / 'selected_n10000_m10.csv', index=False)

    # Missingness sensitivity at n=10k, random gaps.
    sens = raw[(raw['n_samples'] == 10000) & (raw['gap_type'] == 'random')].pivot(
        index='pipeline', columns='missing_rate', values='runtime_median_ms'
    ).reset_index()
    sens.columns = ['pipeline', 'runtime_5pct_ms', 'runtime_10pct_ms', 'runtime_20pct_ms']
    sens['runtime_ratio_20_to_5'] = sens['runtime_20pct_ms'] / sens['runtime_5pct_ms']
    sens.to_csv(RESULTS / 'missingness_sensitivity_n10000_random.csv', index=False)

    # Gap structure quality comparison.
    gapq = raw.groupby(['pipeline', 'gap_type'], as_index=False)['nrmse_missing_pct_diag'].median()
    gap_p = gapq.pivot(index='pipeline', columns='gap_type', values='nrmse_missing_pct_diag').reset_index()
    gap_p['block_to_random_error_ratio'] = gap_p['block'] / gap_p['random']
    gap_p.to_csv(RESULTS / 'gap_structure_quality.csv', index=False)

    make_figures(raw, summary)
    print('Benchmark complete.', flush=True)
    print(summary.to_string(index=False), flush=True)


if __name__ == '__main__':
    main()
