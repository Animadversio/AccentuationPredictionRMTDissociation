"""Replot the two prediction-null figures of App. A at print size:
  figures/supp/vanhateren_top_pc_tail_rotation.pdf   (continuous rotation, top-500 and top-100)
  figures/supp/vanhateren_p500_random_null_diversity.pdf  (random null maps)
Data: tables/vanhateren_top_pc_tail_rotation_summary.csv and
tables/vanhateren_p500_null_family_summary.csv of the code repo (AccentuationPredRMT);
original plots: scripts/validate_vanhateren_top_pc_tail_rotations.py (plot_dimension)
and scripts/validate_vanhateren_p500_null_families.py (plot_random)."""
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
TITLES = [['Feature geometry', 'Generalization error', r'Generalization $R^2$'],
          ['Accentuation error', r'Accentuation $R^2$', 'Accentuation slope']]
ACC = [('acc_error_normalized', r'$E_{acc}/S$', 'log'), ('r2_acc', r'$R^2_{acc}$', 'symlog'),
       ('slope_acc', r'slope$_{acc}$', 'log')]
GEN = [('gen_error_normalized', r'$E_{gen}/S$', 'log'), ('r2_gen', r'$R^2_{gen}$', 'linear')]


def noise_colors(ratios):
    return plt.get_cmap('viridis')(np.linspace(.06, .92, len(ratios)))


def top_legend(fig, ratios, colors, de, mc, y=1.0):
    h = [Line2D([], [], color=c, lw=2.2, label=rf'$\sigma^2/S={r:g}$') for c, r in zip(colors, ratios)]
    h += [de, mc]
    fig.legend(handles=h, loc='upper center', bbox_to_anchor=(.5, y), ncol=6, frameon=False,
               fontsize=9, columnspacing=1.1, handlelength=1.6, handletextpad=.5)


def style(ax):
    ax.grid(alpha=.18); ax.spines[['top', 'right']].set_visible(False)


def acc_scale(ax, scale):
    if scale == 'symlog':
        ax.set_yscale('symlog', linthresh=1.)
        ax.axhline(0, color='.55', lw=.7, ls='--'); ax.axhline(1, color='.65', lw=.7, ls=':')
        ax.set_yticks([1, 0, -1e2, -1e4, -1e6, -1e8, -1e10][:None])
    else:
        ax.set_yscale(scale)


def continuous():
    d = pd.read_csv(SRC / 'vanhateren_top_pc_tail_rotation_summary.csv')
    ratios = sorted(d.noise_signal_ratio.unique()); colors = noise_colors(ratios)
    fig = plt.figure(figsize=(7.4, 8.6))
    subs = fig.subfigures(2, 1, hspace=.02)
    for sub, p in zip(subs, [500, 100]):
        axes = sub.subplots(2, 3, sharex=True)
        dp = d[d.p == p]
        base = dp[np.isclose(dp.noise_signal_ratio, ratios[0])].sort_values('map_index')
        x = base.tail_fraction.to_numpy()
        g = axes[0, 0]
        g.plot(x, base.trace_g, color='.18', lw=1.8); g.set_yscale('log')
        g.set_ylabel(r'$\mathrm{Tr}(FF^\top)$')
        r = g.twinx(); r.plot(x, base.effective_rank_g, color='.55', lw=1.4, ls='--')
        r.tick_params(axis='y', colors='.45')
        g.text(.97, .52, 'effective\nrank', color='.45', fontsize=8.5, ha='right', va='center', transform=g.transAxes)
        r.spines['top'].set_visible(False)
        for color, ratio in zip(colors, ratios):
            s = dp[np.isclose(dp.noise_signal_ratio, ratio)].sort_values('map_index')
            for ax, (m, yl, sc) in zip(axes[0, 1:], GEN):
                ax.plot(x, s[f'de_{m}'], color=color, lw=1.7)
                ax.plot(x[::8], s[f'mc_{m}_mean'].to_numpy()[::8], 'o', color=color, ms=3.2, mec='white', mew=.4)
                ax.set_ylabel(yl); ax.set_yscale(sc)
            for ax, (m, yl, sc) in zip(axes[1], ACC):
                stat = 'median' if m == 'r2_acc' else 'mean'
                ax.plot(x, s[f'de_{m}'], color=color, lw=1.7)
                ax.plot(x[::8], s[f'mc_{m}_{stat}'].to_numpy()[::8], 'o', color=color, ms=3.2, mec='.15', mew=.35)
                ax.set_ylabel(yl); acc_scale(ax, sc)
        for i in range(2):
            for j in range(3):
                ax = axes[i, j]; ax.set_title(TITLES[i][j]); style(ax)
                ax.set_xscale('symlog', linthresh=1e-6, linscale=.6); ax.set_xlim(-2e-7, 1.15)
                ax.set_xticks([0, 1e-4, 1e-2, 1])
                ax.set_xticklabels(['0', r'$10^{-4}$', r'$10^{-2}$', '1'])
        for ax in axes[1]: ax.set_xlabel(r'tail loading $t=\sin^2\theta$')
        top = .84 if p == 500 else .9
        sub.subplots_adjust(left=.1, right=.985, top=top, bottom=.105, wspace=.64, hspace=.3)
        sub.text(.012, top + .075, f'Top-{p} PCs', fontsize=12, fontweight='bold', ha='left', va='center')
        print(p, 'represented signal fraction', float(base.represented_signal_fraction.iloc[0]))
    top_legend(fig, ratios, colors,
               Line2D([], [], color='.2', lw=1.8, label='leading DE'),
               Line2D([], [], color='.2', marker='o', lw=0, ms=4, label='MC'), y=1.0)
    fig.savefig(ROOT / 'figures/supp/vanhateren_top_pc_tail_rotation.pdf')
    fig.savefig(ROOT / 'tmp/null_continuous_preview.png', dpi=130); plt.close(fig)


