#!/usr/bin/env python3
"""Post hoc and sensitivity analyses requested by the peer reviewers.

    python scripts/revision_analyses.py

None of these analyses was preregistered. They were specified after the four reviews in
research/peer_review/ had been received, i.e. after the results were known, and the paper
labels every one of them post hoc. They reuse the preregistered estimators in
analyze_results.py (pooled equal-model-weight accuracy difference, exact McNemar test,
question-cluster bootstrap) unless stated otherwise.

Inputs:  results/processed/graded_main.csv, results/raw/m1.jsonl, results/raw/m2.jsonl
Outputs: results/processed/revision_analyses.json
"""
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import analyze_results as AR  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
SEED = 20261208  # distinct from the preregistered analysis seed
MODELS = AR.MODELS
MARGIN = AR.MARGIN
CONDS = ["P0", "P1", "P10", "P0r", "P8", "P9"]
Z80 = stats.norm.ppf(0.975) + stats.norm.ppf(0.8)


def wide(df):
    """One row per (model, question) with every condition's outcome columns."""
    d = df[df.completed == 1]
    cols = ["correct", "parse_ok", "thinking_tokens", "output_tokens", "input_tokens",
            "cache_creation_input_tokens", "cache_read_input_tokens", "visible_text_chars",
            "latency_ms", "n_api_responses", "window", "cli_version"]
    w = d.pivot_table(index=["requested_model", "question_id"], columns="condition",
                      values=[c for c in cols if c in d], aggfunc="first")
    w.columns = [f"{a}_{b}" for a, b in w.columns]
    w = w.reset_index().rename(columns={"requested_model": "model"})
    meta = d.drop_duplicates("question_id").set_index("question_id")[["category", "level"]]
    return w.join(meta, on="question_id")


def linear_contrast(W, weights, rng, mask=None, model_weighted=True, B=AR.B):
    """Estimate and question-cluster bootstrap of a linear contrast of accuracies,
    sum_c w_c * acc_c, in percentage points. model_weighted=True averages the per-model
    contrasts with equal weights (the preregistered pooling); False weights every
    (model, question) pair equally (used for subsets that are unbalanced across models)."""
    W = W if mask is None else W[mask]
    val = sum(w * W[f"correct_{c}"].astype(float) for c, w in weights.items()).values
    qids = np.array(sorted(W.question_id.unique()))
    qpos = {q: i for i, q in enumerate(qids)}
    qi = W.question_id.map(qpos).values
    BW = rng.multinomial(len(qids), np.full(len(qids), 1 / len(qids)), size=B).astype(float)
    if model_weighted:
        est, boots = [], []
        for m in MODELS:
            mm = (W.model == m).values
            if not mm.any():
                continue
            s = np.bincount(qi[mm], weights=val[mm], minlength=len(qids))
            n = np.bincount(qi[mm], minlength=len(qids)).astype(float)
            est.append(val[mm].mean())
            with np.errstate(invalid="ignore", divide="ignore"):
                boots.append((BW @ s) / (BW @ n))
        est = 100 * float(np.mean(est))
        boots = 100 * np.nanmean(np.vstack(boots), axis=0)
    else:
        s = np.bincount(qi, weights=val, minlength=len(qids))
        n = np.bincount(qi, minlength=len(qids)).astype(float)
        est = 100 * float(val.mean())
        with np.errstate(invalid="ignore", divide="ignore"):
            boots = 100 * (BW @ s) / (BW @ n)
    return est, boots


def summarise(est, boots):
    se = float(np.nanstd(boots, ddof=1))
    ci90 = [float(np.nanpercentile(boots, 5)), float(np.nanpercentile(boots, 95))]
    ci95 = [float(np.nanpercentile(boots, 2.5)), float(np.nanpercentile(boots, 97.5))]
    equiv = ci90[0] > -MARGIN and ci90[1] < MARGIN
    p_norm = float(2 * stats.norm.sf(abs(est) / se)) if se > 0 else float("nan")
    if ci95[0] > 0 or ci95[1] < 0:
        cls = "significant " + ("improvement" if est > 0 else "degradation")
    elif equiv:
        cls = "practical equivalence"
    else:
        cls = "inconclusive"
    return {"estimate_pp": est, "se_pp": se, "ci90_pp": ci90, "ci95_pp": ci95,
            "p_normal_approx": p_norm, "equivalent_within_margin": bool(equiv),
            "classification": cls}


