"""Tests of the analysis code on SIMULATED data (never used as results)."""
import numpy as np
import pandas as pd

import analyze_results as ar


def simulate(effect=0.0, n_q=120, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for m in ["haiku", "sonnet", "opus"]:
        for q in range(n_q):
            base = rng.uniform(0.2, 0.98)
            for c, shift in [("P0", 0.0), ("P1", effect)]:
                rows.append(dict(requested_model=m, question_id=f"q{q}", condition=c,
                                 completed=1, correct=int(rng.random() < min(1, base + shift)),
                                 n_tool_calls=0, parse_ok=True, thinking_tokens=100.0,
                                 output_tokens=150.0, latency_ms=1000.0, visible_text_chars=0.0))
    return pd.DataFrame(rows)


def test_mcnemar_and_corrections():
    assert ar.mcnemar_exact(0, 0) == 1.0
    assert abs(ar.mcnemar_exact(10, 0) - 2 * 0.5 ** 10) < 1e-12
    h = ar.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert abs(h["a"] - 0.03) < 1e-12 and abs(h["c"] - 0.06) < 1e-12 and abs(h["b"] - 0.06) < 1e-12
    b = ar.bh({"a": 0.01, "b": 0.04, "c": 0.03})
    assert abs(b["a"] - 0.03) < 1e-12 and abs(b["b"] - 0.04) < 1e-12


def test_contrast_detects_large_simulated_effect(monkeypatch):
    monkeypatch.setattr(ar, "B", 400)
    rng = np.random.default_rng(1)
    res, _ = ar.contrast(simulate(effect=0.25), "P1", "P0", ["haiku", "sonnet", "opus"], "t", rng)
    assert res["delta_pp"] > 10 and res["p_mcnemar"] < 1e-6
    assert res["ci95_pp"][0] > 0
    assert ar.classify(res).startswith("significant improvement")


def test_contrast_null_is_not_significant_most_of_the_time(monkeypatch):
    monkeypatch.setattr(ar, "B", 200)
    rejections = 0
    for s in range(40):
        rng = np.random.default_rng(s)
        res, _ = ar.contrast(simulate(effect=0.0, seed=100 + s), "P1", "P0",
                             ["haiku", "sonnet", "opus"], "t", rng)
        rejections += res["p_mcnemar"] < 0.05
    assert rejections <= 6  # nominal 5% of 40 = 2; generous bound


def test_collection_window_labels_gap():
    df = pd.DataFrame({"plan": ["m1"] * 4,
                       "started_at": ["2026-01-01T10:00:00Z", "2026-01-01T10:05:00Z",
                                      "2026-01-01T14:00:00Z", "2026-01-01T14:01:00Z"]})
    out = ar.add_collection_window(df)
    assert list(out.window) == ["m1-w0", "m1-w0", "m1-w1", "m1-w1"]


def test_main_end_to_end_on_simulated_data(tmp_path, monkeypatch):
    """Smoke test: the full analysis runs on a simulated graded file with every condition."""
    monkeypatch.setattr(ar, "B", 50)
    monkeypatch.setattr(ar, "ROOT", tmp_path)
    (tmp_path / "results" / "processed").mkdir(parents=True)
    rng = np.random.default_rng(3)
    rows = []
    conds = {"m1": ["P0", "P1", "P10"], "m2": ["P8", "P9", "P0r"],
             "m3": ["P2", "P3", "P4", "P5", "P6", "P7", "P11"]}
    for m in ["haiku", "sonnet", "opus"]:
        for q in range(24):
            for plan_name, cs in conds.items():
                if plan_name == "m3" and m != "haiku":
                    continue
                for c in cs:
                    hour = 10 if q < 12 else 15
                    rows.append(dict(
                        requested_model=m, question_id=f"q{q}", condition=c, plan=plan_name,
                        category=f"cat{q % 4}", level=1 + q % 4, completed=1,
                        correct=int(rng.random() < 0.7), n_tool_calls=0, parse_ok=True,
                        thinking_tokens=100.0, output_tokens=150.0, latency_ms=1000.0,
                        visible_text_chars=0.0, served_model=f"claude-{m}", effort="medium",
                        prompt_delivered_match=True, system_hash=1,
                        started_at=f"2026-01-01T{hour}:{q:02d}:00Z"))
    pd.DataFrame(rows).to_csv(tmp_path / "results" / "processed" / "graded_sim.csv", index=False)
    monkeypatch.setattr("sys.argv", ["analyze_results.py", "sim"])
    ar.main()
    import json
    A = json.loads((tmp_path / "results" / "processed" / "analysis_sim.json").read_text())
    assert A["H1"]["n_pairs"] == 72
    assert A["H1"]["sensitivity_same_window"]["n_pairs"] == 72
    assert set(A["secondary"]) == {"H2", "H3a", "H3b", "H4"}
    assert A["aa_check"]["n_pairs"] == 72
    assert "P6_vs_P0" in A["exploratory"] and "haiku" in A["dose_response"]


def test_vectorised_bootstrap_matches_point_estimates(monkeypatch):
    """With every question drawn exactly once, the bootstrap statistic equals the estimate."""
    df = simulate(effect=0.1, n_q=50, seed=7)
    pf = ar.paired_frame(df, "P1", "P0", ["haiku", "sonnet", "opus"])
    monkeypatch.setattr(ar, "B", 3)
    monkeypatch.setattr(ar, "boot_weights", lambda n, rng: np.ones((3, n), dtype=int))
    rng = np.random.default_rng(0)
    d = ar.cluster_bootstrap(pf, ["haiku", "sonnet", "opus"], "delta", rng)
    assert np.allclose(d, ar.pooled_delta(pf, ["haiku", "sonnet", "opus"]))
    r = ar.cluster_bootstrap(pf, ["haiku", "sonnet", "opus"], "rer", rng)
    ea = 1 - np.mean([pf[pf.model == m].ya.mean() for m in ["haiku", "sonnet", "opus"]])
    eb = 1 - np.mean([pf[pf.model == m].yb.mean() for m in ["haiku", "sonnet", "opus"]])
    assert np.allclose(r, (eb - ea) / eb)


def test_vectorised_bootstrap_se_matches_naive_resampling(monkeypatch):
    """The vectorised cluster bootstrap has the same spread as naive question resampling."""
    df = simulate(effect=0.05, n_q=80, seed=11)
    ms = ["haiku", "sonnet", "opus"]
    pf = ar.paired_frame(df, "P1", "P0", ms)
    monkeypatch.setattr(ar, "B", 4000)
    se_fast = np.std(ar.cluster_bootstrap(pf, ms, "delta", np.random.default_rng(1)), ddof=1)
    rng = np.random.default_rng(2)
    qids = pf.question_id.unique()
    naive = []
    for _ in range(1500):
        draw = rng.choice(qids, size=len(qids), replace=True)
        sub = pd.concat([pf[pf.question_id == q] for q in draw])
        naive.append(ar.pooled_delta(sub, ms))
    assert abs(se_fast / np.std(naive, ddof=1) - 1) < 0.12
