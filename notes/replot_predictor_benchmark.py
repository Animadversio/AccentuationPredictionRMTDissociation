"""Replot figures/supp/predictor_benchmark_all_estimators.pdf (Fig. supp-nonlinear-benchmark)
in the convention of main Fig. 5D and of Figs. supp-nonlinear-robustness*:
raw log10 predictor against the outcome minus its fixed all-10-model site mean,
direction-aligned Pearson r, raw two-sided p < 0.05 stars, and 10/9/8/7-model
subsets drawn as filled diamond / filled circle / open diamond / open circle.

Plot-ready table: figures/supp/sources/predictor_benchmark_all_estimators.csv.
It is rebuilt with
    python notes/replot_predictor_benchmark.py --rebuild <code repo>
from tables/nonlinear_control/biological_validation/biological_validation_synopsis_v1.csv.gz
of AccentuationPredRMT (branch codex/organize-results-and-experiments), with the
same statistic as explorations/nonlinear_control/plot_robustness_benchmarks.py
(variant "main", control-session endpoint with the cross-session affine map),
extended to the finite-step and Stein estimators.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / 'figures/supp/sources/predictor_benchmark_all_estimators.csv'
OUT = ROOT / 'figures/supp/predictor_benchmark_all_estimators.pdf'

ENDPOINT = 'control_session_site_train_anchor_affine'
GEN = f'{ENDPOINT}_gen_test_mse'
OUTCOMES = [('control_slope', 'control_anchor_affine_slope', -1),
            ('control_mse', 'control_anchor_affine_mse', 1)]
TAUS = [('0p5', '0.5'), ('2', '2'), ('8', '8'), ('16', '16')]
# group -> (name as in the caption / Fig. supp-smoothing-scale, color, column stem)
GROUPS = {'smooth': ('Smoothed-Jacobian', '#cc79a7', 'geom_smooth_tau255_{}'),
          'neighborhood': ('Neighborhood', '#009e73', 'geom_neighborhood_tau255_{}'),
          'variance': ('Response-variance', '#e69f00', 'geom_variance_tau255_{}'),
          'step': ('Finite-step', '#56b4e9', 'geom_step_tau255_{}'),
          'stein': ('One-sided Stein', '#d55e00', 'geom_stein_tau255_{}'),
          'stein_antithetic': ('Antithetic Stein', '#332288', 'geom_stein_antithetic_R512_tau255_{}')}
COLORS = {'baseline': '#666666', 'local': '#0072b2', **{g: v[1] for g, v in GROUPS.items()}}
SUBSETS = [  # (name, marker, filled, legend) -- as in main Fig. 5D
    ('all_models', 'D', True, '10 models'),
    ('without_untrained', 'o', True, '9: no untrained AlexNet'),
    ('without_robust', 'D', False, '8: no CLIPAG, robust RN50'),
    ('without_robust_and_untrained', 'o', False, '7: none of the three')]


def predictors():
    rows = [('generalization_mse', 'Held-out MSE', 'baseline', GEN),
            ('exact_trace', r'Exact trace $T_\phi(\kappa)$', 'baseline', 'geom_exact__trace_mean'),
            ('exact_V', r'Exact local $V_\phi$', 'local', f'geom_exact__V_{ENDPOINT}_mean'),
            ('local_mc_V', r'Finite-difference local $V_\phi$', 'local', f'geom_local_mc__V_{ENDPOINT}_mean')]
    for group, (name, _, stem) in GROUPS.items():
        for tag, tau in TAUS:
            rows.append((f'{group}_{tag}', f'{name}  {tau}/255', group,
                         f'{stem.format(tag)}__V_{ENDPOINT}_mean'))
    return rows


def rebuild(repo):
    from scipy.stats import pearsonr
    # same table as biological_validation_synopsis_v1.parquet (csv copy needs no pyarrow)
    data = pd.read_csv(Path(repo) / 'tables/nonlinear_control/biological_validation'
                       / 'biological_validation_synopsis_v1.csv.gz', low_memory=False)
    untrained = data.model.eq('AlexNet_training_seed_01')
    robust = data.robust_model.astype(bool)
    masks = {'all_models': pd.Series(True, index=data.index), 'without_untrained': ~untrained,
             'without_robust': ~robust, 'without_robust_and_untrained': ~robust & ~untrained}
    out = []
    for order, (pid, label, group, col) in enumerate(predictors()):
        for role, outcome, sign in OUTCOMES:
            ok = (data[col] > 0) & np.isfinite(data[col]) & np.isfinite(data[outcome])
            ref = data.loc[ok].assign(logx=np.log10(data.loc[ok, col]))
            # outcome minus its fixed all-10-model site mean (over all valid rows)
            ref = ref.assign(y=ref[outcome] - ref.groupby('site_id')[outcome].transform('mean'))
            for name, *_ in SUBSETS:
                g = ref[masks[name][ref.index]]
                if len(g) < 3:
                    continue
                res = pearsonr(g.logx, g.y)
                out.append(dict(predictor_id=pid, label=label, group=group, order=order,
                                outcome_role=role, subset=name, n=len(g), n_sites=g.site_id.nunique(),
                                value=sign * res.statistic, p=res.pvalue))
    CSV.parent.mkdir(exist_ok=True)
    pd.DataFrame(out).to_csv(CSV, index=False)


def plot():
    tab = pd.read_csv(CSV)
    # One-sided Stein is kept in the table but not drawn: its estimate is negative
    # (no logarithm) for 60/77/210/217 of the 250 pairs at 0.5/2/8/16 per 255.
    tab = tab[tab.group != 'stein']
    plt.rcParams.update({'pdf.fonttype': 42, 'font.family': 'DejaVu Sans', 'mathtext.fontset': 'dejavusans',
                         'font.size': 6.5, 'axes.titlesize': 7.5, 'axes.labelsize': 7,
                         'xtick.labelsize': 6.2, 'ytick.labelsize': 6.2})
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 5.0), sharey=True, layout='constrained')
    meta = tab.drop_duplicates('predictor_id').sort_values('order')
    ypos = dict(zip(meta.predictor_id, np.arange(len(meta))[::-1]))
    full = {name: tab[tab.subset == name].n.max() for name, *_ in SUBSETS}
    for ax, letter, (role, title, sign) in zip(axes, 'AB', [('control_slope', 'Control slope', '-'),
                                                             ('control_mse', 'Direct control MSE', '+')]):
        d = tab[tab.outcome_role == role]
        for pid, g in d.groupby('predictor_id'):
            g = g.set_index('subset'); yi = ypos[pid]; color = COLORS[g.group.iloc[0]]
            ax.plot([g.value.min(), g.value.max()], [yi, yi], color='.8', lw=1.4, zorder=1)
            for k, (s, mk, filled, _) in enumerate(SUBSETS):
                if s not in g.index:
                    continue
                ax.scatter(g.loc[s, 'value'], yi, marker=mk, s=17 if mk == 'o' else 14,
                           facecolor=color if filled else 'white', edgecolor=color, linewidths=1.0, zorder=3 + k)
                if g.loc[s, 'p'] < .05:
                    ax.text(g.loc[s, 'value'], yi + .2, '★', color=color, ha='center', va='bottom',
                            fontsize=5, zorder=8)
            # annotate the number of valid site-model rows where some are missing
            if g.n.max() < full['all_models']:
                ns = '/'.join(str(int(g.loc[s, 'n'])) if s in g.index else '–' for s, *_ in SUBSETS)
                ax.text(g.value.max() + .025, yi, f'n={ns}', fontsize=4.8, color='.35', va='center')
        ax.axvline(0, color='.55', lw=.7); ax.grid(axis='x', color='.91', lw=.6)
        ax.set_xlim(min(tab.value.min(), 0) - .05, tab.value.max() + .06)
        ax.spines[['top', 'right', 'left']].set_visible(False); ax.tick_params(axis='y', length=0)
        ax.set_title(title)
        ax.set_xlabel(f'direction-aligned Pearson ${sign}r$')
        ax.text(-0.02 if letter == 'B' else -0.62, 1.01, letter, transform=ax.transAxes, fontsize=9,
                fontweight='bold', ha='right', va='bottom')
    axes[0].set_yticks(list(ypos.values()), list(meta.label))
    axes[0].set_ylim(-.7, len(ypos) - .3)
    handles = [plt.Line2D([], [], marker=mk, ls='', color='.3', markerfacecolor='.3' if f else 'white',
                          markersize=4, label=lab) for _, mk, f, lab in SUBSETS]
    handles.append(plt.Line2D([], [], marker='*', ls='', color='.3', markersize=6, label='raw p < 0.05'))
    fig.legend(handles=handles, loc='outside lower center', ncol=5, frameon=False, fontsize=6)
    fig.savefig(OUT)


if __name__ == '__main__':
    if '--rebuild' in sys.argv:
        rebuild(sys.argv[sys.argv.index('--rebuild') + 1])
    plot()
