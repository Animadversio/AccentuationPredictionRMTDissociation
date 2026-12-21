"""Replot figures/supp/selection_vs_estimation_extended_with_sklearn_cv.pdf at
print size (larger fonts, bold column titles, no in-figure title/footnotes).
Data: notebooks/outputs/pixel_ridge/vanhateren_selection_estimation/ of the code
repo (AccentuationPredRMT); original plot: scripts/extend_vanhateren_evaluations.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'figures/supp/sources'
table = pd.read_csv(SRC / 'selection_comparison_extended.csv')
cv = pd.read_csv(SRC / 'selection_sklearn_cv_summary.csv').sort_values('sigma')
plt.rcParams.update({'pdf.fonttype': 42, 'ps.fonttype': 42, 'font.family': 'DejaVu Sans',
                     'mathtext.fontset': 'dejavusans', 'font.size': 9, 'axes.labelsize': 10,
                     'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5, 'legend.fontsize': 9})
C = dict(gen='#15579b', gen_mc='#489fce', acc='#bb4a0a', surr='#ec9a25', acc_mc='#ee6633')
TITLES = ['Fixed penalty', r'$E_{gen}$-selected penalty', r'$E_{acc}$-selected penalty']
fig, axes = plt.subplots(4, 3, figsize=(7.4, 8.0), sharex='col', sharey='row',
                         gridspec_kw={'height_ratios': [1.35, 1, 1, .7]})
for j, policy in enumerate(['fixed', 'DE_gen_CV', 'Gaussian_acc_oracle']):
    mid = policy == 'DE_gen_CV'
    p = table[table.policy == policy].sort_values('sigma'); x = p.sigma.to_numpy()
    if mid: np.testing.assert_allclose(cv.sigma, x, rtol=1e-10, atol=0)
    for i, (gen, acc, dist) in enumerate([('E_gen', 'E_acc', 'acc_distribution'),
                                          ('R2_gen', 'R2_acc', 'R2_acc_distribution'),
                                          ('slope_gen', 'slope_acc', 'slope_acc_distribution')]):
        ax = axes[i, j]
        ax.plot(x, p[gen], color=C['gen'], lw=1.6)
        ax.plot(x, p[acc], color=C['acc'], ls='--', lw=1.6)
        ax.plot(x, p[dist], color=C['surr'], ls='-.', lw=1.6)
        for name, color, marker in [(gen, C['gen_mc'], 'o'), (acc, C['acc_mc'], 'D')]:
            ax.fill_between(x, p[name+'_mc_q10'], p[name+'_mc_q90'], color=color, alpha=.18, lw=0)
            ax.errorbar(x, p[name+'_mc'], yerr=2*p[name+'_mc_se'], fmt=marker, mfc='white',
                        color=color, ms=3, mew=.8, elinewidth=.7, zorder=5)
        if mid:
            for name, color, marker in [(gen, C['gen'], '^'), (acc, C['acc'], 'v')]:
                ax.fill_between(x, cv[name+'_mc_q10'], cv[name+'_mc_q90'], color=color, alpha=.08,
                                hatch='//', linewidth=0)
                ax.errorbar(x, cv[name+'_mc'], yerr=2*cv[name+'_mc_se'], color=color, ls=':',
                            marker=marker, ms=3, lw=1, elinewidth=.7, zorder=6)
        if i == 0: ax.set_yscale('log')
        elif i == 1:
            ax.set_yscale('symlog', linthresh=1)
            for v in (0, 1): ax.axhline(v, color='gray', ls=':', lw=.7)
        else: ax.axhline(1, color='gray', ls=':', lw=.7)
    ax = axes[3, j]
    ax.plot(x, p.kappa, color='#644191', lw=1.5, label=r'$\kappa$')
    ax.plot(x, p.lam, '--', color='#777777', lw=1.5, label=r'$\lambda$')
    if mid:
        ax.fill_between(x, cv.lam_mc_q10, cv.lam_mc_q90, color='#269676', alpha=.2, lw=0)
        ax.plot(x, cv.lam_mc_median, ':', marker='s', ms=2.5, lw=1, color='#16785c',
                label=r'LOOCV $\lambda$')
        ax.legend(fontsize=8.5, loc='lower right', frameon=False, handlelength=1.8,
                  borderaxespad=.2, labelspacing=.25)
    ax.set_yscale('log')
    for ax in axes[:, j]:
        ax.set_xscale('symlog', linthresh=x[x > 0].min()); ax.set_xlim(0, x.max()*1.05)
        ax.set_xticks([0, .1, 1, 10, 100]); ax.set_xticklabels(['0', '0.1', '1', '10', '100'])
        ax.grid(alpha=.18); ax.spines[['top', 'right']].set_visible(False)
    top = axes[0, j].twiny()
    top.set_xscale('symlog', linthresh=x[x > 0].min()); top.set_xlim(axes[0, j].get_xlim())
    ticks = [0, 1e-6, 1e-4, 1e-2, 1]
    top.set_xticks(np.sqrt(np.asarray(ticks)*p.S.iloc[0]))
    top.set_xticklabels(['0', r'$10^{-6}$', r'$10^{-4}$', r'$10^{-2}$', '1'])
    top.set_xlabel(r'Noise / signal variance $\sigma^2/S$', fontsize=9)
    top.spines['right'].set_visible(False)
    top.set_title(TITLES[j], fontsize=12, fontweight='bold', pad=9)
    axes[3, j].set_xlabel(r'Response noise $\sigma$')
for ax, label in zip(axes[:, 0], [r'Error $E/S$', r'$R^2$ (symlog)', 'True-on-fitted slope', 'Penalty']):
    ax.set_ylabel(label)
fig.align_ylabels(axes[:, 0])
handles = [Line2D([], [], color=C['gen'], lw=1.6, label='Gen: DE'),
           Line2D([], [], color=C['gen_mc'], marker='o', mfc='white', ls='', label='Gen: MC'),
           Line2D([], [], color=C['gen'], ls=':', marker='^', ms=4, label='Gen: LOOCV'),
           Line2D([], [], color=C['acc'], ls='--', lw=1.6, label='Acc: leading DE'),
           Line2D([], [], color=C['surr'], ls='-.', lw=1.6, label='Acc: Gaussian surrogate'),
           Line2D([], [], color=C['acc_mc'], marker='D', mfc='white', ls='', label='Acc: MC'),
           Line2D([], [], color=C['acc'], ls=':', marker='v', ms=4, label='Acc: LOOCV')]
order = [0, 3, 1, 4, 2, 5, 6]  # column-major fill: gen on top row, acc below
fig.legend(handles=[handles[k] for k in [0, 3, 1, 5, 2, 6, 4]], loc='upper center',
           bbox_to_anchor=(.53, 1.0), ncol=4, frameon=False, fontsize=9.5,
           columnspacing=1.4, handlelength=2.2)
fig.subplots_adjust(top=.845, bottom=.06, left=.105, right=.985, hspace=.14, wspace=.08)
fig.savefig(ROOT / 'figures/supp/selection_vs_estimation_extended_with_sklearn_cv.pdf')
fig.savefig(ROOT / 'tmp/selection_preview.png', dpi=140)
