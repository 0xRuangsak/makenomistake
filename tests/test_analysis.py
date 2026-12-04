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