def paired_summary(W, a, b, rng, mask=None, model_weighted=False):
    """Accuracy contrast a - b on a subset of pairs: counts, exact McNemar, bootstrap CIs, RER."""
    S = W if mask is None else W[mask]
    ya, yb = S[f"correct_{a}"].astype(int), S[f"correct_{b}"].astype(int)
    n10, n01 = int(((ya == 1) & (yb == 0)).sum()), int(((ya == 0) & (yb == 1)).sum())
    est, boots = linear_contrast(W, {a: 1, b: -1}, rng, mask=mask, model_weighted=model_weighted)
    out = {"n_pairs": int(len(S)), "n_questions": int(S.question_id.nunique()),
           "pairs_per_model": {m: int((S.model == m).sum()) for m in MODELS},
           "acc_a": 100 * float(ya.mean()), "acc_b": 100 * float(yb.mean()),
           "n10": n10, "n01": n01, "p_mcnemar": AR.mcnemar_exact(n10, n01)}
    out.update(summarise(est, boots))
    # significance follows the preregistered exact McNemar test, as in analyze_results.classify
    if out["p_mcnemar"] < 0.05:
        out["classification"] = "significant " + ("improvement" if est > 0 else "degradation")
    elif out["equivalent_within_margin"]:
        out["classification"] = "practical equivalence"
    else:
        out["classification"] = "inconclusive"
    err_a, err_b = 1 - ya.mean(), 1 - yb.mean()
    out["relative_error_reduction"] = float((err_b - err_a) / err_b) if err_b > 0 else None
    return out, boots


def tost_p(est, se):
    return float(max(stats.norm.sf((MARGIN - est) / se), stats.norm.sf((est + MARGIN) / se)))


def token_stats(W, a, b, models=MODELS):
    """Robust paired statistics of thinking, non-thinking output, total tokens and visible text."""
    out = {}
    for scope in models + ["pooled"]:
        S = W if scope == "pooled" else W[W.model == scope]
        ta, tb = S[f"thinking_tokens_{a}"].astype(float), S[f"thinking_tokens_{b}"].astype(float)
        oa = S[f"output_tokens_{a}"].astype(float) - ta
        ob = S[f"output_tokens_{b}"].astype(float) - tb

        def total(c):
            return sum(S[f"{k}_{c}"].astype(float) for k in (
                "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens",
                "output_tokens"))
        tot_a, tot_b = total(a), total(b)
        va, vb = S[f"visible_text_chars_{a}"].astype(float), S[f"visible_text_chars_{b}"].astype(float)
        lr = np.log((ta + 1) / (tb + 1))
        rec = {
            "n": int(len(S)),
            "thinking_mean_a": float(ta.mean()), "thinking_mean_b": float(tb.mean()),
            "thinking_ratio_of_means": float(ta.mean() / tb.mean()),
            "thinking_median_a": float(ta.median()), "thinking_median_b": float(tb.median()),
            "thinking_median_pair_ratio": float(np.exp(np.median(lr))),
            "thinking_geomean_pair_ratio": float(np.exp(np.mean(lr))),
            "thinking_share_pairs_higher": float((ta > tb).mean()),
            "thinking_wilcoxon_p": float(stats.wilcoxon(ta, tb).pvalue),
            "nonthinking_output_mean_a": float(oa.mean()), "nonthinking_output_mean_b": float(ob.mean()),
            "nonthinking_output_median_a": float(oa.median()), "nonthinking_output_median_b": float(ob.median()),
            "nonthinking_output_wilcoxon_p": float(stats.wilcoxon(oa, ob).pvalue),
            "total_tokens_mean_a": float(tot_a.mean()), "total_tokens_mean_b": float(tot_b.mean()),
            "total_tokens_rel_change": float(tot_a.mean() / tot_b.mean() - 1),
            "visible_chars_mean_a": float(va.mean()), "visible_chars_mean_b": float(vb.mean()),
            "visible_share_a": float((va > 0).mean()), "visible_share_b": float((vb > 0).mean()),
        }
        try:
            rec["visible_chars_wilcoxon_p"] = float(stats.wilcoxon(va, vb).pvalue)
        except ValueError:
            rec["visible_chars_wilcoxon_p"] = None
        out[scope] = rec
    # equal-weight mean of per-model relative changes in mean thinking
    out["equal_weight_mean_rel_change"] = float(np.mean(
        [out[m]["thinking_ratio_of_means"] - 1 for m in models]))
    return out


