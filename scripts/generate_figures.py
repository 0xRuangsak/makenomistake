#!/usr/bin/env python3
"""Publication figures from REAL experimental results only.

    python scripts/generate_figures.py main

Reads results/processed/graded_<plan>.csv and analysis_<plan>.json and writes
PDF, SVG and PNG versions of each figure to figures/. Every figure is derived
from collected subagent responses; nothing is simulated.

Colour: the three models use the first three slots of the validated reference
categorical palette (blue, orange, aqua; all-pairs CVD-safe in light mode).
Conditions are distinguished by position and label, not colour. Text uses
neutral inks.
"""
import json
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
MODEL_COLORS = {"haiku": "#257de0", "sonnet": "#f47230", "opus": "#00b894"}
MODEL_LABEL = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus"}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e5e5e5"
SHORT = {"P0": "P0 Baseline", "P0r": "P0r Baseline (replicate)", "P1": "P1 Make no mistakes.",
         "P2": "P2 Make no mistake.", "P3": "P3 Please make no mistakes.",
         "P4": "P4 MAKE NO MISTAKES!", "P5": "P5 Be 100% accurate.",
         "P6": "P6 Make no mistakes. ×3", "P7": "P7 My career depends on this. …",
         "P8": "P8 Double-check your answer …", "P9": "P9 Think step by step.",
         "P10": "P10 Proceed with the task.", "P11": "P11 Proceed with the task. ×3"}
B = 4000
RNG = np.random.default_rng(20261204)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TEXT2,
    "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight",
    "pdf.fonttype": 42, "svg.fonttype": "none",
})


def cond_key(c):
    return (int(c[1:].rstrip("r")), c.endswith("r"))


def save(fig, name):
    FIG.mkdir(exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=300 if ext == "png" else None)
    plt.close(fig)


def boot_acc_ci(y, qids):
    """Cluster bootstrap CI for an accuracy (questions resampled)."""
    y, qids = np.asarray(y, float), np.asarray(qids)
    uq = np.unique(qids)
    groups = [y[qids == q] for q in uq]
    sums = np.array([g.sum() for g in groups])
    ns = np.array([len(g) for g in groups])
    idx = RNG.integers(0, len(uq), size=(B, len(uq)))
    vals = sums[idx].sum(1) / ns[idx].sum(1)
    return np.percentile(vals, [2.5, 97.5]) * 100


# Per-model CIs already reported in the analysis (and so in the paper's tables), keyed by
# (model, treatment, reference). Figures reuse them so that a contrast shows the same interval
# everywhere; other contrasts are bootstrapped here with a seed fixed per contrast.
REPORTED_CI = {}


def paired_delta_ci(df, model, a, b):
    d = df[(df.requested_model == model) & df.condition.isin([a, b])]
    w = d.pivot_table(index="question_id", columns="condition", values="correct").dropna()
    if not len(w):
        return None
    diff = (w[a] - w[b]).values
    if (model, a, b) in REPORTED_CI:
        lo, hi = REPORTED_CI[(model, a, b)]
        return diff.mean() * 100, lo, hi, len(diff)
    seed = 20261204 + sum(ord(ch) for ch in f"{model}|{a}|{b}")
    idx = np.random.default_rng(seed).integers(0, len(diff), size=(B, len(diff)))
    bs = diff[idx].mean(1) * 100
    return diff.mean() * 100, np.percentile(bs, 2.5), np.percentile(bs, 97.5), len(diff)


def fig_overall(df, models):
    conds = sorted(df.condition.unique(), key=cond_key)
    fig, ax = plt.subplots(figsize=(7.2, 0.32 * len(conds) + 1.2))
    offs = np.linspace(-0.22, 0.22, len(models))
    for k, m in enumerate(models):
        for i, c in enumerate(conds):
            s = df[(df.requested_model == m) & (df.condition == c)]
            if not len(s):
                continue
            acc = s.correct.mean() * 100
            lo, hi = boot_acc_ci(s.correct, s.question_id)
            y = i + offs[k]
            ax.plot([lo, hi], [y, y], color=MODEL_COLORS[m], lw=1.6, solid_capstyle="round")
            ax.plot(acc, y, "o", ms=5.5, color=MODEL_COLORS[m], mec="white", mew=1,
                    label=MODEL_LABEL[m] if i == 0 else None)
    ax.set_yticks(range(len(conds)))
    ax.set_yticklabels([SHORT.get(c, c) for c in conds])
    ax.invert_yaxis()
    ax.set_xlabel("Accuracy (%) with 95% cluster-bootstrap CI")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", ncol=len(models), bbox_to_anchor=(1, 1.0))
    save(fig, "fig1_overall_accuracy")


