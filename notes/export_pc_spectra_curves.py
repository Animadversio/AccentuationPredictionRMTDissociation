"""Export the per-model PC-resolved curves of Fig. supp-model-spectra from the raw
per-geometry archives (mass_v1/geometry/*/summary.npz), exactly as
explorations/nonlinear_control/plot_model_pc_spectra.py (--df2 375) computes them.

Usage: python notes/export_pc_spectra_curves.py <dir with <geometry_id>/summary.npz> <site_model_manifest.csv>
The archives live on the workstation backup of the cluster store:
  /groups/binxuwang/binxuwanglab/Harvard_Transfer/Projects/AccentuationPredRMT/nonlinear_control/mass_v1/geometry
Writes figures/supp/sources/pc_spectra_overview_curves.csv."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DF2 = 375.


def kappa_at_df2(spectrum, target):
    """Solve sum_k [s_k / (s_k + kappa)]^2 = target."""
    lo, hi = 0., float(spectrum.max())
    while np.square(spectrum / (spectrum + hi)).sum() > target: hi *= 2
    for _ in range(100):
        mid = (lo + hi) / 2
        if np.square(spectrum / (spectrum + mid)).sum() > target: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def wlogmean(curves, w):
    return 10 ** np.average(np.log10(np.maximum(np.asarray(curves), 1e-300)), axis=0, weights=w)


store, manifest = Path(sys.argv[1]), pd.read_csv(sys.argv[2])
counts = manifest.groupby('geometry_id').size()
model_of = manifest.drop_duplicates('geometry_id').set_index('geometry_id').model
rows = []
for gid, n in counts.items():
    d = np.load(store / gid / 'summary.npz')
    s = d['spectrum'].astype(np.float64); q = d['exact_by_seed'].mean(axis=0)
    k = kappa_at_df2(s, DF2)
    rows.append(dict(model=model_of[gid], n=int(n), s=s, q=q, c=(s * q / (s + k) ** 2).cumsum()))
out = []
for model in sorted({r['model'] for r in rows}):
    g = [r for r in rows if r['model'] == model]; w = [r['n'] for r in g]
    out.append(pd.DataFrame(dict(model=model, rank=np.arange(1, 751), s=wlogmean([r['s'] for r in g], w),
                                 q=wlogmean([r['q'] for r in g], w),
                                 ratio=wlogmean([r['q'] / r['s'] for r in g], w),
                                 cumulative=wlogmean([r['c'] for r in g], w))))
pd.concat(out).to_csv(ROOT / 'figures/supp/sources/pc_spectra_overview_curves.csv', index=False)
print(len(rows), 'geometries,', len(out), 'models')
