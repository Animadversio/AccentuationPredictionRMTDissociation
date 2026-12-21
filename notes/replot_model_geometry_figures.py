"""Replot the two model-geometry figures of App. A with the model order, names and
palette of main Fig. 5 (Figure_nonlinear_neuro_diagnostic) and the peer-review matrix:
  figures/supp/model_exact_energy_bars.pdf   (from tables/nonlinear_control/scale_energy/*.csv)
  figures/supp/pc_spectra_overview.pdf       (from figures/supp/sources/pc_spectra_overview_curves.csv,
      exported from the raw mass_v1 summary.npz archives by notes/export_pc_spectra_curves.py).
Original plots: explorations/nonlinear_control/analyze_scale_energy.py and
plot_model_pc_spectra.py of the code repo (AccentuationPredRMT)."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'figures/supp/sources'
plt.rcParams.update({'pdf.fonttype': 42, 'ps.fonttype': 42, 'font.family': 'DejaVu Sans',
                     'mathtext.fontset': 'dejavusans', 'font.size': 9, 'axes.labelsize': 10,
                     'axes.titlesize': 10.5, 'axes.titleweight': 'bold',
                     'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5})
# Order, labels and palette of the main-text neural figure.
MODELS = [('AlexNet_training_seed_01', 'Untrained', '#1B0A2E'), ('siglip2_vitb16', 'SigLIP2', '#4A0E6B'),
          ('resnet50_clip', 'RN50-CLIP', '#7B2D8E'), ('regnety_640', 'RegNetY', '#C2185B'),
          ('dinov2_vitb14_reg', 'DINOv2', '#E53935'), ('radio_v2.5-b', 'RADIO', '#F4511E'),
          ('resnet50', 'ResNet50', '#FB8C00'), ('resnet50_dino', 'RN50-DINO', '#D4A017'),
          ('resnet50_robust', 'RN50-Robust', '#8CCF50'), ('clipag_vitb32', 'CLIPAG', '#4DB86A')]
ROBUST = {'resnet50_robust', 'clipag_vitb32'}


def energy_bars():
    summ = pd.read_csv(SRC / 'model_exact_energy_summary.csv')
    subj = pd.read_csv(SRC / 'subject_exact_energy.csv')
    panels = [('raw_energy', r'Raw energy $\Sigma_k\, q_k$'),
              ('trace_df2_050', r'Control trace $T(\kappa)$'),
              ('unregularized_trace', r'Unregularized $\Sigma_k\, q_k/s_k$')]
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.0))
    rng = np.random.default_rng(0); pos = np.arange(len(MODELS))
    for ax, (metric, title) in zip(axes, panels):
        s = summ[summ.metric == metric].set_index('model')
        for x, (m, _, color) in zip(pos, MODELS):
            ax.bar(x, s.loc[m, 'mean'], color=color, width=.78, zorder=1)
            ax.errorbar(x, s.loc[m, 'mean'], yerr=2*s.loc[m, 'subject_sem'], color='black', lw=1,
                        capsize=2, zorder=3)
            v = subj[(subj.metric == metric) & (subj.model == m)].value.to_numpy()
            ax.scatter(x + rng.uniform(-.2, .2, len(v)), v, s=9, facecolor='white', edgecolor='.25',
                       linewidth=.5, zorder=4)
        ax.set_yscale('log'); ax.set_title(title)
        ax.set_xticks(pos, [l for _, l, _ in MODELS], rotation=50, ha='right', rotation_mode='anchor')
        for tick, (_, _, color) in zip(ax.get_xticklabels(), MODELS): tick.set_color(color)
        ax.grid(axis='y', alpha=.25); ax.set_axisbelow(True); ax.spines[['top', 'right']].set_visible(False)
        ax.set_xlim(-.7, len(MODELS) - .3)
    axes[0].set_ylabel('Gradient energy (RGB units)')
    fig.subplots_adjust(left=.085, right=.995, top=.9, bottom=.3, wspace=.3)
    fig.savefig(ROOT / 'figures/supp/model_exact_energy_bars.pdf')
    fig.savefig(ROOT / 'tmp/energy_bars_preview.png', dpi=130); plt.close(fig)


def pc_spectra():
    d = pd.read_csv(SRC / 'pc_spectra_overview_curves.csv')
    panels = [('s', r'Feature variance $s_k$', 'Feature variance'),
              ('q', r'Gradient energy $q_k=\|J_\phi^\top v_k\|^2$', 'Gradient energy'),
              ('ratio', r'$q_k/s_k$', 'Energy per unit variance'),
              ('cumulative', r'Cumulative $T(\kappa)$', 'Cumulative control trace')]
    fig, axes = plt.subplots(2, 2, figsize=(7.4, 5.6)); axes = axes.ravel()
    for m, _, color in MODELS:
        g = d[d.model == m]
        for ax, (col, _, _) in zip(axes, panels):
            ax.loglog(g['rank'], g[col], color=color, lw=1.3, ls='--' if m in ROBUST else '-')
    for ax, (_, ylabel, title) in zip(axes, panels):
        ax.set_title(title); ax.set_ylabel(ylabel)
        ax.set_xticks([1, 10, 100]); ax.spines[['top', 'right']].set_visible(False); ax.grid(alpha=.18)
    for ax in axes[2:]: ax.set_xlabel('Feature PC rank $k$')
    h = [Line2D([], [], color=c, lw=2, ls='--' if m in ROBUST else '-', label=l) for m, l, c in MODELS]
    leg = fig.legend(handles=h, loc='upper center', bbox_to_anchor=(.5, 1.0), ncol=5, frameon=False,
                     fontsize=9, columnspacing=1.3, handlelength=2.1, handletextpad=.5, labelspacing=.3)
    for text, (_, _, color) in zip(leg.get_texts(), MODELS): text.set_color(color)
    fig.subplots_adjust(left=.1, right=.985, top=.865, bottom=.085, wspace=.3, hspace=.24)
    fig.savefig(ROOT / 'figures/supp/pc_spectra_overview.pdf')
    fig.savefig(ROOT / 'tmp/pc_spectra_preview.png', dpi=130); plt.close(fig)


if __name__ == '__main__':
    energy_bars(); pc_spectra()