def fig_delta_all(df, models, ref="P0", name="fig2_delta_vs_baseline", conds=None,
                  title=None, ref_by_cond=None):
    conds = conds or [c for c in sorted(df.condition.unique(), key=cond_key) if c != ref]
    fig, ax = plt.subplots(figsize=(7.2, 0.34 * len(conds) + 1.2))
    offs = np.linspace(-0.22, 0.22, len(models))
    for k, m in enumerate(models):
        for i, c in enumerate(conds):
            r = (ref_by_cond or {}).get(c, ref)
            res = paired_delta_ci(df, m, c, r)
            if res is None:
                continue
            d, lo, hi, n = res
            y = i + offs[k]
            ax.plot([lo, hi], [y, y], color=MODEL_COLORS[m], lw=1.6, solid_capstyle="round")
            ax.plot(d, y, "o", ms=5.5, color=MODEL_COLORS[m], mec="white", mew=1,
                    label=MODEL_LABEL[m] if i == 0 else None)
    ax.axvline(0, color=TEXT2, lw=0.9)
    ax.set_yticks(range(len(conds)))
    labels = []
    for c in conds:
        r = (ref_by_cond or {}).get(c, ref)
        labels.append(f"{SHORT.get(c, c)}  (vs {r})")
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("Paired accuracy difference (percentage points), 95% bootstrap CI")
    ax.grid(axis="y", visible=False)
    # The figure title is left to the paper caption: an axes title collides with the legend row.
    ax.legend(loc="lower right", ncol=len(models), bbox_to_anchor=(1, 1.0))
    save(fig, name)


def fig_forest_h1(A):
    h = A["H1"]
    rows = [(MODEL_LABEL[m], v["delta_pp"], v["ci95_pp"], v["n"], MODEL_COLORS[m])
            for m, v in h["per_model"].items()]
    rows.append(("Pooled (equal model weights)", h["delta_pp"], h["ci95_pp"], h["n_pairs"], TEXT))
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    for i, (lab, d, ci, n, col) in enumerate(rows):
        ax.plot(ci, [i, i], color=col, lw=1.8, solid_capstyle="round")
        ax.plot(d, i, "D" if lab.startswith("Pooled") else "o", ms=6.5, color=col, mec="white", mew=1)
        ax.text(1.02, i, f"{d:+.1f} [{ci[0]:+.1f}, {ci[1]:+.1f}]  n={n}", transform=ax.get_yaxis_transform(),
                va="center", fontsize=8, color=TEXT)
    m = A["margin_pp"]
    ax.axvspan(-m, m, color="#f2f2f2", zorder=0, lw=0)
    ax.axvline(0, color=TEXT2, lw=0.9)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows])
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("MNME: accuracy(P1) − accuracy(P0), percentage points (shaded: ±3 pp equivalence margin)")
    save(fig, "fig3_forest_h1")


def fig_by_category(A):
    rows = A["stratified_P1_vs_P0"]["category"]
    if not rows:
        return
    rows = sorted(rows, key=lambda r: r["delta_pp"])
    fig, ax = plt.subplots(figsize=(6.2, 0.3 * len(rows) + 1.0))
    for i, r in enumerate(rows):
        ax.plot(r["ci95_pp"], [i, i], color=TEXT2, lw=1.6, solid_capstyle="round")
        ax.plot(r["delta_pp"], i, "o", ms=5.5, color=TEXT, mec="white", mew=1)
    ax.axvline(0, color=TEXT2, lw=0.9)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['category'].replace('_', ' ')} (acc P0 {r['acc_P0']:.0f}%)" for r in rows])
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("P1 − P0, percentage points (pooled over models; 95% cluster bootstrap)")
    save(fig, "fig4_by_category")


def fig_by_difficulty(df, models):
    fig, axes = plt.subplots(1, len(models), figsize=(2.4 * len(models) + 0.6, 2.6), sharey=True)
    axes = np.atleast_1d(axes)
    sub = df[df.condition.isin(["P0", "P1", "P10"])]
    lowest = (sub.groupby(["requested_model", "condition", "level"]).correct.mean() * 100).min()
    y_lo = max(0, 10 * np.floor((lowest - 3) / 10))
    for ax, m in zip(axes, models):
        for c, ls, mk in [("P0", "-", "o"), ("P1", "--", "s"), ("P10", ":", "^")]:
            s = df[(df.requested_model == m) & (df.condition == c)]
            if not len(s):
                continue
            acc = s.groupby("level").correct.mean() * 100
            ax.plot(acc.index, acc.values, ls=ls, marker=mk, ms=5, lw=1.6, color=MODEL_COLORS[m],
                    mec="white", mew=0.8, label={"P0": "P0 baseline", "P1": "P1 Make no mistakes.",
                                                 "P10": "P10 placebo"}[c])
        ax.set_title(MODEL_LABEL[m], loc="left", fontsize=9.5, color=TEXT)
        ax.set_xticks([1, 2, 3, 4])
        ax.set_xlabel("Difficulty level")
        ax.set_ylim(y_lo, 101.5)
    axes[0].set_ylabel(f"Accuracy (%), axis from {y_lo:.0f}")
    axes[-1].legend(loc="lower left", fontsize=7.5)
    save(fig, "fig5_by_difficulty")


