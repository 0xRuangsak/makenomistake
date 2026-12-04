#!/usr/bin/env python3
"""Independently re-derive every gold answer and check dataset integrity.

The checks deliberately use different code paths from the generators where
practical: brute-force enumeration instead of closed forms, a hand-written
parser for boolean expressions and logic clues (parsed back from the question
TEXT, not the generator's internal representation), and a fresh Python
subprocess for code-reasoning items.

Exit status is non-zero if any check fails.
"""
import itertools
import json
import math
import pathlib
import re
import subprocess
import sys
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mnm.grading import grade  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]


def frac_str(p):
    p = Fraction(p)
    return f"{p.numerator}/{p.denominator}" if p.denominator != 1 else str(p.numerator)


# ------------------------------------------------------------------ helpers
def solve_linear_system(M, rhs):
    """Gauss-Jordan elimination over the rationals."""
    n = len(M)
    A = [[Fraction(v) for v in row] + [Fraction(r)] for row, r in zip(M, rhs)]
    for col in range(n):
        piv = next(r for r in range(col, n) if A[r][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        for r in range(n):
            if r != col and A[r][col] != 0:
                f = A[r][col] / A[col][col]
                A[r] = [a - f * b for a, b in zip(A[r], A[col])]
    return [A[i][n] / A[i][i] for i in range(n)]


def bool_parse(text):
    toks = re.findall(r"\(|\)|NOT|AND|OR|XOR|\b[A-H]\b", text)
    pos = 0

    def atom():
        nonlocal pos
        t = toks[pos]
        if t == "NOT":
            pos += 1
            inner = atom()
            return lambda env: not inner(env)
        if t == "(":
            pos += 1
            e = binexpr()
            assert toks[pos] == ")"
            pos += 1
            return e
        pos += 1
        return lambda env, v=t: env[v]

    def binexpr():
        nonlocal pos
        left = atom()
        if pos < len(toks) and toks[pos] in ("AND", "OR", "XOR"):
            op = toks[pos]
            pos += 1
            right = atom()
            fn = {"AND": lambda a, b: a and b, "OR": lambda a, b: a or b,
                  "XOR": lambda a, b: a != b}[op]
            return lambda env: fn(left(env), right(env))
        return left

    e = binexpr()
    assert pos == len(toks), f"unparsed tokens in {text!r}"
    return e


CLUE_PATTERNS = [
    (r"(\w+) is somewhere to the left of (\w+)\.", lambda p, a, b: p[a] < p[b]),
    (r"(\w+) is immediately to the left of (\w+)\.", lambda p, a, b: p[b] - p[a] == 1),
    (r"(\w+) and (\w+) are standing next to each other\.", lambda p, a, b: abs(p[a] - p[b]) == 1),
    (r"(\w+) and (\w+) are not standing next to each other\.", lambda p, a, b: abs(p[a] - p[b]) != 1),
    (r"(\w+) is in position (\d+)\.", lambda p, a, k: p[a] == int(k)),
    (r"(\w+) is not in position (\d+)\.", lambda p, a, k: p[a] != int(k)),
    (r"There is exactly one person standing between (\w+) and (\w+)\.", lambda p, a, b: abs(p[a] - p[b]) == 2),
]


def logic_answer_from_text(q):
    n = int(re.match(r"(\d+) people", q).group(1))
    people = [s.strip() for s in re.search(r"\(([^)]*)\)", q).group(1).split(",")]
    m_ask = re.search(r"Who is in position (\d+)\?", q)
    ask = int(m_ask.group(1)) if m_ask else None
    checks = []
    for line in re.findall(r"^- (.*)$", q, flags=re.M):
        m_end = re.fullmatch(r"(\w+) is at one of the two ends of the line\.", line)
        if m_end:
            checks.append(lambda p, a=m_end.group(1): p[a] in (1, n))
            continue
        for pat, fn in CLUE_PATTERNS:
            m = re.fullmatch(pat, line)
            if m:
                checks.append(lambda p, fn=fn, g=m.groups(): fn(p, *g))
                break
        else:
            raise AssertionError(f"unrecognised clue: {line}")
    sols = []
    if n <= 8:
        for perm in itertools.permutations(people):
            p = {name: i + 1 for i, name in enumerate(perm)}
            if all(c(p) for c in checks):
                sols.append(perm)
    else:
        # depth-first search filling positions right to left; a clue is tested as soon as
        # all names it mentions are placed (independent of the generator's search)
        names_in = [set(re.findall(r"[A-Z][a-z]+", line)) & set(people)
                    for line in re.findall(r"^- (.*)$", q, flags=re.M)]
        p = {}

        def dfs(slot, free):
            if slot == 0:
                sols.append(tuple(sorted(p, key=p.get)))
                return
            for name in list(free):
                p[name] = slot
                if all(c(p) for c, ns in zip(checks, names_in) if name in ns and ns <= p.keys()):
                    free.discard(name)
                    dfs(slot - 1, free)
                    free.add(name)
                del p[name]

        dfs(n, set(people))
    assert len(sols) == 1, f"{len(sols)} solutions"
    return sols[0][ask - 1] if ask else ",".join(sols[0])


def run_python_subprocess(code):
    out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True,
                         text=True, timeout=20, check=True)
    return out.stdout.strip()


# --------------------------------------------------------- per-category check
def expected(item):
    c, q, pr, lvl = item["category"], item["question"], item["params"], item["level"]
    if c == "arithmetic":
        a, b = map(int, re.search(r"Compute (\d+) × (\d+)", q).groups())
        return str(a * b)
    if c == "algebra":
        k = pr["kind"]
        if k == "lin1":
            sol = [x for x in range(-1000, 1001) if pr["a"] * x + pr["b"] == pr["c"]]
            assert len(sol) == 1
            return str(sol[0])
        if k == "lin2":
            sol = [x for x in range(-1000, 1001)
                   if pr["a"] * x + pr["b"] == pr["c"] * x + pr["d"]]
            assert len(sol) == 1
            return str(sol[0])
        sol = solve_linear_system(pr["M"], pr["rhs"])
        assert all(s.denominator == 1 for s in sol)
        return ",".join(str(int(s)) for s in sol)
    if c == "probability":
        k = pr["kind"]
        if k == "bag1":
            bag = ["red"] * pr["r"] + ["blue"] * pr["b"] + ["green"] * pr["g"]
            return frac_str(Fraction(bag.count(pr["color"]), len(bag)))
        if k == "dice2":
            s, mode = pr["s"], pr["mode"]
            ok = {"equal": lambda t: t == s, "atleast": lambda t: t >= s,
                  "atmost": lambda t: t <= s}[mode]
            outs = [a + b for a in range(1, 7) for b in range(1, 7)]
            return frac_str(Fraction(sum(1 for t in outs if ok(t)), len(outs)))
        if k == "hyper":
            marbles = ["R"] * pr["r"] + ["B"] * pr["b"]
            draws = list(itertools.combinations(range(len(marbles)), pr["k"]))
            hit = sum(1 for d in draws if sum(marbles[i] == "R" for i in d) == pr["j"])
            return frac_str(Fraction(hit, len(draws)))
        if k == "dice" and pr["n"] > 6:
            # closed-form inclusion-exclusion count (generator uses dynamic programming)
            n, s = pr["n"], pr["s"]
            ways = sum((-1) ** j * math.comb(n, j) * math.comb(s - 6 * j - 1, n - 1)
                       for j in range(0, (s - n) // 6 + 1))
            return frac_str(Fraction(ways, 6 ** n))
        if k == "dice":
            outs = list(itertools.product(range(1, 7), repeat=pr["n"]))
            return frac_str(Fraction(sum(1 for o in outs if sum(o) == pr["s"]), len(outs)))
        if k == "hyper3" and pr["k"] > 5:
            # ordered-draw probability: multinomial arrangements x falling factorials
            r, b, g, i, j, kk = pr["r"], pr["b"], pr["g"], pr["i"], pr["j"], pr["k"]
            l = kk - i - j

            def ff(x, m):
                out = 1
                for t in range(m):
                    out *= x - t
                return out
            arr = math.factorial(kk) // (math.factorial(i) * math.factorial(j) * math.factorial(l))
            return frac_str(Fraction(arr * ff(r, i) * ff(b, j) * ff(g, l), ff(r + b + g, kk)))
        if k == "hyper3":
            marbles = ["R"] * pr["r"] + ["B"] * pr["b"] + ["G"] * pr["g"]
            draws = list(itertools.combinations(range(len(marbles)), pr["k"]))
            hit = sum(1 for d in draws if sum(marbles[x] == "R" for x in d) == pr["i"]
                      and sum(marbles[x] == "B" for x in d) == pr["j"])
            return frac_str(Fraction(hit, len(draws)))
        if k == "dice4":
            outs = list(itertools.product(range(1, 7), repeat=4))
            return frac_str(Fraction(sum(1 for o in outs if sum(o) == pr["s"]), len(outs)))
    if c == "number_theory":
        k = pr["kind"]
        if k == "gcd":
            a, b = pr["a"], pr["b"]
            return str(max(d for d in range(1, min(a, b) + 1) if a % d == 0 and b % d == 0))
        if k == "lcm":
            a, b = pr["a"], pr["b"]
            m = a
            while m % b:
                m += a
            return str(m)
        if k == "powmod":
            r = 1
            for _ in range(pr["e"]):
                r = (r * pr["a"]) % pr["m"]
            return str(r)
        if k == "sigma":
            n, tot, d = pr["n"], 0, 1
            while d * d <= n:
                if n % d == 0:
                    tot += d + (n // d if d * d != n else 0)
                d += 1
            return str(tot)
        if k == "phi" and pr["n"] > 10 ** 7:
            # factor by trial division, then count units mod each prime power (CRT product)
            n, out, d = pr["n"], 1, 2
            while d * d <= n:
                if n % d == 0:
                    e = 0
                    while n % d == 0:
                        n //= d
                        e += 1
                    out *= d ** e - d ** (e - 1)
                d += 1
            if n > 1:
                out *= n - 1
            return str(out)
        if k == "phi":
            n = pr["n"]
            return str(sum(1 for x in range(1, n + 1) if math.gcd(x, n) == 1))
    if c == "logic":
        return logic_answer_from_text(q)
    if c == "boolean":
        expr_text = q.split("\n")[1]
        fn = bool_parse(expr_text)
        if q.startswith("Let "):
            env = {k2: v == "True" for k2, v in re.findall(r"([A-D]) = (True|False)", q)}
            return str(fn(env))
        vars_ = sorted(set(re.findall(r"\b[A-H]\b", expr_text)))
        return str(sum(1 for bits in itertools.product([False, True], repeat=len(vars_))
                       if fn(dict(zip(vars_, bits)))))
    if c == "string":
        k, s = pr["kind"], pr["s"]
        if k == "reverse":
            return "".join(s[i] for i in range(len(s) - 1, -1, -1))
        if k == "count":
            return str(sum(1 for ch in s if ch == pr["ch"]))
        if k == "rev_odd":
            r = "".join(reversed(s))
            return "".join(ch for i, ch in enumerate(r, 1) if i % 2 == 1)
        if k == "caesar_rev_vowels":
            alpha = "abcdefghijklmnopqrstuvwxyz"
            sh = "".join(alpha[(alpha.index(ch) + pr["k"]) % 26] for ch in s)
            return "".join(ch.upper() if ch in "aeiou" else ch for ch in reversed(sh))
    if c == "combinatorics":
        k = pr["kind"]
        if k == "comb":
            return str(sum(1 for _ in itertools.combinations(range(pr["n"]), pr["k"])))
        if k == "multiset":
            return str(len(set(itertools.permutations(pr["word"]))))
        if k == "paths" and "blocked" in pr:
            # inclusion-exclusion over blocked points (independent of the generator's DP)
            a, b = pr["a"], pr["b"]
            P = [tuple(x) for x in pr["blocked"]]
            npath = lambda p0, p1: (math.comb(p1[0] - p0[0] + p1[1] - p0[1], p1[0] - p0[0])  # noqa: E731
                                    if p1[0] >= p0[0] and p1[1] >= p0[1] else 0)
            total = npath((0, 0), (a, b))
            for sub_size in range(1, len(P) + 1):
                for sub in itertools.combinations(P, sub_size):
                    chain = sorted(sub)
                    ways = npath((0, 0), chain[0])
                    for u, v in zip(chain, chain[1:]):
                        ways *= npath(u, v)
                    ways *= npath(chain[-1], (a, b))
                    total += (-1) ** sub_size * ways
            return str(total)
        if k == "partitions":
            # Euler's pentagonal-number recurrence (different algorithm from the generator)
            n = pr["n"]
            p = [1] + [0] * n
            for m in range(1, n + 1):
                acc, kk = 0, 1
                while True:
                    g1, g2 = kk * (3 * kk - 1) // 2, kk * (3 * kk + 1) // 2
                    if g1 > m:
                        break
                    sign = 1 if kk % 2 else -1
                    acc += sign * p[m - g1]
                    if g2 <= m:
                        acc += sign * p[m - g2]
                    kk += 1
                p[m] = acc
            return str(p[n])
        if k == "paths":
            a, b, bp, bq = pr["a"], pr["b"], pr["p"], pr["q"]
            dp = [[0] * (b + 1) for _ in range(a + 1)]
            for i in range(a + 1):
                for j in range(b + 1):
                    if (i, j) == (bp, bq):
                        dp[i][j] = 0
                    elif i == 0 and j == 0:
                        dp[i][j] = 1
                    else:
                        dp[i][j] = (dp[i - 1][j] if i else 0) + (dp[i][j - 1] if j else 0)
            return str(dp[a][b])
        if k == "incl_excl4":
            # inclusion-exclusion over non-empty subsets of {x, y, z}, minus those also
            # divisible by w (the generator counts by brute force)
            N, w = pr["N"], pr["w"]
            lcm = lambda u, v: u * v // math.gcd(u, v)  # noqa: E731
            tot = 0
            for size in (1, 2, 3):
                for sub in itertools.combinations((pr["x"], pr["y"], pr["z"]), size):
                    L = 1
                    for v in sub:
                        L = lcm(L, v)
                    tot += (-1) ** (size + 1) * (N // L - N // lcm(L, w))
            return str(tot)
        if k == "incl_excl":
            N, x, y, z = pr["N"], pr["x"], pr["y"], pr["z"]
            lcm = lambda u, v: u * v // math.gcd(u, v)  # noqa: E731
            cnt = lambda d: N // d  # noqa: E731
            div_xy = cnt(x) + cnt(y) - cnt(lcm(x, y))
            div_xy_z = cnt(lcm(x, z)) + cnt(lcm(y, z)) - cnt(lcm(lcm(x, y), z))
            return str(div_xy - div_xy_z)
    if c == "sequence":
        k = pr["kind"]
        if k == "arith":
            t = pr["terms"]
            d = t[1] - t[0]
            assert all(t[i + 1] - t[i] == d for i in range(len(t) - 1))
            return str(t[-1] + d)
        if k == "quad":
            t = pr["terms"]
            d1 = [t[i + 1] - t[i] for i in range(len(t) - 1)]
            d2 = [d1[i + 1] - d1[i] for i in range(len(d1) - 1)]
            assert len(set(d2)) == 1 and d2[0] > 0
            return str(t[-1] + d1[-1] + d2[0])
        if k == "linrec":
            vals = {1: pr["a1"], 2: pr["a2"]}
            for n in range(3, pr["target"] + 1):
                vals[n] = pr["p"] * vals[n - 1] + pr["q"] * vals[n - 2]
            return str(vals[pr["target"]])
        if k == "lcg":
            v = pr["x0"]
            for _ in range(pr["steps"]):
                v = (pr["a"] * v + pr["c"]) - pr["m"] * ((pr["a"] * v + pr["c"]) // pr["m"])
            return str(v)
        if k == "digitsum":
            v = pr["a1"]
            for _ in range(pr["target"] - 1):
                v = v + sum(map(int, str(v)))
            return str(v)
    if c == "instruction_following":
        k, ws = pr["kind"], pr["words"]
        if k == "sort":
            return ",".join(sorted(ws))
        if k == "filter_rev_upper":
            return "-".join(sorted((w.upper() for w in ws if len(w) > 5), reverse=True))
        if k == "filter_len_number":
            keep = sorted(sorted(w for w in ws if pr["letter"] in w), key=len)  # stable sort
            return ";".join(f"{i + 1}:{w}" for i, w in enumerate(keep))
        if k == "reverse_pipeline":
            back = ["".join(reversed(w)) for w in ws if pr["letter"] not in w]
            return "/".join(sorted(back))
        if k == "vowel2_pipeline":
            keep = [w for w in ws if len([ch for ch in w if ch in "aeiou"]) == 2]
            keep = sorted(sorted(keep), key=len, reverse=True)  # stable: ties stay alphabetical
            return "".join(w[0] for w in keep) + "-" + str(sum(map(len, keep)))
        if k == "edge_pipeline":
            strs = sorted(set(w[-2:].upper() + w[:2].upper() for w in ws
                              if pr["letter"] in w and len(w) > 5))
            return ",".join(t + str(i + 1) for i, t in enumerate(strs))
        if k == "prefix_pipeline":
            pref = []
            for w in ws:
                if w[0] in "aeiou":
                    continue
                p3 = w[:3].upper()
                if p3 not in pref:
                    pref.append(p3)
            return "+".join(sorted(pref, reverse=True))
    if c == "structured_output" and item.get("generator_version", 1) >= 2:
        return structured_v2(pr)
    if c == "structured_output":
        recs, teams = pr["records"], pr["teams"]
        lv = pr["level"]
        out = {}
        if lv == 1:
            for r in recs:
                out[r["team"]] = out.get(r["team"], 0) + r["points"]
        elif lv == 2:
            for r in recs:
                d = out.setdefault(r["team"], {"total": 0, "count": 0})
                d["total"] += r["points"]
                d["count"] += 1
        elif lv == 3:
            for t in teams:
                mem = [r for r in recs if r["team"] == t]
                best = sorted(mem, key=lambda r: -r["points"])
                assert len(best) == 1 or best[0]["points"] > best[1]["points"]
                out[t] = {"total": sum(r["points"] for r in mem), "top": best[0]["name"],
                          "members": sorted(r["name"] for r in mem)}
        else:
            act = [r for r in recs if r["active"]]
            best = sorted(act, key=lambda r: -r["points"])
            assert len(best) == 1 or best[0]["points"] > best[1]["points"]
            out = {"teams": {t: {"total": sum(r["points"] for r in act if r["team"] == t),
                                 "members": sorted(r["name"] for r in act if r["team"] == t)}
                             for t in teams},
                   "overall_top": best[0]["name"]}
        return json.dumps(out, sort_keys=True)
    if c == "code_reasoning":
        code = re.search(r"```python\n(.*)\n```", q, flags=re.S).group(1)
        assert code == pr["code"]
        return run_python_subprocess(code)
    raise AssertionError(f"no verifier for {c}")


def structured_v2(pr):
    recs, teams, lv = pr["records"], pr["teams"], pr["level"]
    act = [r for r in recs if r["active"]]
    sc = {r["name"]: r["points"] + r.get("bonus", 0) for r in recs}

    def top(rs):
        if not rs:
            return None
        best = sorted(rs, key=lambda r: -sc[r["name"]])
        assert len(best) == 1 or sc[best[0]["name"]] > sc[best[1]["name"]]
        return best[0]["name"]

    per = {t: [r for r in act if r["team"] == t] for t in teams}
    if lv == 1:
        out = {"teams": {t: {"total": sum(r["points"] for r in m), "members": sorted(r["name"] for r in m)}
                         for t, m in per.items()}, "overall_top": top(act)}
    elif lv in (2, 3):
        out = {t: {"total": sum(r["points"] for r in m), "count": len(m), "top": top(m),
                   "members": sorted(r["name"] for r in m)} for t, m in per.items()}
        if lv == 3:
            out = {"teams": out, "inactive": sorted(r["name"] for r in recs if not r["active"])}
    else:
        out = {"teams": {t: {"score": sum(sc[r["name"]] for r in m), "top": top(m),
                             "members": sorted(r["name"] for r in m)} for t, m in per.items()},
               "overall_top": top(act), "inactive_count": len(recs) - len(act)}
    return json.dumps(out, sort_keys=True)


def main():
    failures = 0
    all_ids, all_q = set(), set()
    for split in ("pilot", "pilot2", "main"):
        items = [json.loads(l) for l in (ROOT / "datasets" / f"{split}.jsonl").open()]
        cells = {}
        for it in items:
            assert it["id"] not in all_ids, f"duplicate id {it['id']}"
            assert it["question"] not in all_q, f"duplicate question {it['id']}"
            all_ids.add(it["id"])
            all_q.add(it["question"])
            cells[(it["category"], it["level"])] = cells.get((it["category"], it["level"]), 0) + 1
            try:
                exp = expected(it)
            except Exception as e:  # noqa: BLE001
                print(f"FAIL {it['id']}: verifier error {e!r}")
                failures += 1
                continue
            if exp != it["answer"]:
                print(f"FAIL {it['id']}: stored={it['answer']!r} recomputed={exp!r}")
                failures += 1
            g = grade(it["answer"], it["answer"], it["answer_type"])
            if not g["correct"]:
                print(f"FAIL {it['id']}: gold answer does not grade as correct")
                failures += 1
        sizes = set(cells.values())
        print(f"{split}: {len(items)} items, {len(cells)} cells, per-cell sizes {sizes}")
    print("ALL CHECKS PASSED" if failures == 0 else f"{failures} FAILURES")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