def random_maps():
    d = pd.read_csv(SRC / 'vanhateren_p500_null_family_summary.csv'); d = d[d.family == 'random']
    ratios = sorted(d.noise_signal_ratio.unique()); colors = noise_colors(ratios)
    base = d[np.isclose(d.noise_signal_ratio, ratios[0])].sort_values('map_index')
    trace = base.trace_g.to_numpy(); order = np.argsort(trace)
    fig, axes = plt.subplots(2, 3, figsize=(7.4, 4.7))
    sc = axes[0, 0].scatter(base.tail_fraction, trace, c=base.effective_rank_g, cmap='magma', s=9,
                            alpha=.75, edgecolor='none')
    axes[0, 0].set_yscale('log'); axes[0, 0].set_xlabel('mean tail loading')
    axes[0, 0].set_ylabel(r'$\mathrm{Tr}(FF^\top)$')
    cb = fig.colorbar(sc, ax=axes[0, 0], pad=.02); cb.set_label('effective rank', fontsize=8.5, labelpad=2); cb.ax.tick_params(labelsize=8)
    for color, ratio in zip(colors, ratios):
        s = d[np.isclose(d.noise_signal_ratio, ratio)].sort_values('map_index')
        for ax, (m, yl, _) in zip(axes[0, 1:], GEN):
            ax.plot(trace[order], s[f'de_{m}'].to_numpy()[order], color=color, lw=1.5)
            ax.scatter(trace[order][::8], s[f'mc_{m}_mean'].to_numpy()[order][::8], color=color, s=10,
                       edgecolor='white', linewidth=.3, zorder=3)
            ax.set_ylabel(yl)
        for ax, (m, yl, scale) in zip(axes[1], ACC):
            stat = 'median' if m == 'r2_acc' else 'mean'
            ax.scatter(trace, s[f'de_{m}'], color=color, s=7, alpha=.45, edgecolor='none')
            ax.scatter(trace, s[f'mc_{m}_{stat}'], facecolors='none', edgecolors=color, s=10,
                       linewidths=.5, alpha=.7)
            ax.set_ylabel(yl)
            if scale == 'symlog': ax.set_yscale('symlog', linthresh=1.)
            else: ax.set_yscale(scale)
    from matplotlib.ticker import NullFormatter, ScalarFormatter
    tr_ticks = [1e7, 2e7, 4e7]; tr_labels = [r'$10^7$', r'$2\!\times\!10^7$', r'$4\!\times\!10^7$']
    for i in range(2):
        for j in range(3):
            ax = axes[i, j]; ax.set_title(TITLES[i][j] if (i, j) != (0, 0) else 'Random null maps'); style(ax)
            if (i, j) != (0, 0):
                ax.set_xscale('log'); ax.set_xlabel(r'$\mathrm{Tr}(FF^\top)$')
                ax.set_xticks(tr_ticks); ax.set_xticklabels(tr_labels); ax.xaxis.set_minor_formatter(NullFormatter())
    axes[0, 0].set_yticks(tr_ticks); axes[0, 0].set_yticklabels(tr_labels); axes[0, 0].yaxis.set_minor_formatter(NullFormatter())
    axes[1, 0].set_yscale('linear'); axes[1, 0].set_ylim(.9935, 1.0005); axes[1, 0].set_yticks([.994, .996, .998, 1.0])
    top_legend(fig, ratios, colors,
               Line2D([], [], marker='o', color='.25', lw=0, ms=4, label='leading DE'),
               Line2D([], [], marker='o', mfc='none', mec='.25', lw=0, ms=4, label='MC'))
    fig.subplots_adjust(left=.1, right=.985, top=.865, bottom=.11, wspace=.62, hspace=.62)
    fig.savefig(ROOT / 'figures/supp/vanhateren_p500_random_null_diversity.pdf')
    fig.savefig(ROOT / 'tmp/null_random_preview.png', dpi=130); plt.close(fig)