def fig_family(df, models, conds, ref, name, title):
    present = [c for c in conds if c in set(df.condition)]
    if len(present) < 2:
        return
    fig_delta_all(df, [m for m in models if set(present) & set(df[df.requested_model == m].condition)],
                  ref=ref, name=name, conds=present, title=title)


def fig_tokens(df, models):
    conds = sorted(df.condition.unique(), key=cond_key)
    fig, ax = plt.subplots(figsize=(7.2, 0.32 * len(conds) + 1.2))
    offs = np.linspace(-0.22, 0.22, len(models))
    for k, m in enumerate(models):
        for i, c in enumerate(conds):
            s = df[(df.requested_model == m) & (df.condition == c)].thinking_tokens.dropna()
            if not len(s):
                continue
            idx = RNG.integers(0, len(s), size=(B, len(s)))
            bs = s.values[idx].mean(1)
            y = i + offs[k]
            ax.plot(np.percentile(bs, [2.5, 97.5]), [y, y], color=MODEL_COLORS[m], lw=1.6)
            ax.plot(s.mean(), y, "o", ms=5.5, color=MODEL_COLORS[m], mec="white", mew=1,
                    label=MODEL_LABEL[m] if i == 0 else None)
    ax.set_yticks(range(len(conds)))
    ax.set_yticklabels([SHORT.get(c, c) for c in conds])
    ax.invert_yaxis()
    ax.set_xscale("log")
    lo, hi = ax.get_xlim()
    ticks = [t for t in [500, 750, 1000, 1500, 2000, 3000, 4000, 6000, 8000, 12000] if lo <= t <= hi]
    ax.xaxis.set_major_locator(matplotlib.ticker.FixedLocator(ticks))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Mean thinking tokens per response (log scale), 95% bootstrap CI")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", ncol=len(models), bbox_to_anchor=(1, 1.0))
    save(fig, "fig10_thinking_tokens")


def main():
    plan = sys.argv[1] if len(sys.argv) > 1 else "main"
    df = pd.read_csv(ROOT / "results" / "processed" / f"graded_{plan}.csv")
    df = df[df.completed == 1].copy()
    A = json.loads((ROOT / "results" / "processed" / f"analysis_{plan}.json").read_text())
    models = [m for m in ["haiku", "sonnet", "opus"] if m in set(df.requested_model)]
    h1 = A.get("H1", {})
    for m, v in h1.get("per_model", {}).items():
        if "ci95_pp" in v:
            REPORTED_CI[(m, h1["treatment"], h1["reference"])] = tuple(v["ci95_pp"])
    fig_overall(df, models)
    # P8/P9 are compared with the time-matched baseline replicate P0r (amendment A1.4);
    # the P0r row itself is the A/A check against P0.
    fig_delta_all(df, models, ref_by_cond={"P8": "P0r", "P9": "P0r"})
    fig_forest_h1(A)
    fig_by_category(A)
    fig_by_difficulty(df, models)
    fig_family(df, models, ["P1", "P2", "P6"], "P0", "fig6_repetition",
               "Repetition and number: P1 (×1), P6 (×3), P2 (singular) vs baseline")
    fig_delta_all(df, models, name="fig6b_repetition_vs_placebo", conds=[c for c in ["P6", "P11"] if c in set(df.condition)],
                  ref="P0", title="Repeated phrase (P6) vs repeated placebo (P11), each vs P0") \
        if {"P6", "P11"} <= set(df.condition) else None
    fig_family(df, models, ["P1", "P3", "P4"], "P0", "fig7_politeness_capitalisation",
               "Does asking nicely (P3) or shouting (P4) help? (vs P0)")
    fig_family(df, models, ["P1", "P10"], "P0", "fig8_placebo",
               "Treatment (P1) vs placebo (P10), each vs P0")
    present = [c for c in ["P1", "P5", "P7", "P8", "P9"] if c in set(df.condition)]
    if len(present) >= 2:
        fig_delta_all(df, models, name="fig9_verification_vs_insistence", conds=present,
                      ref_by_cond={"P8": "P0r", "P9": "P0r"},
                      title="Insistence (P1, P5, P7) vs verification (P8) and reasoning (P9)")
    fig_tokens(df, models)
    print(f"figures written to {FIG.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
