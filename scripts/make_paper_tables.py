#!/usr/bin/env python3
"""Write LaTeX tables and macros for the paper from results/processed/analysis_main.json
and graded_main.csv, so that no number in the manuscript is transcribed by hand.

    python scripts/make_paper_tables.py
"""
import json
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
GEN = ROOT / "paper" / "generated"
A = json.loads((ROOT / "results" / "processed" / "analysis_main.json").read_text())
df = pd.read_csv(ROOT / "results" / "processed" / "graded_main.csv")
MODEL_TEX = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus"}
CLASS_TEX = {"significant improvement": "improvement", "significant degradation": "degradation",
             "practical equivalence": "equivalent", "inconclusive": "inconclusive"}


def cls(c):
    if not c:
        return "--"
    base = CLASS_TEX.get(c.split(" (")[0], c)
    return base + (", within $\\pm$3\\,pp" if "also within" in c else "")


def ci(c, d=1):
    return f"[{c[0]:+.{d}f}, {c[1]:+.{d}f}]"


def p_fmt(p):
    if p is None:
        return "--"
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def cond_key(c):
    return (int(c[1:].rstrip("r")), c.endswith("r"))


def write(name, text):
    GEN.mkdir(parents=True, exist_ok=True)
    (GEN / f"{name}.tex").write_text(text)