def main():
    df = pd.read_csv(ROOT / "results" / "processed" / "graded_main.csv")
    df = AR.add_collection_window(df)
    W = wide(df)
    assert len(W) == 720 and W[[f"correct_{c}" for c in CONDS]].notna().all().all()
    rng = np.random.default_rng(SEED)
    R = {"seed": SEED, "bootstrap_B": AR.B, "margin_pp": MARGIN,
         "note": "post hoc analyses requested in peer review; not preregistered"}

    # ------------------------------------------------ 1. MDE (protocol 7.6 requires it)
    mde = {}
    for scope in ["pooled"] + MODELS:
        ms = MODELS if scope == "pooled" else [scope]
        est, boots = linear_contrast(W[W.model.isin(ms)], {"P1": 1, "P0": -1}, rng)
        se = float(np.std(boots, ddof=1))
        mde[scope] = {"se_pp": se, "mde80_pp": Z80 * se,
                      "baseline_error_pct": 100 * float(1 - W[W.model.isin(ms)].correct_P0.mean())}
    # probability of declaring equivalence if the true effect is 0 (normal approximation)
    se = mde["pooled"]["se_pp"]
    z = stats.norm.ppf(0.95)
    mde["pooled"]["power_equivalence_at_true_0"] = float(max(0.0, 2 * stats.norm.cdf(MARGIN / se - z) - 1))
    R["mde"] = mde

    # ------------------------------------------------ 2. TOST p-values with Holm
    tost = {}
    for key, (a, b) in {"H1": ("P1", "P0"), "H2": ("P1", "P10"), "H3a": ("P8", "P0r"),
                        "H3b": ("P8", "P1"), "H4": ("P9", "P0r")}.items():
        est, boots = linear_contrast(W, {a: 1, b: -1}, rng)
        se = float(np.std(boots, ddof=1))
        tost[key] = {"contrast": f"{a} vs {b}", "estimate_pp": est, "se_pp": se,
                     "p_tost": tost_p(est, se)}
    adj = AR.holm({k: v["p_tost"] for k, v in tost.items() if k != "H1"})
    for k, v in adj.items():
        tost[k]["p_tost_holm"] = v
    R["tost"] = tost

    # ------------------------------------------------ 3. drift-corrected cross-stage contrasts
    drift = {}
    for key, w in {
        "AA_P0r_minus_P0": {"P0r": 1, "P0": -1},
        "H3b_raw_P8_minus_P1": {"P8": 1, "P1": -1},
        "H3b_drift_corrected": {"P8": 1, "P0r": -1, "P1": -1, "P0": 1},
        "P9vsP1_raw": {"P9": 1, "P1": -1},
        "P9vsP1_drift_corrected": {"P9": 1, "P0r": -1, "P1": -1, "P0": 1},
        "P10vsP0r_raw": {"P10": 1, "P0r": -1},
        "P10vsP0r_drift_corrected": {"P10": 1, "P0": -1},
    }.items():
        est, boots = linear_contrast(W, w, rng)
        drift[key] = {"weights": w, **summarise(est, boots)}
    R["drift_corrected"] = drift

    # ------------------------------------------------ 4. same-window versions and H4 baselines
    same = {}
    for key, (a, b) in {"H1": ("P1", "P0"), "H2": ("P1", "P10"), "H3a": ("P8", "P0r"),
                        "H4": ("P9", "P0r")}.items():  # A/A is cross-stage by design
        m = (W[f"window_{a}"] == W[f"window_{b}"]).values
        r, _ = paired_summary(W, a, b, rng, mask=m, model_weighted=True)
        same[key] = r
    R["same_window"] = same
    h4 = {}
    for key, w in {"vs_P0r (preregistered under A1)": {"P9": 1, "P0r": -1},
                   "vs_P0 (M1 baseline)": {"P9": 1, "P0": -1},
                   "vs_mean_P0_P0r": {"P9": 1, "P0": -0.5, "P0r": -0.5}}.items():
        est, boots = linear_contrast(W, w, rng)
        h4[key] = summarise(est, boots)
    R["H4_baseline_choice"] = h4
    # same harness version (CLI version and conversation context identical within a pair)
    samev = {}
    for key, (a, b) in {"H1": ("P1", "P0"), "H2": ("P1", "P10"), "H3a": ("P8", "P0r"),
                        "H4": ("P9", "P0r"), "AA": ("P0r", "P0"), "H3b": ("P8", "P1"),
                        "P9_vs_P1": ("P9", "P1"), "P10_vs_P0r": ("P10", "P0r")}.items():
        m = (W[f"cli_version_{a}"] == W[f"cli_version_{b}"]).values
        r, _ = paired_summary(W, a, b, rng, mask=m)
        samev[key] = {k: r[k] for k in ("n_pairs", "pairs_per_model", "acc_a", "acc_b", "n10", "n01",
                                        "p_mcnemar", "estimate_pp", "ci95_pp", "ci90_pp")}
    R["same_harness_version"] = samev

    # ------------------------------------------------ 5. informative subset, selected on M2 only
    hard_m2 = ~(W.correct_P0r.astype(bool) & W.correct_P8.astype(bool) & W.correct_P9.astype(bool))
    hard_alt = ~(W.correct_P10.astype(bool) & W.correct_P0r.astype(bool))
    sub = {"definition_M2": "a (model, question) pair is error-prone if any of P0r, P8, P9 "
                            "(stage M2, independent of the M1 draws) was wrong",
           "definition_alt": "error-prone if P10 or P0r was wrong (H1 only)"}
    for name, mask in {"error_prone_M2": hard_m2.values, "easy_M2": ~hard_m2.values}.items():
        sub[name] = {}
        for key, (a, b) in {"H1": ("P1", "P0"), "H2": ("P1", "P10"),
                            "placebo_P10_vs_P0": ("P10", "P0")}.items():
            sub[name][key], _ = paired_summary(W, a, b, rng, mask=mask)
    sub["error_prone_alt"] = {"H1": paired_summary(W, "P1", "P0", rng, mask=hard_alt.values)[0],
                              "easy_alt_H1": paired_summary(W, "P1", "P0", rng, mask=~hard_alt.values)[0]}
    # interaction: Delta(error-prone) - Delta(easy), joint question-cluster bootstrap
    inter = {}
    for key, (a, b) in {"H1": ("P1", "P0"), "H2": ("P1", "P10"),
                        "placebo_P10_vs_P0": ("P10", "P0")}.items():
        # pair-weighted Delta on each subset; both resampled with the same question weights
        val = (W[f"correct_{a}"].astype(float) - W[f"correct_{b}"].astype(float)).values
        qids = np.array(sorted(W.question_id.unique()))
        qi = W.question_id.map({q: i for i, q in enumerate(qids)}).values
        BW = np.random.default_rng(SEED + 2).multinomial(
            len(qids), np.full(len(qids), 1 / len(qids)), size=AR.B).astype(float)
        hm = hard_m2.values
        e1, e0 = 100 * float(val[hm].mean()), 100 * float(val[~hm].mean())
        s1 = np.bincount(qi[hm], weights=val[hm], minlength=len(qids))
        n1 = np.bincount(qi[hm], minlength=len(qids)).astype(float)
        s0 = np.bincount(qi[~hm], weights=val[~hm], minlength=len(qids))
        n0 = np.bincount(qi[~hm], minlength=len(qids)).astype(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            d = 100 * ((BW @ s1) / (BW @ n1) - (BW @ s0) / (BW @ n0))
        inter[key] = {"difference_pp": e1 - e0, **{k: v for k, v in summarise(e1 - e0, d).items()
                                                    if k in ("se_pp", "ci95_pp", "p_normal_approx")}}
    sub["interaction_error_prone_vs_easy"] = inter
    # relative error reduction on the error-prone subset, with cluster bootstrap CI
    S = W[hard_m2.values]
    qids = np.array(sorted(S.question_id.unique()))
    qi = S.question_id.map({q: i for i, q in enumerate(qids)}).values
    BW = np.random.default_rng(SEED + 3).multinomial(
        len(qids), np.full(len(qids), 1 / len(qids)), size=AR.B).astype(float)
    ea = np.bincount(qi, weights=1 - S.correct_P1.astype(float).values, minlength=len(qids))
    eb = np.bincount(qi, weights=1 - S.correct_P0.astype(float).values, minlength=len(qids))
    with np.errstate(invalid="ignore", divide="ignore"):
        rer = 1 - (BW @ ea) / (BW @ eb)
    sub["error_prone_M2"]["H1"]["rer_ci95"] = [float(np.nanpercentile(rer, 2.5)),
                                               float(np.nanpercentile(rer, 97.5))]
    R["informative_subset"] = sub

    # ------------------------------------------------ 6. token and length outcomes (robust)
    tok = {}
    for a, b in [("P1", "P0"), ("P1", "P10"), ("P10", "P0"), ("P8", "P0r"), ("P9", "P0r"),
                 ("P0r", "P0")]:
        tok[f"{a}_vs_{b}"] = token_stats(W, a, b)
    R["tokens"] = tok
    # thinking within discordant H1 pairs
    fixed = W[(W.correct_P1 == 1) & (W.correct_P0 == 0)]
    broken = W[(W.correct_P1 == 0) & (W.correct_P0 == 1)]
    R["thinking_in_discordant_H1_pairs"] = {
        name: {"n": int(len(s)),
               "mean_diff": float((s.thinking_tokens_P1 - s.thinking_tokens_P0).mean()),
               "median_diff": float((s.thinking_tokens_P1 - s.thinking_tokens_P0).median())}
        for name, s in {"fixed_by_P1": fixed, "broken_by_P1": broken}.items()}

    # ------------------------------------------------ 7. within- vs cross-stage discordance
    disc = {}
    for a, b in [("P1", "P0"), ("P10", "P0"), ("P1", "P10"), ("P8", "P0r"), ("P9", "P0r"),
                 ("P8", "P9"), ("P0r", "P0"), ("P8", "P1")]:
        disc[f"{a}_vs_{b}"] = float((W[f"correct_{a}"] != W[f"correct_{b}"]).mean())
    R["discordance"] = disc

    # ------------------------------------------------ 8. error taxonomy (all conditions)
    d = df[df.completed == 1].copy()
    d["etype"] = "correct"
    wrong = d.correct == 0
    d.loc[wrong & ~d.parse_ok.astype(bool), "etype"] = "no parseable answer"

    def off_by_one(r):
        try:
            return abs(int(str(r.parsed_answer)) - int(str(r.ground_truth))) == 1
        except (TypeError, ValueError):
            return False
    rest = wrong & d.parse_ok.astype(bool)
    d.loc[rest, "etype"] = np.where(d[rest].apply(off_by_one, axis=1), "off by one",
                                    "other wrong answer")
    tax = (d[d.etype != "correct"].groupby(["category", "etype"]).size()
           .unstack(fill_value=0))
    R["error_taxonomy_all_conditions"] = {
        cat: {k: int(v) for k, v in row.items()} for cat, row in tax.iterrows()}
    R["error_taxonomy_by_condition"] = {
        c: {k: int(v) for k, v in s.items()}
        for c, s in d[d.etype != "correct"].groupby("condition").etype.value_counts().unstack(
            fill_value=0).iterrows()}
    R["errors_by_category_level_P0"] = {
        f"{c}|L{l}": int(n) for (c, l), n in
        d[(d.condition == "P0") & (d.correct == 0)].groupby(["category", "level"]).size().items()}
    # probability-family parse failures: does the submission contain the gold answer?
    pf = d[(d.parse_ok == False) & (d.category == "probability")]  # noqa: E712
    R["probability_parse_failures"] = [
        {"question_id": r.question_id, "model": r.requested_model, "condition": r.condition,
         "submitted": str(r.submitted_answer)[:120], "gold": str(r.ground_truth),
         "contains_gold": str(r.ground_truth) in str(r.submitted_answer)}
        for r in pf.itertuples()]

    # ------------------------------------------------ 9. environment by collection window
    raw = {}
    for plan in ("m1", "m2"):
        for l in open(ROOT / "results" / "raw" / f"{plan}.jsonl"):
            r = json.loads(l)
            raw[r["job_id"]] = r
    d["cli_version"] = d.job_id.map(lambda j: ",".join(raw[j].get("cli_versions") or []))
    d["iteration_types"] = d.job_id.map(lambda j: ",".join(raw[j].get("usage_iteration_types") or []))
    d["n_tools"] = d.job_id.map(lambda j: raw[j].get("n_tools"))
    env = []
    for win, g in d.groupby("window"):
        t = pd.to_datetime(g.started_at, utc=True)
        env.append({
            "window": win, "n": int(len(g)), "first_start": str(t.min())[:16],
            "last_start": str(t.max())[:16], "conditions": sorted(g.condition.unique()),
            "cli_versions": sorted(g.cli_version.unique()),
            "tools_hashes": sorted({int(x) for x in g.tools_hash.dropna()}),
            "n_tools": sorted({int(x) for x in g.n_tools.dropna()}),
            "n_with_tool_snapshot": int(g.tools_hash.notna().sum()),
            "system_hashes": {m: sorted({int(x) for x in s.system_hash.dropna()})
                              for m, s in g.groupby("requested_model")},
            "share_two_api_responses": float((g.n_api_responses >= 2).mean()),
            "share_visible_text": float((g.visible_text_chars > 0).mean()),
            "relayed_user_request": sorted(g.relayed_user_request.fillna("(none)").unique()),
            "iteration_types": sorted(g.iteration_types.unique())})
    R["environment_by_window"] = env
    d["day"] = d.started_at.str[:10]
    R["structured_output_enforcement"] = {
        "by_day": {day: {"n": int(len(g)), "n_two_or_more_api_responses": int((g.n_api_responses >= 2).sum())}
                   for day, g in d.groupby("day")},
        "by_condition": {c: {"n": int(len(g)), "n_two_or_more_api_responses": int((g.n_api_responses >= 2).sum())}
                         for c, g in d.groupby("condition")},
        "by_model_day": {f"{m}|{day}": float((g.n_api_responses >= 2).mean())
                         for (m, day), g in d.groupby(["requested_model", "day"])},
    }
    dd = R["structured_output_enforcement"]["by_day"]
    days = sorted(dd)
    if len(days) >= 2:
        a, b = dd[days[0]], dd[days[1]]
        R["structured_output_enforcement"]["fisher_p_day1_vs_day2"] = float(stats.fisher_exact(
            [[a["n_two_or_more_api_responses"], a["n"] - a["n_two_or_more_api_responses"]],
             [b["n_two_or_more_api_responses"], b["n"] - b["n_two_or_more_api_responses"]]]).pvalue)
    e0 = (W.n_api_responses_P0 >= 2).astype(int)
    e0r = (W.n_api_responses_P0r >= 2).astype(int)
    R["structured_output_enforcement"]["P0_vs_P0r_paired"] = {
        "P0": int(e0.sum()), "P0r": int(e0r.sum()),
        "mcnemar_p": AR.mcnemar_exact(int(((e0 == 1) & (e0r == 0)).sum()),
                                      int(((e0 == 0) & (e0r == 1)).sum()))}

    # ------------------------------------------------ 10. retried jobs and launch spacing
    retried = []
    for j, r in raw.items():
        if (r.get("n_model_attempts") or 0) >= 2:
            retried.append({"job_id": j, "model": r["requested_model"], "condition": r["condition"],
                            "question_id": r["question_id"],
                            "attempts_api_responses": [a["n_api_responses"] for a in r["attempts"]],
                            "harness_errors": r.get("harness_errors")})
    R["jobs_with_two_model_reaching_attempts"] = retried
    t = pd.to_datetime(d.started_at, utc=True)
    d["t"] = t
    gaps = []
    for (m, q, plan), g in d.groupby(["requested_model", "question_id", "plan"]):
        if len(g) == 3:
            gaps.append((g.t.max() - g.t.min()).total_seconds())
    R["start_spread_within_question_stage_s"] = {"median": float(np.median(gaps)),
                                                  "p90": float(np.percentile(gaps, 90)),
                                                  "n": len(gaps)}

    out = ROOT / "results" / "processed" / "revision_analyses.json"
    out.write_text(json.dumps(R, indent=2, default=str))
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
