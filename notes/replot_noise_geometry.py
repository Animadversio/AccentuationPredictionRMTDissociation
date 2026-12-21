"""Replot figures/supp/noise_geometry.pdf with the estimator names and colors of
the predictor benchmark (Fig. supp-nonlinear-benchmark) and the methods appendix.
Data: tables/nonlinear_control/forward_noise/trace_summary.csv of the code repo
(AccentuationPredRMT, branch codex/organize-results-and-experiments)."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / 'figures/supp/sources/noise_geometry_trace_summary.csv')
MODELS = {'resnet50': 'Standard RN50', 'resnet50_robust': 'Robust RN50',
          'clipag_vitb32': 'CLIPAG', 'dinov2_vitb14_reg': 'DINOv2'}
# name, color (as in the benchmark figure)
METRICS = {'smooth': ('Smoothed-Jacobian', '#cc79a7'),
           'neighborhood': ('Neighborhood', '#009e73'),
           'variance': ('Response-variance', '#e69f00'),
           'step': ('Finite-step', '#56b4e9')}
plt.rcParams.update({'pdf.fonttype': 42, 'font.size': 8, 'axes.titlesize': 9})
fig, axs = plt.subplots(2, 2, figsize=(7.0, 4.6), sharex=True)
for ax, (model, label) in zip(axs.flat, MODELS.items()):
    part = d[d.model == model]
    ax.axhline(1, color='black', ls='--', lw=.9, label='Exact local trace')
    loc = part[part.metric == 'local_forward'].iloc[0]
    ax.errorbar([0], [loc.relative_to_exact], yerr=[2 * loc.relative_mc_se], fmt='ko',
                ms=3.5, label='Finite-difference local check')
    for metric, (name, color) in METRICS.items():
        q = part[part.metric == metric].sort_values('tau')
        ax.errorbar(q.noise_255, q.relative_to_exact, yerr=2 * q.relative_mc_se, color=color,
                    fmt='o-', ms=3.5, lw=1.3, capsize=2, label=name)
    ax.set_xscale('symlog', linthresh=.5); ax.set_yscale('log')
    ax.set_xticks([0, .5, 2, 8, 16], ['0', '0.5', '2', '8', '16'])
    ax.set_title(label); ax.spines[['top', 'right']].set_visible(False)
for ax in axs[1]: ax.set_xlabel(r'Neighborhood scale $\tau\times255$')
for ax in axs[:, 0]: ax.set_ylabel(r'$T_\bullet$ / exact local $T_\phi$')
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc='lower center', ncol=3, fontsize=7.5, frameon=False)
fig.tight_layout(rect=(0, .1, 1, 1))
fig.savefig(ROOT / 'figures/supp/noise_geometry.pdf')
fig.savefig(S := ROOT / 'tmp/noise_geometry_preview.png', dpi=130)