def macros():
    h = A["H1"]
    m = {
        "MNME": f"{h['delta_pp']:+.1f}", "MNMEciLo": f"{h['ci95_pp'][0]:+.1f}",
        "MNMEciHi": f"{h['ci95_pp'][1]:+.1f}", "MNMEninetyLo": f"{h['ci90_pp'][0]:+.1f}",
        "MNMEninetyHi": f"{h['ci90_pp'][1]:+.1f}", "MNMEp": p_fmt(h["p_mcnemar"]),
        "MNMEnten": str(h["n10"]), "MNMEnzeroone": str(h["n01"]), "MNMEpairs": str(h["n_pairs"]),
        "MNMErer": f"{100 * h['relative_error_reduction']:+.1f}",
        "MNMErerLo": f"{100 * h['rer_ci95'][0]:+.1f}", "MNMErerHi": f"{100 * h['rer_ci95'][1]:+.1f}",
        "MNMEclass": cls(h["classification"]),
        "MNMEmde": f"{h['mde_pp_bootstrap']:.1f}",
        "MNMEaccPzero": f"{h['acc_reference']:.1f}", "MNMEaccPone": f"{h['acc_treatment']:.1f}",
        "Ncompleted": f"{A['completion']['completed']:,}".replace(",", "{,}"),
        "Nfailed": str(A["completion"]["failed"]),
        "Ntoolinv": str(A["completion"]["tool_call_invocations"]),
        "Nparsefail": str(A["completion"]["parse_failures"]),
    }
    het = h.get("heterogeneity_H5") or {}
    if het:
        m["HfiveChi"] = f"{het.get('Q', float('nan')):.2f}"
        m["HfiveP"] = p_fmt(het.get("p"))
    for mod, v in h["per_model"].items():
        T = MODEL_TEX[mod]
        m[f"MNME{T}"] = f"{v['delta_pp']:+.1f}"
        m[f"MNME{T}ciLo"] = f"{v['ci95_pp'][0]:+.1f}"
        m[f"MNME{T}ciHi"] = f"{v['ci95_pp'][1]:+.1f}"
        m[f"MNME{T}p"] = p_fmt(v["p_mcnemar"])
        m[f"AccPzero{T}"] = f"{v['acc_reference']:.1f}"
        m[f"AccPone{T}"] = f"{v['acc_treatment']:.1f}"
    for k, v in A["secondary"].items():
        if v.get("n_pairs"):
            # LaTeX command names cannot contain digits: H2 -> SecTwo, H3a -> SecThreea, ...
            K = "Sec" + {"H2": "Two", "H3a": "Threea", "H3b": "Threeb", "H4": "Four"}.get(k, k.replace("H", ""))
            m[f"{K}delta"] = f"{v['delta_pp']:+.1f}"
            m[f"{K}ciLo"] = f"{v['ci95_pp'][0]:+.1f}"
            m[f"{K}ciHi"] = f"{v['ci95_pp'][1]:+.1f}"
            m[f"{K}p"] = p_fmt(v["p_mcnemar"])
            m[f"{K}pholm"] = p_fmt(v.get("p_holm"))
            m[f"{K}class"] = cls(v.get("classification"))
    aa = A.get("aa_check") or {}
    if aa.get("n_pairs"):
        m["AAdelta"] = f"{aa['delta_pp']:+.1f}"
        m["AAciLo"] = f"{aa['ci95_pp'][0]:+.1f}"
        m["AAciHi"] = f"{aa['ci95_pp'][1]:+.1f}"
        m["AAp"] = p_fmt(aa["p_mcnemar"])
        m["AAdisc"] = f"{100 * aa['discordance_rate']:.1f}"
    so = h.get("secondary_outcomes", {}).get("thinking_tokens")
    if so:
        m["ThinkDiff"] = f"{so['mean_diff']:+.0f}"
        m["ThinkDiffLo"] = f"{so['ci95_mean_diff'][0]:+.0f}"
        m["ThinkDiffHi"] = f"{so['ci95_mean_diff'][1]:+.0f}"
    # Mechanism outcomes, sensitivity analyses and the discordance rate quoted in the text.
    for key, tag in [("thinking_tokens", "Think"), ("output_tokens", "Out"), ("latency_ms", "Lat")]:
        so = h.get("secondary_outcomes", {}).get(key)
        if so and so.get("mean_reference"):
            scale = 1000.0 if key == "latency_ms" else 1.0
            fmt = "{:+.1f}" if key == "latency_ms" else "{:+.0f}"
            m[f"{tag}DiffH"] = fmt.format(so["mean_diff"] / scale)
            m[f"{tag}DiffHLo"] = fmt.format(so["ci95_mean_diff"][0] / scale)
            m[f"{tag}DiffHHi"] = fmt.format(so["ci95_mean_diff"][1] / scale)
            m[f"{tag}RelH"] = f"{100 * so['mean_diff'] / so['mean_reference']:+.0f}"
            m[f"{tag}RelHabs"] = f"{abs(100 * so['mean_diff'] / so['mean_reference']):.0f}"
            m[f"{tag}Wp"] = p_fmt(so["wilcoxon_p"])
            m[f"{tag}MeanPzero"] = f"{so['mean_reference'] / scale:,.0f}".replace(",", "{,}")
    h2 = A.get("secondary", {}).get("H2", {})
    so2 = h2.get("secondary_outcomes", {}).get("thinking_tokens")
    if so2:
        m["ThinkDiffPlacebo"] = f"{so2['mean_diff']:+.0f}"
        m["ThinkDiffPlaceboWp"] = p_fmt(so2["wilcoxon_p"])
    m["MNMEdisc"] = f"{100 * h['discordance_rate']:.1f}"
    m["ErrPzero"] = f"{100 - h['acc_reference']:.1f}"
    m["MNMEgeeOR"] = f"{np.exp(h['gee']['log_odds_treat']):.2f}"
    m["MNMEgeeP"] = p_fmt(h["gee"]["p"])
    m["MNMEor"] = f"{h['paired_odds_ratio']:.2f}"
    m["MNMEorLo"] = f"{h['paired_odds_ratio_ci95'][0]:.2f}"
    m["MNMEorHi"] = f"{h['paired_odds_ratio_ci95'][1]:.2f}"
    for key, tag in [("sensitivity_same_window", "SW"), ("sensitivity_exclude_parse_fail", "XP"),
                     ("sensitivity_exclude_tool_pairs", "XT")]:
        sv = h.get(key)
        if sv:
            m[f"MNME{tag}pairs"] = str(sv["n_pairs"])
            m[f"MNME{tag}"] = f"{sv['delta_pp']:+.1f}"
            m[f"MNME{tag}ciLo"] = f"{sv['ci95_pp'][0]:+.1f}"
            m[f"MNME{tag}ciHi"] = f"{sv['ci95_pp'][1]:+.1f}"
            m[f"MNME{tag}p"] = p_fmt(sv["p_mcnemar"])
    for hk in ["H3a", "H4"]:
        sv = A.get("secondary_sensitivity_vs_M1_P0", {}).get(hk)
        if sv:
            t = "Three" if hk == "H3a" else "Four"
            m[f"Sens{t}delta"] = f"{sv['delta_pp']:+.1f}"
            m[f"Sens{t}ciLo"] = f"{sv['ci95_pp'][0]:+.1f}"
            m[f"Sens{t}ciHi"] = f"{sv['ci95_pp'][1]:+.1f}"
            m[f"Sens{t}p"] = p_fmt(sv["p_mcnemar"])
    for hk, t in [("H2", "Two"), ("H3a", "Threea"), ("H3b", "Threeb"), ("H4", "Four")]:
        hh = A.get("secondary", {}).get(hk)
        if hh:
            m[f"Sec{t}ninetyLo"] = f"{hh['ci90_pp'][0]:+.1f}"
            m[f"Sec{t}ninetyHi"] = f"{hh['ci90_pp'][1]:+.1f}"
    lines = []
    for k, v in m.items():
        lines.append(f"\\newcommand{{\\{k}}}{{{v}}}")
    write("macros", "\n".join(lines) + "\n")


