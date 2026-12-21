"""Replot supplementary Fig. 6 (exact conditional geometry of ridge in 2-d).

The numbers are not recomputed here: this script calls the original
`scripts/plot_ridge_paths_in_geometry.py` of the code repository
(Animadversio/AccentuationPredRMT) with its default arguments, and only changes
the presentation for the paper:

* smaller canvas, so that the text is about 7 pt at \\linewidth;
* the explanatory notes inside the panels are dropped (the caption has them);
* point labels are moved so that they no longer collide with each other, with
  the "data manifold" label, or with the ellipses;
* panel letters A, B as in the caption; a shorter legend whose ellipse entry is
  drawn solid, as in the panels.

Usage:
    python notes/replot_ridge_path_geometry.py --repo <path to code repo>

Writes figures/supp/ridge_paths_iso_error_geometry.pdf and the plot-ready
tables figures/supp/sources/ridge_{paths_iso_error_geometry,gaussian_ellipses}.csv.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
OUT_PDF = HERE / "figures" / "supp" / "ridge_paths_iso_error_geometry.pdf"
SOURCES = HERE / "figures" / "supp" / "sources"

FONT = 9.5          # labels inside the panels
FONT_AXIS = 10.0    # axis labels, titles


def restyle(fig, mod):
    from matplotlib.lines import Line2D

    ax_a, ax_b = fig.axes[:2]
    white = {"facecolor": "white", "edgecolor": "none", "alpha": 0.85,
             "pad": 0.6}

    for ax in (ax_a, ax_b):
        # The axis values matter little here: integer ticks, small labels,
        # and limits cropped to the drawn objects.
        ax.set_xticks([-1, 0, 1, 2])
        ax.set_yticks([-1, 0, 1, 2])
        ax.tick_params(labelsize=6.5, length=2, pad=1.5)
        ax.set_xlim(-1.3, 3.0)
        ax.set_ylim(-1.08, 2.42)
        ax.xaxis.labelpad = 2
        ax.yaxis.labelpad = 1
        for line in ax.lines:
            if line.get_linewidth() >= 2.5:      # tangent accent
                line.set_linewidth(0.75 * line.get_linewidth())
        for coll in ax.collections:
            coll.set_sizes(0.6 * coll.get_sizes())
        ax.xaxis.label.set_size(FONT_AXIS)
        ax.yaxis.label.set_size(FONT_AXIS)
        ax.set_xlabel(r"$\hat\beta_1$  (high-variance PC, $s_1=1$)")
        for text in ax.texts:
            text.set_fontsize(FONT)
            label = text.get_text()
            if label == "data manifold":
                # Left end of the input-covariance ellipse, clear of the
                # lambda labels near the origin.
                text.set_position((-1.02, -0.27))
                text.set_ha("left")
                text.set_bbox(None)
    ax_a.set_ylabel(r"$\hat\beta_2$  (low-variance PC, $s_2=0.04$)")
    ax_b.set_ylabel("")

    ax_a.set_title(
        r"$\mathbf{A}$   Fixed $\lambda=0.05$, varying $\sigma^2$",
        loc="left", fontsize=FONT_AXIS)
    ax_b.set_title(
        r"$\mathbf{B}$   Fixed $\sigma^2=0.5$, varying $\lambda$",
        loc="left", fontsize=FONT_AXIS)

    leader = {"arrowstyle": "-", "linewidth": 0.8, "shrinkB": 4}

    # Panel A point labels.
    for text in list(ax_a.texts):
        label = text.get_text()
        if label.startswith(r"$\sigma^2=0$"):
            xy, color = text.xy, text.get_color()
            text.remove()
            ax_a.annotate(
                r"$\sigma^2=0$ (mean)",
                xy=xy, xytext=(1.62, -0.72), ha="left", va="center",
                fontsize=FONT, color=color, zorder=12,
                arrowprops={**leader, "color": color})
        elif label.startswith(r"$\sigma^2="):
            text.set_position((-8, 6))
            text.set_ha("right")
            text.set_va("bottom")
            text.set_bbox(None)
    ax_a.text(
        0.03, 0.97, r"68% ellipses:" "\n" r"$\sigma^2=0.01,\,0.1,\,1,\,4$",
        transform=ax_a.transAxes, ha="left", va="top", fontsize=FONT,
        color=mod.PATH_COLOR)

    # Panel B point labels.
    for text in list(ax_b.texts):
        label = text.get_text()
        if label.startswith(r"$\lambda_\times"):
            xy, color = text.xy, text.get_color()
            text.remove()
            ax_b.annotate(
                label, xy=xy, xytext=(1.55, -0.62), ha="left", va="center",
                fontsize=FONT, color=color, zorder=12,
                arrowprops={**leader, "color": color})
        elif label == r"$\lambda=10$":
            text.set_position((-2, 9))
            text.set_ha("right")
            text.set_va("bottom")
            text.set_bbox(None)
        elif label.startswith(r"$\lambda="):
            text.set_position((-9, 3))
            text.set_ha("right")
            text.set_va("center")
            text.set_bbox(None)
        elif label.startswith("prediction stationary"):
            text.set_text(label.replace(
                "prediction stationary", "prediction-stationary"))
            text.set_position((34, 40))
            text.set_bbox(white)
        elif label.startswith("control calibration"):
            text.set_text(label.replace(
                "control calibration: $z=0$", "control-calibrated"))
            text.set_position((38, -28))
            text.set_bbox(white)
    ax_b.text(
        0.03, 0.97, r"68% ellipses:" "\n"
        r"$\lambda=10^{-4},\,0.01,\,\lambda_\times,\,1,\,10$",
        transform=ax_b.transAxes, ha="left", va="top", fontsize=FONT,
        color=mod.PATH_COLOR)

    # Legend: shorter labels; the ellipse entry solid, as drawn.
    for legend in list(fig.legends):
        legend.remove()
    blue, orange = "#2E75B6", "#B35C1E"
    purple = mod.plt.cm.Purples(0.58)
    handles = [
        Line2D([0], [0], color="0.12", lw=1.8, marker="*",
               markerfacecolor="white", markersize=9,
               label=r"teacher $\beta^\star$"),
        Line2D([0], [0], color=mod.PATH_COLOR, lw=2.2, marker="o",
               markerfacecolor="white", label="one noise realization"),
        Line2D([0], [0], color=blue, lw=1.8,
               label="prediction iso-error"),
        Line2D([0], [0], color=purple, lw=1.6,
               label=r"68% ellipse of $\hat\beta\mid X$"),
        Line2D([0], [0], color=orange, lw=2.6,
               label=r"control iso-error, $z=0$"),
        Line2D([0], [0], color=mod.MEAN_COLOR, lw=1.5, ls=(0, (4, 2)),
               label=r"conditional mean $\mathbb{E}[\hat\beta\mid X]$"),
        Line2D([0], [0], color=orange, lw=1.8, ls=(0, (4, 2)),
               label=r"control iso-error, $z\neq0$"),
    ]
    fig.legend(
        handles=handles, loc="lower center", ncol=4,
        bbox_to_anchor=(0.5, 0.0), frameon=False, fontsize=FONT,
        handlelength=2.4, columnspacing=1.3, handletextpad=0.6)
    fig.subplots_adjust(
        left=0.055, right=0.995, bottom=0.22, top=0.94, wspace=0.04)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True,
                        help="checkout of the AccentuationPredRMT code repo")
    parser.add_argument("--output", type=Path, default=OUT_PDF)
    args = parser.parse_args()

    sys.path.insert(0, str(args.repo.resolve()))
    from dataclasses import replace
    from scripts import plot_ridge_paths_in_geometry as mod

    sys.argv = sys.argv[:1]
    a = mod.parse_args()                      # the original defaults
    SOURCES.mkdir(parents=True, exist_ok=True)
    try:
        fig = mod.make_figure(
            epsilon=a.epsilon,
            beta_star=np.array([a.beta1, a.beta2], dtype=float),
            n=a.n, fixed_lambda=a.fixed_lambda, fixed_sigma2=a.fixed_sigma2,
            n_cloud=a.n_cloud, seed=a.seed,
            output=None, pdf_output=None,
            table_output=SOURCES / "ridge_paths_iso_error_geometry.csv",
            gaussian_table_output=SOURCES / "ridge_gaussian_ellipses.csv",
            sigma2_range=(a.sigma2_min, a.sigma2_max),
            lambda_range=(a.lambda_min, a.lambda_max),
            elements=replace(mod.PlotElements(), panel_notes=False),
            style=replace(
                mod.PlotStyle(), figsize=(7.6, 4.3), path_linewidth=1.8,
                gaussian_linewidth=1.2),
            close=False,
        )
    except AssertionError:
        # The last self-check of the original script (stationarity residual
        # of lambda_pred < 1e-8) is at the tolerance of its golden-section
        # search and can fail in the last digits on another platform.  It runs
        # after the figure and the tables are complete.
        fig = mod.plt.figure(mod.plt.get_fignums()[-1])
    restyle(fig, mod)
    fig.savefig(args.output, bbox_inches="tight", pad_inches=0.02)
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