def haar_maps():
    """p=500 Haar-random null frames in the span of the leading m PCs
    (data: notes/run_vanhateren_p500_haar_null_frames.py, run on the workstation)."""
    d = pd.read_csv(SRC / 'vanhateren_p500_haar_null_frame_summary.csv')
    ratios = sorted(d.noise_signal_ratio.unique()); colors = noise_colors(ratios)
    base = d[np.isclose(d.noise_signal_ratio, ratios[0])].sort_values('map_index')
    trace = base.trace_g.to_numpy(); order = np.argsort(trace)
    fig, axes = plt.subplots(2, 3, figsize=(7.4, 4.7))
    sc = axes[0, 0].scatter(base.m, trace, c=base.effective_rank_g, cmap='magma', s=11, alpha=.8,
                            edgecolor='none', vmin=340, vmax=480)
    axes[0, 0].set_xscale('log'); axes[0, 0].set_yscale('log')
    axes[0, 0].set_xlabel('PC span $m$ of the frame'); axes[0, 0].set_ylabel(r'$\mathrm{Tr}(FF^\top)$')
    cb = fig.colorbar(sc, ax=axes[0, 0], pad=.02); cb.set_label('effective rank', fontsize=8.5, labelpad=2); cb.ax.tick_params(labelsize=8)
    for color, ratio in zip(colors, ratios):
        s = d[np.isclose(d.noise_signal_ratio, ratio)].sort_values('map_index')
        for ax, (m, yl, _) in zip(axes[0, 1:], GEN):
            ax.plot(trace[order], s[f'de_{m}'].to_numpy()[order], color=color, lw=1.5)
            g = s.groupby('m')[['trace_g', f'mc_{m}_mean']].median()
            ax.scatter(g.trace_g, g[f'mc_{m}_mean'], color=color, s=14, edgecolor='white', linewidth=.4, zorder=3)
            ax.set_ylabel(yl)
        for ax, (m, yl, scale) in zip(axes[1], ACC):
            stat = 'median' if m == 'r2_acc' else 'mean'
            ax.plot(trace[order], s[f'de_{m}'].to_numpy()[order], color=color, lw=1.5)
            g = s.groupby('m')[['trace_g', f'mc_{m}_{stat}']].median()   # one marker per m: median of the 25 draws
            ax.scatter(g.trace_g, g[f'mc_{m}_{stat}'], color=color, s=14, edgecolor='white', linewidth=.4, zorder=3)
            ax.set_ylabel(yl); acc_scale(ax, scale)
    for i in range(2):
        for j in range(3):
            ax = axes[i, j]; ax.set_title(TITLES[i][j] if (i, j) != (0, 0) else 'Haar-random null frames'); style(ax)
            if (i, j) != (0, 0):
                ax.set_xscale('log'); ax.set_xlabel(r'$\mathrm{Tr}(FF^\top)$'); ax.set_xticks([1e5, 1e6, 1e7])
    axes[0, 1].set_yscale('log')
    axes[1, 0].set_yscale('linear'); axes[1, 0].set_ylim(.55, 1.03); axes[1, 0].set_yticks([.6, .7, .8, .9, 1.])
    top_legend(fig, ratios, colors,
               Line2D([], [], color='.25', lw=1.5, label='leading DE'),
               Line2D([], [], marker='o', color='.25', lw=0, ms=4.5, label='MC'))
    fig.subplots_adjust(left=.1, right=.985, top=.865, bottom=.11, wspace=.62, hspace=.62)
    fig.savefig(ROOT / 'figures/supp/vanhateren_p500_haar_null_frames.pdf')
    fig.savefig(ROOT / 'tmp/null_haar_preview.png', dpi=130); plt.close(fig)