def accuracy_table():
    done = df[df.completed == 1]
    conds = sorted(done.condition.unique(), key=cond_key)
    L = ["\\begin{tabular}{l" + "r" * len(conds) + "}", "\\toprule",
         "Model & " + " & ".join(conds) + " \\\\", "\\midrule"]
    for mod in ["haiku", "sonnet", "opus"]:
        cells = []
        for c in conds:
            s = done[(done.requested_model == mod) & (done.condition == c)]
            cells.append(f"{100 * s.correct.mean():.1f}" if len(s) else "--")
        L.append(f"{MODEL_TEX[mod]} & " + " & ".join(cells) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    write("accuracy_table", "\n".join(L) + "\n")


def contrast_rows(items, padj_key):
    L = []
    for v in items:
        cs = "$^\\dagger$" if v.get("cross_stage") else ""
        models = "All" if len(v["models"]) == 3 else ", ".join(MODEL_TEX[m] for m in v["models"])
        L.append(f"{v['treatment']} vs.\\ {v['reference']}{cs} & {models} & {v['n_pairs']} & "
                 f"{v['delta_pp']:+.1f} & {ci(v['ci95_pp'])} & {v['n10']}/{v['n01']} & "
                 f"{p_fmt(v['p_mcnemar'])} & {p_fmt(v.get(padj_key))} & "
                 f"{cls(v.get('classification'))} \\\\")
    return L


def hypothesis_table():
    head = ["\\begin{tabular}{lllrrlrrl}", "\\toprule",
            "Contrast & Models & Pairs & $\\Delta$ (pp) & 95\\% CI & $n_{10}/n_{01}$ & $p$ & $p_{\\text{adj}}$ & Result \\\\",
            "\\midrule"]
    h = dict(A["H1"])
    h["p_holm_dummy"] = None
    L = head + ["\\multicolumn{9}{l}{\\emph{Primary (H1)}} \\\\"] + contrast_rows([h], "p_holm_dummy")
    L += ["\\midrule", "\\multicolumn{9}{l}{\\emph{Secondary family (Holm)}} \\\\"]
    L += contrast_rows([v for v in A["secondary"].values() if v.get("n_pairs")], "p_holm")
    aa = A.get("aa_check") or {}
    if aa.get("n_pairs"):
        aa = dict(aa)
        L += ["\\midrule", "\\multicolumn{9}{l}{\\emph{A/A check (identical prompts)}} \\\\"]
        L += contrast_rows([aa], "none")
    L += ["\\bottomrule", "\\end{tabular}"]
    write("hypothesis_table", "\n".join(L) + "\n")
    ex = list(A.get("exploratory", {}).values())
    if ex:
        L = head[:2] + [head[2].replace("$p_{\\text{adj}}$", "$q_{\\text{BH}}$"), head[3]]
        L += contrast_rows(ex, "p_bh") + ["\\bottomrule", "\\end{tabular}"]
        write("exploratory_table", "\n".join(L) + "\n")


def per_model_table():
    h = A["H1"]
    L = ["\\begin{tabular}{lrrrrlrrr}", "\\toprule",
         "Model & Pairs & Acc.\\ P0 & Acc.\\ P1 & $\\Delta$ (pp) & 95\\% CI & $n_{10}/n_{01}$ & $p$ & $p_{\\text{Holm}}$ \\\\",
         "\\midrule"]
    for mod, v in h["per_model"].items():
        L.append(f"{MODEL_TEX[mod]} & {v['n']} & {v['acc_reference']:.1f} & {v['acc_treatment']:.1f} & "
                 f"{v['delta_pp']:+.1f} & {ci(v['ci95_pp'])} & {v['n10']}/{v['n01']} & "
                 f"{p_fmt(v['p_mcnemar'])} & {p_fmt(h['per_model_p_holm'][mod])} \\\\")
    L += ["\\midrule",
          f"Pooled & {h['n_pairs']} & {h['acc_reference']:.1f} & {h['acc_treatment']:.1f} & "
          f"{h['delta_pp']:+.1f} & {ci(h['ci95_pp'])} & {h['n10']}/{h['n01']} & {p_fmt(h['p_mcnemar'])} & -- \\\\",
          "\\bottomrule", "\\end{tabular}"]
    write("per_model_table", "\n".join(L) + "\n")


def level_table():
    done = df[(df.completed == 1) & df.condition.isin(["P0", "P1", "P10"])]
    L = ["\\begin{tabular}{l" + "rrr" * 3 + "}", "\\toprule",
         " & " + " & ".join(f"\\multicolumn{{3}}{{c}}{{{MODEL_TEX[m]}}}" for m in ["haiku", "sonnet", "opus"]) + " \\\\",
         "Level & " + " & ".join(["P0 & P1 & P10"] * 3) + " \\\\", "\\midrule"]
    for lv in sorted(done.level.unique()):
        cells = []
        for mod in ["haiku", "sonnet", "opus"]:
            for c in ["P0", "P1", "P10"]:
                s = done[(done.level == lv) & (done.requested_model == mod) & (done.condition == c)]
                cells.append(f"{100 * s.correct.mean():.0f}" if len(s) else "--")
        L.append(f"{lv} & " + " & ".join(cells) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    write("level_table", "\n".join(L) + "\n")


def integrity():
    c = A["completion"]
    done = df[df.completed == 1]
    rows = []
    for mod in ["haiku", "sonnet", "opus"]:
        s = done[done.requested_model == mod]
        if not len(s):
            continue
        rows.append(f"{MODEL_TEX[mod]} & {len(s):,} & \\texttt{{{', '.join(c['served_models'][mod])}}} & "
                    f"{', '.join(sorted(set(s.effort.dropna())))} & {int((s.n_tool_calls > 0).sum())} & "
                    f"{int((~s.parse_ok.astype(bool)).sum())} & {int(s.prompt_delivered_match.astype(bool).sum()):,} & "
                    f"{int(s.is_using_overage.astype(str).str.lower().eq('true').sum())}/"
                    f"{int(s.is_using_overage.astype(str).str.lower().isin(['true', 'false']).sum())} & "
                    f"{int(s.service_tiers.astype(str).eq('standard').sum()):,} \\\\".replace(",", "{,}"))
    L = ["\\begin{table*}[t]", "\\centering\\footnotesize\\setlength{\\tabcolsep}{3pt}",
         "\\caption{Integrity of the main-experiment invocations, read from the harness transcripts.}",
         "\\label{tab:integrity}",
         "{%", "\\begin{tabular}{lrlcrrrrr}", "\\toprule",
         "Model & Responses & Served model ID & Effort & Tool use & Parse fail & Prompt exact & Overage$^a$ & Std.\\ tier \\\\",
         "\\midrule", *rows, "\\bottomrule", "\\end{tabular}}",
         f"\\par\\smallskip\\footnotesize Invocations without a result after retries: {c['failed']}. "
         "$^a$Responses whose harness snapshot recorded \\texttt{isUsingOverage}=\\texttt{true}, out of those "
         "for which the harness wrote a snapshot at all. Std.\\ tier: responses reporting the \\texttt{standard} service tier.", "\\end{table*}"]
    write("integrity", "\n".join(L) + "\n")


# ------------------------------------------------------------------ post hoc (peer review)
RV_PATH = ROOT / "results" / "processed" / "revision_analyses.json"
RV = json.loads(RV_PATH.read_text()) if RV_PATH.exists() else None


def tex_int(n):
    return f"{int(n):,}".replace(",", "{,}")


def revision_macros():
    R = RV
    m = {}
    mde = R["mde"]
    for mod, t in MODEL_TEX.items():
        m[f"MDE{t}"] = f"{mde[mod]['mde80_pp']:.1f}"
    m["PowerEquiv"] = f"{100 * mde['pooled']['power_equivalence_at_true_0']:.0f}"
    for k, t in [("H1", "One"), ("H2", "Two"), ("H3a", "Threea"), ("H3b", "Threeb"), ("H4", "Four")]:
        m[f"Tost{t}"] = p_fmt(R["tost"][k]["p_tost"])
        if "p_tost_holm" in R["tost"][k]:
            m[f"Tost{t}Holm"] = p_fmt(R["tost"][k]["p_tost_holm"])
    d = R["drift_corrected"]
    for key, t in [("H3b_drift_corrected", "DriftThreeb"), ("P9vsP1_drift_corrected", "DriftNineOne"),
                   ("P9vsP1_raw", "RawNineOne")]:
        m[t] = f"{d[key]['estimate_pp']:+.1f}"
        m[t + "Lo"] = f"{d[key]['ci90_pp'][0]:+.1f}"
        m[t + "Hi"] = f"{d[key]['ci90_pp'][1]:+.1f}"
    sw = R["same_window"]["H4"]
    m.update({"SWFour": f"{sw['estimate_pp']:+.1f}", "SWFourLo": f"{sw['ci90_pp'][0]:+.1f}",
              "SWFourHi": f"{sw['ci90_pp'][1]:+.1f}", "SWFourp": p_fmt(sw["p_mcnemar"]),
              "SWFourpairs": str(sw["n_pairs"]), "SWFourcounts": f"{sw['n10']}/{sw['n01']}"})
    hb = R["H4_baseline_choice"]
    for key, t in [("vs_P0 (M1 baseline)", "FourVsPzero"), ("vs_mean_P0_P0r", "FourVsMean")]:
        m[t] = f"{hb[key]['estimate_pp']:+.1f}"
        m[t + "Lo"] = f"{hb[key]['ci90_pp'][0]:+.1f}"
        m[t + "Hi"] = f"{hb[key]['ci90_pp'][1]:+.1f}"
    S = R["informative_subset"]
    ep, ez, alt = S["error_prone_M2"], S["easy_M2"], S["error_prone_alt"]
    h = ep["H1"]
    m.update({"SubN": str(h["n_pairs"]), "SubQ": str(h["n_questions"]),
              "SubHaiku": str(h["pairs_per_model"]["haiku"]), "SubSonnet": str(h["pairs_per_model"]["sonnet"]),
              "SubOpus": str(h["pairs_per_model"]["opus"]),
              "SubAccPzero": f"{h['acc_b']:.1f}", "SubAccPone": f"{h['acc_a']:.1f}",
              "SubDelta": f"{h['estimate_pp']:+.1f}", "SubLo": f"{h['ci95_pp'][0]:+.1f}",
              "SubHi": f"{h['ci95_pp'][1]:+.1f}", "SubCounts": f"{h['n10']}/{h['n01']}",
              "SubP": p_fmt(h["p_mcnemar"]), "SubRer": f"{100 * h['relative_error_reduction']:.0f}",
              "SubRerLo": f"{100 * h['rer_ci95'][0]:+.0f}", "SubRerHi": f"{100 * h['rer_ci95'][1]:+.0f}",
              "SubTwoDelta": f"{ep['H2']['estimate_pp']:+.1f}", "SubTwoCounts": f"{ep['H2']['n10']}/{ep['H2']['n01']}",
              "SubTwoP": p_fmt(ep["H2"]["p_mcnemar"]),
              "SubPlacebo": f"{ep['placebo_P10_vs_P0']['estimate_pp']:+.1f}",
              "SubPlaceboCounts": f"{ep['placebo_P10_vs_P0']['n10']}/{ep['placebo_P10_vs_P0']['n01']}",
              "EasyN": str(ez["H1"]["n_pairs"]), "EasyDelta": f"{ez['H1']['estimate_pp']:+.1f}",
              "EasyCounts": f"{ez['H1']['n10']}/{ez['H1']['n01']}",
              "AltN": str(alt["H1"]["n_pairs"]), "AltDelta": f"{alt['H1']['estimate_pp']:+.1f}",
              "AltCounts": f"{alt['H1']['n10']}/{alt['H1']['n01']}", "AltP": p_fmt(alt["H1"]["p_mcnemar"])})
    it = S["interaction_error_prone_vs_easy"]
    m.update({"SubInter": f"{it['H1']['difference_pp']:+.1f}", "SubInterP": p_fmt(it["H1"]["p_normal_approx"]),
              "SubInterTwo": f"{it['H2']['difference_pp']:+.1f}", "SubInterTwoP": p_fmt(it["H2"]["p_normal_approx"]),
              "SubInterPlacebo": f"{it['placebo_P10_vs_P0']['difference_pp']:+.1f}",
              "SubInterPlaceboP": p_fmt(it["placebo_P10_vs_P0"]["p_normal_approx"])})
    T = R["tokens"]
    t10 = T["P1_vs_P0"]["pooled"]
    m.update({"ThinkMedRel": f"{100 * (t10['thinking_median_pair_ratio'] - 1):.0f}",
              "ThinkShare": f"{100 * t10['thinking_share_pairs_higher']:.0f}",
              "ThinkShareTen": f"{100 * T['P10_vs_P0']['pooled']['thinking_share_pairs_higher']:.0f}",
              "ThinkShareAA": f"{100 * T['P0r_vs_P0']['pooled']['thinking_share_pairs_higher']:.0f}",
              "NonThinkPone": f"{t10['nonthinking_output_mean_a']:.0f}",
              "NonThinkPzero": f"{t10['nonthinking_output_mean_b']:.0f}",
              "NonThinkP": p_fmt(t10["nonthinking_output_wilcoxon_p"]),
              "TotalTokensK": f"{t10['total_tokens_mean_b'] / 1000:.0f}",
              "TotalRel": f"{100 * t10['total_tokens_rel_change']:+.1f}",
              "VisShareP": f"{100 * t10['visible_share_a']:.0f}", "VisShareZ": f"{100 * t10['visible_share_b']:.0f}",
              "VisP": p_fmt(t10["visible_chars_wilcoxon_p"]),
              "ThinkEqualWeight": f"{100 * T['P1_vs_P0']['equal_weight_mean_rel_change']:.0f}"})
    for mod, t in MODEL_TEX.items():
        m[f"ThinkMed{t}"] = f"{100 * (T['P1_vs_P0'][mod]['thinking_median_pair_ratio'] - 1):.0f}"
        m[f"ThinkVsPlacebo{t}"] = f"{100 * (T['P1_vs_P10'][mod]['thinking_ratio_of_means'] - 1):.0f}"
        m[f"ThinkPlaceboRaw{t}"] = f"{100 * (T['P10_vs_P0'][mod]['thinking_ratio_of_means'] - 1):+.0f}"
    for key, t in [("P8_vs_P0r", "Eight"), ("P9_vs_P0r", "Nine")]:
        m[f"ThinkMedRel{t}"] = f"{100 * (T[key]['pooled']['thinking_median_pair_ratio'] - 1):.0f}"
        m[f"ThinkShare{t}"] = f"{100 * T[key]['pooled']['thinking_share_pairs_higher']:.0f}"
        m[f"ThinkMean{t}"] = f"{100 * (T[key]['pooled']['thinking_ratio_of_means'] - 1):.0f}"
    m["ThinkNineWp"] = p_fmt(T["P9_vs_P0r"]["pooled"]["thinking_wilcoxon_p"])
    taa = T["P0r_vs_P0"]["pooled"]
    m.update({"VisAAr": f"{100 * taa['visible_share_a']:.0f}", "VisAAz": f"{100 * taa['visible_share_b']:.0f}"})
    t9 = T["P9_vs_P0r"]["pooled"]
    m.update({"VisNineShare": f"{100 * t9['visible_share_a']:.0f}", "VisNineShareRef": f"{100 * t9['visible_share_b']:.0f}",
              "VisNineChars": f"{t9['visible_chars_mean_a']:.0f}", "VisNineCharsRef": f"{t9['visible_chars_mean_b']:.0f}",
              "NonThinkNine": f"{t9['nonthinking_output_mean_a']:.0f}", "NonThinkNineRef": f"{t9['nonthinking_output_mean_b']:.0f}"})
    dd = R["thinking_in_discordant_H1_pairs"]
    m.update({"FixedThinkMean": f"{dd['fixed_by_P1']['mean_diff']:+,.0f}".replace(",", "{,}"),
              "FixedThinkMed": f"{dd['fixed_by_P1']['median_diff']:+.0f}",
              "BrokenThinkMean": f"{dd['broken_by_P1']['mean_diff']:+,.0f}".replace(",", "{,}").replace("-", "$-$"),
              "BrokenThinkMed": f"{dd['broken_by_P1']['median_diff']:+.0f}"})
    D = R["discordance"]
    for key, t in [("P10_vs_P0", "DiscTenZero"), ("P1_vs_P10", "DiscOneTen"), ("P0r_vs_P0", "DiscAA")]:
        m[t] = f"{100 * D[key]:.1f}"
    E = R["structured_output_enforcement"]
    days = sorted(E["by_day"])
    m["EnfDayOne"] = f"{E['by_day'][days[0]]['n_two_or_more_api_responses']}/{tex_int(E['by_day'][days[0]]['n'])}"
    m["EnfDayTwo"] = f"{E['by_day'][days[1]]['n_two_or_more_api_responses']}/{tex_int(E['by_day'][days[1]]['n'])}"
    m["EnfFisherP"] = "$<$0.001" if E["fisher_p_day1_vs_day2"] < 0.001 else f"{E['fisher_p_day1_vs_day2']:.3f}"
    m["EnfPzero"] = str(E["P0_vs_P0r_paired"]["P0"])
    m["EnfPzeror"] = str(E["P0_vs_P0r_paired"]["P0r"])
    m["EnfPairedP"] = p_fmt(E["P0_vs_P0r_paired"]["mcnemar_p"])
    sv = R["same_harness_version"]
    m.update({"SVAApairs": str(sv["AA"]["n_pairs"]), "SVAAcounts": f"{sv['AA']['n10']}/{sv['AA']['n01']}",
              "SVThreebpairs": str(sv["H3b"]["n_pairs"]), "SVThreebcounts": f"{sv['H3b']['n10']}/{sv['H3b']['n01']}",
              "SVOnepairs": str(sv["H1"]["n_pairs"]), "SVOne": f"{sv['H1']['estimate_pp']:+.1f}",
              "SVOnecounts": f"{sv['H1']['n10']}/{sv['H1']['n01']}"})
    m["StartSpread"] = f"{R['start_spread_within_question_stage_s']['median']:.0f}"
    m["NretriedModel"] = str(len(R["jobs_with_two_model_reaching_attempts"]))
    write("revision_macros", "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in m.items()) + "\n")


def subset_table():
    S = RV["informative_subset"]
    names = {"H1": "P1 vs.\\ P0", "H2": "P1 vs.\\ P10", "placebo_P10_vs_P0": "P10 vs.\\ P0"}
    L = ["\\begin{tabular}{llrrrrlrr}", "\\toprule",
         "Subset & Contrast & Pairs & Acc.\\ ref. & Acc.\\ treat. & $\\Delta$ (pp) & 95\\% CI & $n_{10}/n_{01}$ & $p$ \\\\",
         "\\midrule"]
    for sub, lab in [("error_prone_M2", "Error-prone$^a$"), ("easy_M2", "Other$^a$")]:
        for k, nm in names.items():
            v = S[sub][k]
            L.append(f"{lab} & {nm} & {v['n_pairs']} & {v['acc_b']:.1f} & {v['acc_a']:.1f} & "
                     f"{v['estimate_pp']:+.1f} & {ci(v['ci95_pp'])} & {v['n10']}/{v['n01']} & {p_fmt(v['p_mcnemar'])} \\\\")
            lab = ""
        L.append("\\midrule")
    v = S["error_prone_alt"]["H1"]
    L.append(f"Error-prone$^b$ & P1 vs.\\ P0 & {v['n_pairs']} & {v['acc_b']:.1f} & {v['acc_a']:.1f} & "
             f"{v['estimate_pp']:+.1f} & {ci(v['ci95_pp'])} & {v['n10']}/{v['n01']} & {p_fmt(v['p_mcnemar'])} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    write("subset_table", "\n".join(L) + "\n")


def sensitivity_table():
    R = RV
    L = ["\\begin{tabular}{llrrlll}", "\\toprule",
         "Analysis & Contrast & Pairs & $\\Delta$ (pp) & 90\\% CI & $p$ & Result \\\\", "\\midrule",
         "\\multicolumn{7}{l}{\\emph{Same collection window only}} \\\\"]
    for k, nm in [("H1", "P1 vs.\\ P0"), ("H2", "P1 vs.\\ P10"), ("H3a", "P8 vs.\\ P0r"), ("H4", "P9 vs.\\ P0r")]:
        v = R["same_window"][k]
        L.append(f"\\quad {k} & {nm} & {v['n_pairs']} & {v['estimate_pp']:+.1f} & {ci(v['ci90_pp'])} & "
                 f"{p_fmt(v['p_mcnemar'])} & {cls(v['classification'])} \\\\")
    L += ["\\midrule", "\\multicolumn{7}{l}{\\emph{Cross-stage contrasts corrected for drift (A/A)}} \\\\"]
    for k, nm, lab in [("H3b_drift_corrected", "(P8$-$P0r)$-$(P1$-$P0)", "H3b"),
                       ("P9vsP1_drift_corrected", "(P9$-$P0r)$-$(P1$-$P0)", "P9 vs.\\ P1")]:
        v = R["drift_corrected"][k]
        L.append(f"\\quad {lab} & {nm} & 720 & {v['estimate_pp']:+.1f} & {ci(v['ci90_pp'])} & "
                 f"{p_fmt(v['p_normal_approx'])}$^c$ & {cls(v['classification'])} \\\\")
    L += ["\\midrule", "\\multicolumn{7}{l}{\\emph{H4 against each baseline}} \\\\"]
    reg = A["secondary"]["H4"]
    L.append(f"\\quad H4 & P9 vs.\\ P0r (as registered) & {reg['n_pairs']} & {reg['delta_pp']:+.1f} & "
             f"{ci(reg['ci90_pp'])} & {p_fmt(reg['p_mcnemar'])} & {cls(reg['classification'])} \\\\")
    sens = A["secondary_sensitivity_vs_M1_P0"]["H4"]
    v = R["H4_baseline_choice"]["vs_P0 (M1 baseline)"]
    L.append(f"\\quad H4 & P9 vs.\\ P0$^\\dagger$ & {sens['n_pairs']} & {sens['delta_pp']:+.1f} & "
             f"{ci(v['ci90_pp'])} & {p_fmt(sens['p_mcnemar'])} & {cls(v['classification'])} \\\\")
    v = R["H4_baseline_choice"]["vs_mean_P0_P0r"]
    L.append(f"\\quad H4 & P9 vs.\\ mean(P0, P0r) & 720 & {v['estimate_pp']:+.1f} & {ci(v['ci90_pp'])} & "
             f"{p_fmt(v['p_normal_approx'])}$^c$ & {cls(v['classification'])} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    write("sensitivity_table", "\n".join(L) + "\n")


def token_table():
    T = RV["tokens"]
    L = ["\\begin{tabular}{lrrrrrrr}", "\\toprule",
         " & \\multicolumn{4}{c}{Thinking tokens} & \\multicolumn{2}{c}{Other output tokens} & Total \\\\",
         "\\cmidrule(lr){2-5}\\cmidrule(lr){6-7}",
         "Contrast & Mean & Median pair & Pairs up & Wilcoxon $p$ & Treat. & Ref. & tokens \\\\", "\\midrule"]
    for key in ["P1_vs_P0", "P1_vs_P10", "P10_vs_P0", "P8_vs_P0r", "P9_vs_P0r", "P0r_vs_P0"]:
        v = T[key]["pooled"]
        a, b = key.split("_vs_")
        cs = "$^\\dagger$" if key == "P0r_vs_P0" else ""
        L.append(f"{a} vs.\\ {b}{cs} & {100 * (v['thinking_ratio_of_means'] - 1):+.0f}\\% & "
                 f"{100 * (v['thinking_median_pair_ratio'] - 1):+.1f}\\% & {100 * v['thinking_share_pairs_higher']:.0f}\\% & "
                 f"{p_fmt(v['thinking_wilcoxon_p'])} & {v['nonthinking_output_mean_a']:.0f} & "
                 f"{v['nonthinking_output_mean_b']:.0f} & {100 * v['total_tokens_rel_change']:+.1f}\\% \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    write("token_table", "\n".join(L) + "\n")


def env_table():
    L = ["\\begin{tabular}{llrllllrr}", "\\toprule",
         "Window & Started (UTC) & Responses & Conditions & CLI & Relayed turn & Tools (hash) & 2+ calls & Visible \\\\",
         "\\midrule"]
    for e in RV["environment_by_window"]:
        tools = ", ".join(f"{n} ({h})" for n, h in zip(e["n_tools"], e["tools_hashes"]))
        start = e["first_start"][5:16].replace("-", "/", 1)
        L.append(f"{e['window']} & {start}--{e['last_start'][11:16]} & {tex_int(e['n'])} & "
                 f"{', '.join(e['conditions'])} & {', '.join(e['cli_versions'])} & "
                 f"{', '.join(e['relayed_user_request']).replace('(none)', '--')} & {tools} & "
                 f"{100 * e['share_two_api_responses']:.1f}\\% & {100 * e['share_visible_text']:.0f}\\% \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    write("env_table", "\n".join(L) + "\n")


def error_table():
    E = RV["error_taxonomy_all_conditions"]
    C = RV["error_taxonomy_by_condition"]
    cols = ["off by one", "other wrong answer", "no parseable answer"]
    L = ["\\begin{tabular}{lrrrr}", "\\toprule",
         "Family & Off by one & Other wrong & Unparseable & Total \\\\", "\\midrule"]
    for fam, v in sorted(E.items(), key=lambda kv: -sum(kv[1].values())):
        L.append(f"{fam.replace('_', ' ')} & " + " & ".join(str(v.get(c, 0)) for c in cols) +
                 f" & {sum(v.values())} \\\\")
    L.append("\\midrule")
    for cond in sorted(C, key=cond_key):
        v = C[cond]
        L.append(f"Condition {cond} & " + " & ".join(str(v.get(c, 0)) for c in cols) + f" & {sum(v.values())} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    write("error_table", "\n".join(L) + "\n")


if __name__ == "__main__":
    macros()
    accuracy_table()
    hypothesis_table()
    per_model_table()
    level_table()
    integrity()
    if RV:
        revision_macros()
        subset_table()
        sensitivity_table()
        token_table()
        env_table()
        error_table()
    print("wrote", sorted(p.name for p in GEN.glob("*.tex")))
