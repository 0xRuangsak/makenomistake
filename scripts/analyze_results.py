#!/usr/bin/env python3
"""Preregistered statistical analysis (protocol §7).

    python scripts/analyze_results.py main

Inputs : results/processed/graded_<plan>.csv
Outputs: results/processed/analysis_<plan>.json   (all numbers used in the paper)
         results/processed/summary_<plan>.md      (human-readable tables)
         results/processed/accuracy_<plan>.csv    (model x condition accuracy)

Conventions
* Unit of pairing: (model, question). A pair is complete when both conditions
  have a completed invocation (failed invocations are missing, not incorrect).
* Pooled estimand: mean over models of per-model paired accuracy differences
  (models weighted equally), in percentage points.
* Tests: exact two-sided McNemar (binomial on discordant pairs, pooled over models).
* CIs: percentile cluster bootstrap resampling questions (all models' pairs for
  a question move together), B = 10,000, fixed seed.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
B = 10_000
SEED = 20261204
MARGIN = 3.0  # practical equivalence margin, percentage points
MODELS = ["haiku", "sonnet", "opus"]
COND_NAMES = {"P0": "Baseline", "P1": "Make no mistakes.", "P2": "Make no mistake.",
              "P3": "Please make no mistakes.", "P4": "MAKE NO MISTAKES!",
              "P5": "Be 100% accurate.", "P6": "Make no mistakes. x3",
              "P7": "My career depends on this. Make no mistakes.",
              "P8": "Double-check your answer before responding.",
              "P9": "Think step by step.", "P10": "Proceed with the task.",
              "P11": "Proceed with the task. x3", "P0r": "Baseline (replicate, stage M2)"}


# ---------------------------------------------------------------- primitives
def mcnemar_exact(n10: int, n01: int) -> float:
    n = n10 + n01
    if n == 0:
        return 1.0
    return float(min(1.0, stats.binomtest(n10, n, 0.5, alternative="two-sided").pvalue))


def holm(pvals: dict) -> dict:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, running = {}, 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out


def bh(pvals: dict) -> dict:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    adj = [0.0] * m
    prev = 1.0
    for i in range(m - 1, -1, -1):
        prev = min(prev, items[i][1] * m / (i + 1))
        adj[i] = min(1.0, prev)
    return {items[i][0]: adj[i] for i in range(m)}


def paired_frame(df, a, b, models, exclude_tool_pairs=False, exclude_parse_fail=False):
    """Wide frame of complete (model, question) pairs for conditions a (treatment) and b (reference)."""
    d = df[df.condition.isin([a, b]) & df.requested_model.isin(models) & (df.completed == 1)]
    w = d.pivot_table(index=["requested_model", "question_id"], columns="condition",
                      values=["correct", "n_tool_calls", "parse_ok", "thinking_tokens",
                              "output_tokens", "latency_ms", "visible_text_chars"],
                      aggfunc="first")
    w = w.dropna(subset=[("correct", a), ("correct", b)])
    if exclude_tool_pairs:
        w = w[(w[("n_tool_calls", a)] == 0) & (w[("n_tool_calls", b)] == 0)]
    if exclude_parse_fail:
        w = w[(w[("parse_ok", a)].astype(bool)) & (w[("parse_ok", b)].astype(bool))]
    out = pd.DataFrame({
        "model": w.index.get_level_values(0), "question_id": w.index.get_level_values(1),
        "ya": w[("correct", a)].astype(int).values, "yb": w[("correct", b)].astype(int).values})
    for col in ["thinking_tokens", "output_tokens", "latency_ms", "visible_text_chars"]:
        out[f"{col}_a"] = w[(col, a)].astype(float).values
        out[f"{col}_b"] = w[(col, b)].astype(float).values
    return out


def pooled_delta(pf, models):
    per = []
    for m in models:
        s = pf[pf.model == m]
        if len(s):
            per.append((s.ya - s.yb).mean())
    return 100 * float(np.mean(per)) if per else float("nan")


def boot_weights(n_q, rng):
    """B x n_q matrix of resampling counts: drawing n_q questions with replacement is a
    multinomial(n_q, uniform) draw of how often each question is picked."""
    return rng.multinomial(n_q, np.full(n_q, 1.0 / n_q), size=B)


def cluster_bootstrap(pf, models, stat, rng, col=None):
    """Cluster (question-level) bootstrap. Questions are resampled with replacement and the
    statistic is recomputed from per-question sufficient statistics (vectorised).
    stat: "delta" (pooled_delta, pp), "rer" (relative error reduction) or "meandiff"
    (mean of col_a - col_b over all pairs)."""
    qids = pf.question_id.unique()
    qpos = {q: i for i, q in enumerate(qids)}
    qi = pf.question_id.map(qpos).values
    W = boot_weights(len(qids), rng).astype(float)
    if stat == "meandiff":
        d = (pf[f"{col}_a"] - pf[f"{col}_b"]).values.astype(float)
        sd = np.bincount(qi, weights=d, minlength=len(qids))
        n = np.bincount(qi, minlength=len(qids)).astype(float)
        return (W @ sd) / (W @ n)
    acc_a, acc_b = [], []
    for m in models:
        mask = (pf.model == m).values
        if not mask.any():
            continue
        n = np.bincount(qi[mask], minlength=len(qids)).astype(float)
        sa = np.bincount(qi[mask], weights=pf.ya.values[mask].astype(float), minlength=len(qids))
        sb = np.bincount(qi[mask], weights=pf.yb.values[mask].astype(float), minlength=len(qids))
        with np.errstate(invalid="ignore", divide="ignore"):
            wn = W @ n
            acc_a.append((W @ sa) / wn)
            acc_b.append((W @ sb) / wn)
    acc_a, acc_b = np.vstack(acc_a), np.vstack(acc_b)
    if stat == "delta":
        return 100 * np.nanmean(acc_a - acc_b, axis=0)
    if stat == "rer":
        ea = 1 - np.nanmean(acc_a, axis=0)
        eb = 1 - np.nanmean(acc_b, axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(eb > 0, (eb - ea) / eb, np.nan)
    raise ValueError(stat)


def add_collection_window(df, gap_minutes=30):
    """Label each response with the collection window it started in. A new window starts
    whenever the gap between consecutive start times in a stage exceeds gap_minutes (the
    usage-limit interruptions are the only such gaps; each stage has three windows)."""
    df = df.copy()
    df["window"] = ""
    t = pd.to_datetime(df.started_at, utc=True, errors="coerce")
    for plan_name in df.plan.dropna().unique():
        m = (df.plan == plan_name) & t.notna()
        order = t[m].sort_values()
        w = (order.diff() > pd.Timedelta(minutes=gap_minutes)).cumsum()
        df.loc[w.index, "window"] = [f"{plan_name}-w{int(i)}" for i in w]
    return df


def stages_of(df, cond):
    return sorted(set(df[df.condition == cond].plan)) if "plan" in df else []


def contrast(df, a, b, models, label, rng, **kw):
    pf = paired_frame(df, a, b, models, **kw)
    sa, sb = stages_of(df, a), stages_of(df, b)
    res = {"contrast": label, "treatment": a, "reference": b, "models": models,
           "n_pairs": int(len(pf)), "n_questions": int(pf.question_id.nunique()),
           "stages": {a: sa, b: sb}, "cross_stage": bool(sa and sb and sa != sb)}
    if len(pf) == 0:
        return res, pf
    n10 = int(((pf.ya == 1) & (pf.yb == 0)).sum())
    n01 = int(((pf.ya == 0) & (pf.yb == 1)).sum())
    per_model = {}
    for m in models:
        s = pf[pf.model == m]
        if not len(s):
            continue
        m10 = int(((s.ya == 1) & (s.yb == 0)).sum())
        m01 = int(((s.ya == 0) & (s.yb == 1)).sum())
        per_model[m] = {"n": int(len(s)), "acc_treatment": 100 * s.ya.mean(),
                        "acc_reference": 100 * s.yb.mean(),
                        "delta_pp": 100 * (s.ya - s.yb).mean(), "n10": m10, "n01": m01,
                        "p_mcnemar": mcnemar_exact(m10, m01)}
    acc_a = float(np.mean([v["acc_treatment"] for v in per_model.values()]))
    acc_b = float(np.mean([v["acc_reference"] for v in per_model.values()]))
    delta = pooled_delta(pf, models)
    boots = cluster_bootstrap(pf, models, "delta", rng)
    err_a, err_b = 100 - acc_a, 100 - acc_b

    rer = (err_b - err_a) / err_b if err_b > 0 else float("nan")
    rer_boot = cluster_bootstrap(pf, models, "rer", rng)
    disc_rate = (n10 + n01) / len(pf)
    se_boot = float(np.std(boots, ddof=1))
    p = mcnemar_exact(n10, n01)
    ci95 = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
    ci90 = [float(np.percentile(boots, 5)), float(np.percentile(boots, 95))]
    # paired (conditional) odds ratio with exact Clopper-Pearson-based CI
    if n10 + n01 > 0:
        lo, hi = stats.binomtest(n10, n10 + n01).proportion_ci(0.95, method="exact")
        or_ci = [lo / (1 - lo) if lo < 1 else math.inf, hi / (1 - hi) if hi < 1 else math.inf]
    else:
        or_ci = [float("nan"), float("nan")]
    res.update({
        "acc_treatment": acc_a, "acc_reference": acc_b, "delta_pp": delta,
        "ci95_pp": ci95, "ci90_pp": ci90, "se_boot_pp": se_boot,
        "n10": n10, "n01": n01, "discordance_rate": disc_rate, "p_mcnemar": p,
        "paired_odds_ratio": (n10 / n01) if n01 else (math.inf if n10 else float("nan")),
        "paired_odds_ratio_ci95": or_ci,
        "relative_error_reduction": rer,
        "rer_ci95": [float(np.nanpercentile(rer_boot, 2.5)), float(np.nanpercentile(rer_boot, 97.5))],
        "equivalent_within_margin": bool(ci90[0] > -MARGIN and ci90[1] < MARGIN),
        # MDE at 80% power, two-sided alpha .05: (z_.975 + z_.8) * SE
        "mde_pp_bootstrap": (stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) * se_boot,
        "mde_pp_independent_pairs": (stats.norm.ppf(0.975) + stats.norm.ppf(0.8))
        * 100 * math.sqrt(disc_rate / len(pf)) if len(pf) else float("nan"),
        "per_model": per_model,
    })
    return res, pf


def classify(res, p_adj=None):
    p = res["p_mcnemar"] if p_adj is None else p_adj
    if p < 0.05 and res["delta_pp"] > 0:
        cat = "significant improvement"
    elif p < 0.05 and res["delta_pp"] < 0:
        cat = "significant degradation"
    elif res["equivalent_within_margin"]:
        cat = "practical equivalence"
    else:
        cat = "inconclusive"
    if p < 0.05 and res["equivalent_within_margin"]:
        cat += " (also within ±3 pp equivalence margin)"
    return cat


def gee_check(df, a, b, models):
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    d = df[df.condition.isin([a, b]) & df.requested_model.isin(models) & (df.completed == 1)].copy()
    d["treat"] = (d.condition == a).astype(int)
    if d.requested_model.nunique() > 1:
        formula = "correct ~ treat + C(requested_model)"
    else:
        formula = "correct ~ treat"
    try:
        mod = smf.gee(formula, groups="question_id", data=d, family=sm.families.Binomial(),
                      cov_struct=sm.cov_struct.Exchangeable()).fit()
        return {"log_odds_treat": float(mod.params["treat"]), "se": float(mod.bse["treat"]),
                "p": float(mod.pvalues["treat"]), "n_obs": int(len(d))}
    except Exception as e:  # noqa: BLE001
        return {"error": repr(e)}


def secondary_outcomes(pf):
    out = {}
    for col in ["thinking_tokens", "output_tokens", "latency_ms", "visible_text_chars"]:
        a, b = pf[f"{col}_a"], pf[f"{col}_b"]
        ok = a.notna() & b.notna()
        if ok.sum() < 5:
            continue
        diff = (a[ok] - b[ok]).values
        try:
            wp = float(stats.wilcoxon(a[ok], b[ok], zero_method="wilcox").pvalue)
        except ValueError:
            wp = float("nan")
        out[col] = {"mean_treatment": float(a[ok].mean()), "mean_reference": float(b[ok].mean()),
                    "mean_diff": float(diff.mean()), "median_treatment": float(a[ok].median()),
                    "median_reference": float(b[ok].median()), "wilcoxon_p": wp,
                    "n": int(ok.sum())}
    return out


def boot_ci_of_mean_diff(pf, col, rng):
    sub = pf.dropna(subset=[f"{col}_a", f"{col}_b"])
    if len(sub) < 5:
        return [float("nan"), float("nan")]
    v = cluster_bootstrap(sub, [], "meandiff", rng, col=col)
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def heterogeneity(res):
    """Chi-square test of homogeneity of per-model deltas (inverse-variance weights, bootstrap SEs)."""
    est = [(m, v["delta_pp"], v.get("se_boot_pp")) for m, v in res["per_model"].items()]
    est = [(m, d, s) for m, d, s in est if s and s > 0]
    if len(est) < 2:
        return {"Q": float("nan"), "df": 0, "p": float("nan")}
    w = np.array([1 / s ** 2 for _, _, s in est])
    d = np.array([x for _, x, _ in est])
    dbar = float((w * d).sum() / w.sum())
    Q = float((w * (d - dbar) ** 2).sum())
    return {"Q": Q, "df": len(est) - 1, "p": float(stats.chi2.sf(Q, len(est) - 1)),
            "weighted_mean_pp": dbar}


def main():
    plan = sys.argv[1] if len(sys.argv) > 1 else "main"
    df = pd.read_csv(ROOT / "results" / "processed" / f"graded_{plan}.csv")
    rng = np.random.default_rng(SEED)
    models = [m for m in MODELS if m in set(df.requested_model)]
    A = {"plan": plan, "models": models, "bootstrap_B": B, "seed": SEED, "margin_pp": MARGIN}

    # ---------------------------------------------------- descriptive tables
    done = df[df.completed == 1]
    acc = (done.groupby(["requested_model", "condition"])
           .agg(n=("correct", "size"), acc=("correct", "mean"), parse_ok=("parse_ok", "mean"),
                tool_calls=("n_tool_calls", "sum"), thinking=("thinking_tokens", "mean"),
                output=("output_tokens", "mean"), latency_ms=("latency_ms", "median"))
           .reset_index())
    acc["acc"] *= 100
    acc.to_csv(ROOT / "results" / "processed" / f"accuracy_{plan}.csv", index=False)
    A["completion"] = {
        "planned_or_attempted": int(len(df)), "completed": int(df.completed.sum()),
        "failed": int((df.completed == 0).sum()),
        "served_models": {m: sorted(set(df[df.requested_model == m].served_model.dropna()))
                          for m in models},
        "effort_recorded": sorted(set(df.effort.dropna())),
        "prompt_delivered_match_all": bool(df[df.completed == 1].prompt_delivered_match.all()),
        "tool_call_invocations": int((done.n_tool_calls > 0).sum()),
        "parse_failures": int((done.parse_ok == False).sum()),  # noqa: E712
        "distinct_system_hashes": {m: sorted(set(done[done.requested_model == m].system_hash.dropna().astype(int)))
                                   for m in models},
    }

    # ---------------------------------------------------- primary H1
    h1, pf1 = contrast(df, "P1", "P0", models, "H1: P1 vs P0", rng)
    for m in list(h1["per_model"]):
        sub = pf1[pf1.model == m]
        v = cluster_bootstrap(sub, [m], "delta", rng)
        h1["per_model"][m]["se_boot_pp"] = float(np.std(v, ddof=1))
        h1["per_model"][m]["ci95_pp"] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        h1["per_model"][m]["ci90_pp"] = [float(np.percentile(v, 5)), float(np.percentile(v, 95))]
        ci90 = h1["per_model"][m]["ci90_pp"]
        h1["per_model"][m]["equivalent_within_margin"] = bool(ci90[0] > -MARGIN and ci90[1] < MARGIN)
    h1["per_model_p_holm"] = holm({m: v["p_mcnemar"] for m, v in h1["per_model"].items()})
    h1["classification"] = classify(h1)
    h1["gee"] = gee_check(df, "P1", "P0", models)
    h1["secondary_outcomes"] = secondary_outcomes(pf1)
    for col in h1["secondary_outcomes"]:
        h1["secondary_outcomes"][col]["ci95_mean_diff"] = boot_ci_of_mean_diff(pf1, col, rng)
    h1["sensitivity_exclude_tool_pairs"] = {k: v for k, v in contrast(
        df, "P1", "P0", models, "H1 sens: no tool pairs", rng, exclude_tool_pairs=True)[0].items()
        if k in ("n_pairs", "delta_pp", "ci95_pp", "p_mcnemar")}
    h1["sensitivity_exclude_parse_fail"] = {k: v for k, v in contrast(
        df, "P1", "P0", models, "H1 sens: no parse fails", rng, exclude_parse_fail=True)[0].items()
        if k in ("n_pairs", "delta_pp", "ci95_pp", "p_mcnemar")}
    # Deviation (logged 2026-12-04): M1 was interrupted by the subscription usage limit and
    # finished ~4.5 h later. Exploratory check: H1 on pairs whose two responses started in the
    # same collection window.
    dfw = add_collection_window(df)
    same = []
    for (m, q), g in dfw[(dfw.completed == 1) & dfw.condition.isin(["P0", "P1"])].groupby(
            ["requested_model", "question_id"]):
        if len(g) == 2 and g.window.nunique() == 1:
            same.append((m, q))
    same_idx = pd.MultiIndex.from_tuples(same, names=["requested_model", "question_id"])
    df_same = dfw[pd.MultiIndex.from_frame(dfw[["requested_model", "question_id"]]).isin(same_idx)]
    r_same = contrast(df_same, "P1", "P0", models, "H1 sens: same collection window", rng)[0]
    h1["sensitivity_same_window"] = {k: r_same.get(k) for k in (
        "n_pairs", "delta_pp", "ci95_pp", "p_mcnemar")}
    h1["collection_windows"] = {k: int(v) for k, v in dfw[dfw.completed == 1].window.value_counts().items()}
    h1["heterogeneity_H5"] = heterogeneity(h1)
    A["H1"] = h1

    # ---------------------------------------------------- secondary family H2-H4
    sec = {}
    # Amendment A1.4: H3a and H4 use the time-matched baseline replicate P0r (stage M2);
    # H3b (P8 vs P1) is cross-stage. Versions against M1's P0 are sensitivity analyses.
    for key, (a, b) in {"H2": ("P1", "P10"), "H3a": ("P8", "P0r"), "H3b": ("P8", "P1"),
                        "H4": ("P9", "P0r")}.items():
        r, pf = contrast(df, a, b, models, f"{key}: {a} vs {b}", rng)
        if r["n_pairs"]:
            r["secondary_outcomes"] = secondary_outcomes(pf)
            r["gee"] = gee_check(df, a, b, models)
        sec[key] = r
    padj = holm({k: v["p_mcnemar"] for k, v in sec.items() if v["n_pairs"]})
    for k, v in sec.items():
        if v["n_pairs"]:
            v["p_holm"] = padj[k]
            v["classification"] = classify(v, padj[k])
    A["secondary"] = sec
    A["secondary_sensitivity_vs_M1_P0"] = {}
    for key, (a, b) in {"H3a": ("P8", "P0"), "H4": ("P9", "P0")}.items():
        r, _ = contrast(df, a, b, models, f"{key} sens: {a} vs {b} (M1 baseline)", rng)
        if r["n_pairs"]:
            A["secondary_sensitivity_vs_M1_P0"][key] = {k: r[k] for k in (
                "n_pairs", "delta_pp", "ci95_pp", "p_mcnemar", "cross_stage", "per_model")}

    # ---------------------------------------------------- A/A check (amendment A1.4)
    aa, pf_aa = contrast(df, "P0r", "P0", models, "A/A: P0r vs P0 (identical prompts)", rng)
    if aa["n_pairs"]:
        aa["classification"] = classify(aa)
        aa["discordance_rate"] = float(((pf_aa.ya != pf_aa.yb)).mean())
        aa["per_model_discordance"] = {m: float((s.ya != s.yb).mean())
                                       for m, s in pf_aa.groupby("model")}
        aa["secondary_outcomes"] = secondary_outcomes(pf_aa)
    A["aa_check"] = aa

    # ---------------------------------------------------- exploratory family
    explo = {}
    pairs = [(c, "P0") for c in ["P2", "P3", "P4", "P5", "P6", "P7", "P10", "P11"]]
    pairs += [("P2", "P1"), ("P3", "P1"), ("P4", "P1"), ("P5", "P1"), ("P6", "P1"),
              ("P7", "P1"), ("P6", "P11"), ("P9", "P1"), ("P9", "P8"), ("P10", "P0r")]
    for a, b in pairs:
        ms = [m for m in models if {a, b} <= set(df[df.requested_model == m].condition)]
        if not ms:
            continue
        r, pf = contrast(df, a, b, ms, f"{a} vs {b}", rng)
        if r["n_pairs"]:
            r["secondary_outcomes"] = {k: v for k, v in secondary_outcomes(pf).items()
                                       if k in ("thinking_tokens", "output_tokens")}
            explo[f"{a}_vs_{b}"] = r
    padj = bh({k: v["p_mcnemar"] for k, v in explo.items()})
    for k, v in explo.items():
        v["p_bh"] = padj[k]
        v["classification"] = classify(v, padj[k])
    A["exploratory"] = explo

    # dose-response over repetitions 0 / 1 / 3 (P0 -> P1 -> P6), per model where available
    dose = {}
    for m in models:
        conds = set(df[df.requested_model == m].condition)
        if not {"P0", "P1", "P6"} <= conds:
            continue
        d = done[(done.requested_model == m) & done.condition.isin(["P0", "P1", "P6"])]
        w = d.pivot_table(index="question_id", columns="condition", values="correct").dropna()
        x = np.array([0, 1, 3], dtype=float)
        xc = x - x.mean()

        ys = w[["P0", "P1", "P6"]].values.astype(float)
        per_q = 100 * (ys @ xc) / (xc @ xc)  # per-question least-squares slope
        Wd = boot_weights(len(per_q), rng).astype(float)
        vals = (Wd @ per_q) / len(per_q)

        def slope(sub):
            return float(100 * (sub[["P0", "P1", "P6"]].values.astype(float) @ xc).mean() / (xc @ xc))

        s = slope(w)
        p = 2 * min((vals <= 0).mean(), (vals >= 0).mean())
        dose[m] = {"n_questions": int(len(w)), "slope_pp_per_repetition": s,
                   "ci95": [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))],
                   "bootstrap_p_two_sided": float(min(1.0, p)),
                   "acc": {c: 100 * float(w[c].mean()) for c in ["P0", "P1", "P6"]}}
    A["dose_response"] = dose

    # ---------------------------------------------------- breakdowns (descriptive)
    brk = {}
    for dim in ["category", "level"]:
        t = (done.groupby(["requested_model", "condition", dim]).correct.mean() * 100).reset_index()
        brk[dim] = t.to_dict(orient="records")
    A["breakdowns"] = brk
    # per-difficulty and per-category P1 - P0 deltas (descriptive, with bootstrap CIs)
    strat = {}
    for dim in ["level", "category"]:
        rows = []
        for val in sorted(done[dim].unique(), key=str):
            sub = df[df[dim] == val]
            r, _ = contrast(sub, "P1", "P0", models, f"P1 vs P0 | {dim}={val}", rng)
            if r["n_pairs"]:
                rows.append({dim: val, "n_pairs": r["n_pairs"], "delta_pp": r["delta_pp"],
                             "ci95_pp": r["ci95_pp"], "acc_P0": r["acc_reference"],
                             "acc_P1": r["acc_treatment"], "p_mcnemar": r["p_mcnemar"]})
        strat[dim] = rows
    A["stratified_P1_vs_P0"] = strat

    out = ROOT / "results" / "processed" / f"analysis_{plan}.json"
    out.write_text(json.dumps(A, indent=2, default=lambda o: None if (isinstance(o, float) and math.isnan(o)) else str(o)))
    write_summary(A, acc, plan)
    print(f"wrote {out.relative_to(ROOT)}")


def fmt_ci(ci):
    return f"[{ci[0]:+.1f}, {ci[1]:+.1f}]"


def cond_key(c):
    return (int(c[1:].rstrip("r")), c.endswith("r"))


def write_summary(A, acc, plan):
    L = [f"# Analysis summary ({plan})", ""]
    c = A["completion"]
    L += [f"Completed invocations: {c['completed']} / {c['planned_or_attempted']} attempted; "
          f"failed: {c['failed']}; tool-call invocations: {c['tool_call_invocations']}; "
          f"parse failures: {c['parse_failures']}.", "",
          f"Served models: {c['served_models']}", ""]
    L += ["## Accuracy by model and condition (%)", "", "| model | " +
          " | ".join(sorted(set(acc.condition), key=cond_key)) + " |",
          "|---|" + "---|" * acc.condition.nunique()]
    for m in A["models"]:
        row = []
        for cnd in sorted(set(acc.condition), key=cond_key):
            v = acc[(acc.requested_model == m) & (acc.condition == cnd)]
            row.append(f"{v.acc.iloc[0]:.1f} (n={v.n.iloc[0]})" if len(v) else "–")
        L.append(f"| {m} | " + " | ".join(row) + " |")
    h = A["H1"]
    L += ["", "## Primary hypothesis H1: P1 vs P0", "",
          f"Pooled Δ = {h['delta_pp']:+.2f} pp, 95% CI {fmt_ci(h['ci95_pp'])}, 90% CI {fmt_ci(h['ci90_pp'])}; "
          f"exact McNemar p = {h['p_mcnemar']:.4g} (n10={h['n10']}, n01={h['n01']}, pairs={h['n_pairs']}); "
          f"RER = {h['relative_error_reduction']:+.3f} {fmt_ci(h['rer_ci95'])}; "
          f"classification: **{h['classification']}**; MDE(80%) ≈ {h['mde_pp_bootstrap']:.1f} pp.", ""]
    L += ["| model | n | acc P0 | acc P1 | Δ pp | 95% CI | p (McNemar) | p (Holm) |", "|---|---|---|---|---|---|---|---|"]
    for m, v in h["per_model"].items():
        L.append(f"| {m} | {v['n']} | {v['acc_reference']:.1f} | {v['acc_treatment']:.1f} | {v['delta_pp']:+.1f} | "
                 f"{fmt_ci(v['ci95_pp'])} | {v['p_mcnemar']:.3g} | {h['per_model_p_holm'][m]:.3g} |")
    L += ["", "## Secondary family (Holm)", "", "| contrast | Δ pp | 95% CI | p | p Holm | class |", "|---|---|---|---|---|---|"]
    for k, v in A["secondary"].items():
        if v["n_pairs"]:
            L.append(f"| {v['contrast']}{' †' if v.get('cross_stage') else ''} | {v['delta_pp']:+.2f} | "
                     f"{fmt_ci(v['ci95_pp'])} | {v['p_mcnemar']:.3g} | {v['p_holm']:.3g} | {v['classification']} |")
    aa = A.get("aa_check") or {}
    if aa.get("n_pairs"):
        L += ["", "## A/A check: P0r vs P0 (identical prompts, stages M2 vs M1)", "",
              f"Δ = {aa['delta_pp']:+.2f} pp, 95% CI {fmt_ci(aa['ci95_pp'])}, McNemar p = {aa['p_mcnemar']:.3g}; "
              f"discordant pairs {aa['n10'] + aa['n01']} of {aa['n_pairs']} "
              f"({100 * aa['discordance_rate']:.1f}%); per model {aa['per_model_discordance']}."]
    L += ["", "## Exploratory (BH-FDR)", "", "| contrast | models | Δ pp | 95% CI | p | q (BH) | class |", "|---|---|---|---|---|---|---|"]
    for k, v in A["exploratory"].items():
        L.append(f"| {v['contrast']}{' †' if v.get('cross_stage') else ''} | {','.join(v['models'])} | {v['delta_pp']:+.2f} | {fmt_ci(v['ci95_pp'])} | "
                 f"{v['p_mcnemar']:.3g} | {v['p_bh']:.3g} | {v['classification']} |")
    L += ["", "† cross-stage contrast (conditions collected in different stages; see the A/A check)."]
    (ROOT / "results" / "processed" / f"summary_{plan}.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
