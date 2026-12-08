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
    L = ["\\begin{table}[h]", "\\centering\\small",
         "\\caption{Integrity of the main-experiment invocations, read from the harness transcripts.}",
         "\\label{tab:integrity}",
         "\\resizebox{\\linewidth}{!}{%", "\\begin{tabular}{lrlcrrrrr}", "\\toprule",
         "Model & Responses & Served model ID & Effort & Tool use & Parse fail & Prompt exact & Overage$^a$ & Std.\\ tier \\\\",
         "\\midrule", *rows, "\\bottomrule", "\\end{tabular}}",
         f"\\par\\smallskip\\footnotesize Invocations without a result after retries: {c['failed']}. "
         "$^a$Responses whose harness snapshot recorded \\texttt{isUsingOverage}=\\texttt{true}, out of those "
         "for which the harness wrote a snapshot at all. Std.\\ tier: responses reporting the \\texttt{standard} service tier.", "\\end{table}"]
    write("integrity", "\n".join(L) + "\n")


if __name__ == "__main__":
    macros()
    accuracy_table()
    hypothesis_table()
    per_model_table()
    level_table()
    integrity()
    print("wrote", sorted(p.name for p in GEN.glob("*.tex")))
