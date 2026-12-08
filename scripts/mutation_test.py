#!/usr/bin/env python3
"""Mutation check of the benchmark verifier (committed after peer review).

    python scripts/mutation_test.py

This reproduces, unchanged in logic, the ad-hoc check run on 2026-12-04 at 11:34Z on the v3
main set (recorded in the orchestrator's session log) and reported in the paper. For each main
item it makes ONE alteration and asks the independent verifier whether the stored answer still
matches. The alteration is a parameter change for the parameterised templates (number theory,
modular powers, dice, hypergeometric, inclusion-exclusion, lattice paths, partitions, algebra,
sequences) and a change to the stored answer for the rest (arithmetic, logic, code tracing,
Boolean, strings, instruction following, structured output). An answer change is a weaker test:
it checks only that the verifier recomputes the answer rather than trusting it.
"""
import copy
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import verify_benchmarks as vb  # noqa: E402


def main():
    items = [json.loads(l) for l in (ROOT / "datasets" / "main.jsonl").open()]
    det = tot = 0
    by_kind = {"parameter": [0, 0], "answer": [0, 0]}
    missed = []
    for it in items:
        m = copy.deepcopy(it)
        pr = m["params"]
        kind = "parameter"
        if m["category"] in ("arithmetic", "logic", "code_reasoning", "boolean"):
            m["answer"] = m["answer"] + "1" if m["category"] != "logic" else m["answer"][::-1]
            kind = "answer"
        elif "n" in pr and m["category"] == "number_theory":
            pr["n"] += 2
        elif pr.get("kind") == "powmod":
            pr["e"] += 1
        elif pr.get("kind") == "dice":
            pr["s"] += 1
        elif pr.get("kind") == "hyper3":
            pr["g"] += 1
        elif pr.get("kind") == "incl_excl4":
            pr["w"] += 1
        elif pr.get("kind") == "paths":
            b0 = pr["blocked"][0]
            pr["blocked"][0] = [b0[0], b0[1] + 1] if b0[1] + 1 < pr["b"] else [b0[0], b0[1] - 1]
        elif pr.get("kind") == "partitions":
            pr["n"] += 1
        elif m["category"] == "algebra":
            pr["rhs"][0] += 1
        elif m["category"] == "sequence":
            pr["a1" if "a1" in pr else "x0"] += 1
        else:
            m["answer"] = m["answer"] + "x"
            kind = "answer"
        tot += 1
        try:
            hit = vb.expected(m) != m["answer"]
        except Exception:  # noqa: BLE001  (an inconsistent item that breaks the verifier counts as detected)
            hit = True
        det += hit
        by_kind[kind][0] += hit
        by_kind[kind][1] += 1
        if not hit:
            missed.append(it["id"])
    print(f"mutations detected {det}/{tot}")
    for k, (d, n) in by_kind.items():
        print(f"  {k} alterations: {d}/{n} detected")
    print(f"  missed: {missed}")


if __name__ == "__main__":
    main()