def givens():
    """p=16 single-row Givens rotation (figures/supp/vanhateren_null_givens_full_metrics_paper.pdf);
    original plot: scripts/plot_vanhateren_null_givens_paper.py."""
    d = pd.read_csv(SRC / 'vanhateren_null_rotation_gap_summary.csv')
    ratios = sorted(d.noise_signal_ratio.unique()); colors = noise_colors(ratios)
    base = d[np.isclose(d.noise_signal_ratio, ratios[0])].sort_values('low_fraction')
    x = base.low_fraction.to_numpy(); marks = np.arange(0, len(x), 5)
    fig, axes = plt.subplots(2, 3, figsize=(7.4, 4.9), sharex=True)
    g = axes[0, 0]
    g.plot(x, base.trace_g, color='.18', lw=1.8); g.set_yscale('log'); g.set_ylabel(r'$\mathrm{Tr}(FF^\top)$')
    r = g.twinx(); r.plot(x, base.effective_rank_g, color='.55', lw=1.4, ls='--')
    r.tick_params(axis='y', colors='.45'); r.spines['top'].set_visible(False)
    g.text(.95, .5, 'effective\nrank', color='.45', fontsize=8.5, ha='right', va='center', transform=g.transAxes)
    for color, ratio in zip(colors, ratios):
        s_ = d[np.isclose(d.noise_signal_ratio, ratio)].sort_values('low_fraction')
        for ax, (m, yl, sc) in zip(axes[0, 1:], GEN):
            ax.plot(x, s_[f'de_{m}'], color=color, lw=1.7)
            ax.plot(x[marks], s_[f'mc_{m}'].to_numpy()[marks], 'o', color=color, ms=3.2, mec='white', mew=.4)
            ax.set_ylabel(yl); ax.set_yscale(sc)
        for ax, (m, yl, sc) in zip(axes[1], ACC):
            gk = 'gaussian_r2_acc_median' if m == 'r2_acc' else f'gaussian_{m}'
            mk = 'mc_r2_acc_median' if m == 'r2_acc' else f'mc_{m}'
            ax.plot(x, s_[f'de_{m}'], color=color, lw=1.2, ls=':')
            ax.plot(x, s_[gk], color=color, lw=1.7)
            ax.plot(x[marks], s_[mk].to_numpy()[marks], 'o', color=color, ms=3.2, mec='.15', mew=.35)
            ax.set_ylabel(yl)
            if sc == 'symlog':
                ax.set_yscale('symlog', linthresh=1.); ax.axhline(0, color='.55', lw=.7, ls='--')
            else: ax.set_yscale(sc)
            if m == 'slope_acc': ax.axhline(1., color='.55', lw=.7, ls='--')
    axes[1, 1].set_yticks([1, 0, -1e1, -1e3, -1e5, -1e7])
    for i in range(2):
        for j in range(3):
            ax = axes[i, j]; ax.set_title(TITLES[i][j]); style(ax)
            ax.text(-.2, 1.07, 'ABCDEF'[3*i+j], transform=ax.transAxes, fontsize=12, fontweight='bold',
                    ha='right', va='bottom')
    for ax in axes[1]:
        ax.set_xlabel(r'low-var. fraction $\sin^2\theta$'); ax.set_xticks([0, .5, 1])
    h = [Line2D([], [], color=c, lw=2.2, label=rf'$\sigma^2/S={q:g}$') for c, q in zip(colors, ratios)]
    h += [Line2D([], [], color='.2', lw=1.2, ls=':', label='leading DE'),
          Line2D([], [], color='.2', lw=1.7, label='Gaussian distributional DE'),
          Line2D([], [], color='.2', marker='o', lw=0, ms=4, label='MC')]
    fig.legend(handles=h[:4], loc='upper center', bbox_to_anchor=(.5, 1.0), ncol=4, frameon=False,
               fontsize=9, columnspacing=1.2, handlelength=1.6, handletextpad=.5)
    fig.legend(handles=h[4:], loc='upper center', bbox_to_anchor=(.5, .958), ncol=3, frameon=False,
               fontsize=9, columnspacing=1.2, handlelength=1.8, handletextpad=.5)
    fig.subplots_adjust(left=.1, right=.985, top=.835, bottom=.105, wspace=.64, hspace=.32)
    fig.savefig(ROOT / 'figures/supp/vanhateren_null_givens_full_metrics_paper.pdf')
    fig.savefig(ROOT / 'tmp/null_givens_preview.png', dpi=130); plt.close(fig)


if __name__ == '__main__':
    continuous(); random_maps(); haar_maps(); givens()
