"""Haar-random prediction-null feature frames at p=500 (van Hateren disk teacher).

Companion to scripts/validate_vanhateren_p500_null_families.py of the code repo
(AccentuationPredRMT), whose `random` family composes 300 disjoint row-wise 2-d rotations.
Here the 499 null rows are instead ONE random orthonormal frame: in whitened coordinates
(A = F Sigma^{1/2}), row 0 is the teacher direction b/|b| (b = Sigma^{1/2} beta*) and
rows 1..499 are a Haar-distributed orthonormal frame of
    span(leading m PCs)  intersected with  {b, Sigma^{-1} b}^perp .
Every map therefore has F Sigma F^T = I, F Sigma beta* = sqrt(S) e_1 and
F beta* = g0 sqrt(S) e_1 (identical prediction, ridge path and teacher overlap), and
m = d is a Haar-random element of the whole prediction-null orbit.  m is swept to
spread Tr(FF^T).

G = FF^T = diag(g0) (+) Q Sigma^{-1} Q^T is dense in the null block.  Because Sigma_F = I
and the teacher sits on e_1, the fit is rotation invariant within the null block, so the
exact finite-n sampler and the DE of the original script apply with the diagonal weights
replaced by the eigenvalues of the null block.

Run from the code repo root (PYTHONPATH=.) with STORE_DIR set:
  python run_vanhateren_p500_haar_null_frames.py --out haar_summary.csv
"""
import argparse, time
from pathlib import Path
import numpy as np
import pandas as pd
from scripts.validate_vanhateren_p500_null_families import (
    simulate_isotropic_ridge_sufficient, evaluate_maps, theory_for_maps, _summary, BASE_RAW_PATH)
from scripts.validate_vanhateren_null_rotations import common_de_settings

P = 500
ap = argparse.ArgumentParser()
ap.add_argument('--n', type=int, default=1000)
ap.add_argument('--n-trials', type=int, default=2000)
ap.add_argument('--n-m', type=int, default=12)
ap.add_argument('--draws', type=int, default=25)
ap.add_argument('--seed', type=int, default=20260831)
ap.add_argument('--out', type=Path, required=True)
args = ap.parse_args()

with np.load(BASE_RAW_PATH) as base:
    s = np.asarray(base['eigenvalues'], float); beta = np.asarray(base['beta_proj'], float)
    alphas = np.asarray(base['alphas'], float)
d = len(s); b = np.sqrt(s) * beta; c = b / s; signal = float(b @ b)
g0 = float(np.sum((b / np.sqrt(signal)) ** 2 / s))
ratios = np.asarray([0.01, 0.1, 1.0, 10.0])
settings = common_de_settings(P, signal, ratios, args.n, alphas)

rng = np.random.default_rng(args.seed + 501)
m_grid = np.unique(np.rint(np.geomspace(520, d, args.n_m)).astype(int))
weights, meta = [], []
t0 = time.perf_counter()
for m in m_grid:
    con, _ = np.linalg.qr(np.stack([b[:m], c[:m]], axis=1))          # constraints inside the top-m span
    for draw in range(args.draws):
        z = rng.standard_normal((m, P - 1)); z -= con @ (con.T @ z)
        q, r = np.linalg.qr(z)                                        # Haar frame of the constrained subspace
        assert np.abs(np.diag(r)).min() > 1e-8
        g_null = (q.T / s[:m]) @ q; g_null = .5 * (g_null + g_null.T)
        eig = np.linalg.eigvalsh(g_null)
        weights.append(np.concatenate(([g0], eig)))
        meta.append(dict(m=int(m), draw=draw, b_residual=float(np.abs(q.T @ b[:m]).max() / np.sqrt(signal)),
                         c_residual=float(np.abs(q.T @ c[:m]).max() / np.linalg.norm(c)),
                         offdiag_fraction=float(1 - np.sum(np.diag(g_null) ** 2) / np.sum(g_null ** 2))))
weights = np.asarray(weights)
print(f'd={d} signal={signal:.4g} g0={g0:.4g}; {len(weights)} maps in {time.perf_counter()-t0:.1f}s; '
      f'max residual b {max(x["b_residual"] for x in meta):.1e} c {max(x["c_residual"] for x in meta):.1e}', flush=True)

de = theory_for_maps(weights, signal, settings, args.n)
t0 = time.perf_counter()
suff = simulate_isotropic_ridge_sufficient(P, args.n, signal, settings, args.n_trials, args.seed + 601, progress=False)
mc = evaluate_maps(weights, suff, signal, g0)
print(f'MC {args.n_trials} trials in {time.perf_counter()-t0:.1f}s', flush=True)

rows = []
for i, g in enumerate(weights):
    tr, tr2 = float(g.sum()), float(g @ g)
    for j, st in enumerate(settings):
        row = dict(family='haar', map_index=i, p=P, n=args.n, n_trials=args.n_trials, d=d, **meta[i],
                   trace_g=tr, trace_g2=tr2, effective_rank_g=tr ** 2 / tr2, max_weight_fraction_g=g.max() / tr,
                   noise_signal_ratio=st['noise_signal_ratio'], sigma=st['sigma'],
                   de_alpha_cv=st['alpha_cv'], de_kappa=st['kappa'])
        for k, v in de.items(): row[f'de_{k}'] = v[i, j]
        for k in ('gen_error_normalized', 'r2_gen', 'slope_gen'):
            for a, v in _summary(suff[k][j]).items(): row[f'mc_{k}_{a}'] = v
        for k, v in mc.items():
            for a, x in _summary(v[i, j]).items(): row[f'mc_{k}_{a}'] = x
        rows.append(row)
pd.DataFrame(rows).to_csv(args.out, index=False)
print('wrote', args.out, len(rows), 'rows')
