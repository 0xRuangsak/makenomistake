"""Deterministic generators for objectively gradable synthetic questions (v3).

Version history (see research/experiment_log.md and protocol amendment A1):
  v1  benchmarks_v1.py  pilot 1: ceiling effect (98-100% baseline accuracy).
  v2  benchmarks_v2.py  pilot 2: still at ceiling (144/144 correct, all models).
  v3  this module       used for the main experiment WITHOUT a further pilot,
                        as committed in the pilot-2 acceptance rule.

v3 keeps the twelve categories, the four-level structure and (almost always)
the v2 question templates, but scales the amount of serial work so that every
v3 level is harder than the hardest v2 level (on which every model scored 100%):
longer operands, larger systems, more variables, longer strings, more records,
more iterations. Two templates are new (number-theory items with large prime
cofactors and a four-divisor inclusion-exclusion count); both have independent
checks in scripts/verify_benchmarks.py.

Every generator takes a ``random.Random`` instance and a difficulty level
(1 = easiest ... 4 = hardest) and returns a dict with:

    question     the exact question text shown to the model
    answer       the gold answer as a canonical string
    answer_type  how the answer is graded (see mnm.grading)
    params       generating parameters (used by verify_benchmarks.py)

Gold answers are computed algorithmically, never by an LLM.
"""

from __future__ import annotations

import itertools
import json
import math
import random
import re
from fractions import Fraction

from mnm.benchmarks_v1 import (CATEGORIES, CATEGORY_ABBR, LEVELS, TEAMS, VOWELS, WORDS,
                               _clue_holds, _clue_text, _expr_eval, _expr_text, _factor,
                               _frac, _lin_term, _rand_expr, _rand_letters, _sigma, run_code)
from mnm.benchmarks_v2 import (FRAC, INT, _count_solutions, _det_frac, _dice_count,
                               _partitions, _paths_avoiding, _phi)

GENERATOR_VERSION = 3

NAMES = [
    "Alice", "Bruno", "Chen", "Dana", "Emeka", "Farah", "Gita", "Hugo", "Ivan", "Jun",
    "Kofi", "Lena", "Mateo", "Nadia", "Omar", "Priya", "Quinn", "Rosa", "Sven", "Tara",
    "Uma", "Victor", "Wen", "Ximena", "Yusuf", "Zara", "Aiko", "Bela", "Caio", "Dmitri",
    "Elif", "Femi", "Goran", "Hana", "Ines", "Jonas", "Kenji", "Lucia", "Marek", "Nia",
    "Oskar", "Paula", "Rafael", "Sana", "Tomas", "Ulla", "Vera", "Wiktor", "Yara", "Zoltan",
    "Amara", "Bjorn", "Carmen", "Diego", "Esther", "Felix", "Greta", "Hassan", "Ilse", "Jamal",
    "Kira", "Leon", "Maya", "Nils", "Olga", "Pedro", "Rania", "Sami", "Thea", "Viktor",
    "Wanda", "Xavier", "Yosef", "Zeynep", "Anouk", "Boris", "Clara", "Dev", "Emil", "Freya",
]
assert len(set(NAMES)) == len(NAMES) == 80


def _is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


PRIMES_3D = [p for p in range(101, 1000) if _is_prime(p)]
SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]


# ---------------------------------------------------------------- arithmetic
def gen_arithmetic(rng, level):
    d = {1: 18, 2: 24, 3: 30, 4: 36}[level]
    a = rng.randint(10 ** (d - 1), 10 ** d - 1)
    b = rng.randint(10 ** (d - 1), 10 ** d - 1)
    return dict(question=f"Compute {a} × {b}. {INT}", answer=str(a * b), answer_type="int",
                params=dict(a=a, b=b))


# ------------------------------------------------------------------- algebra
def gen_algebra(rng, level):
    n, span, sol_span = {1: (5, 9, 20), 2: (5, 19, 50), 3: (6, 9, 20), 4: (6, 19, 40)}[level]
    names = ["u", "v", "w", "x", "y", "z"][6 - n:]
    while True:
        M = [[rng.choice([v for v in range(-span, span + 1) if v != 0]) for _ in range(n)]
             for _ in range(n)]
        if _det_frac(M) != 0:
            break
    sol = [rng.randint(-sol_span, sol_span) for _ in range(n)]
    rhs = [sum(M[i][j] * sol[j] for j in range(n)) for i in range(n)]
    lines = [" ".join(_lin_term(M[i][j], names[j], j == 0) for j in range(n)) + f" = {rhs[i]}"
             for i in range(n)]
    var_list = ", ".join(names)
    example = ",".join(["3", "-4", "7", "0", "12", "-5"][:n])
    q = ("Solve the system of equations:\n" + "\n".join(lines) +
         f"\nGive the values of {var_list} as integers separated by commas, in the order "
         f"{var_list} (for example: {example}).")
    return dict(question=q, answer=",".join(map(str, sol)), answer_type="intlist",
                params=dict(kind=f"sys{n}", M=M, rhs=rhs, names=names))


# --------------------------------------------------------------- probability
DICE_WORDS = {7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}


def gen_probability(rng, level):
    if level in (1, 2, 4):
        nd = {1: 7, 2: 8, 4: 10}[level]
        lo, hi = round(nd * 3.5 - nd * 1.6), round(nd * 3.5 + nd * 1.6)
        s = rng.randint(lo, hi)
        p = Fraction(_dice_count(nd, s), 6 ** nd)
        q = (f"{DICE_WORDS[nd]} fair six-sided dice are rolled. What is the probability that "
             f"the sum of the numbers shown is exactly {s}? {FRAC}")
        return dict(question=q, answer=_frac(p), answer_type="fraction",
                    params=dict(kind="dice", n=nd, s=s))
    k = 7
    while True:
        r, b, g = (rng.randint(5, 14) for _ in range(3))
        i = rng.randint(1, 4)
        j = rng.randint(1, k - i)
        if i <= r and j <= b and k - i - j <= g:
            break
    p = Fraction(math.comb(r, i) * math.comb(b, j) * math.comb(g, k - i - j),
                 math.comb(r + b + g, k))
    q = (f"A bag contains {r} red, {b} blue, and {g} green marbles. Seven marbles are drawn at "
         f"random without replacement. What is the probability that exactly {i} of the drawn "
         f"marbles {'is' if i == 1 else 'are'} red and exactly {j} {'is' if j == 1 else 'are'} "
         f"blue? {FRAC}")
    return dict(question=q, answer=_frac(p), answer_type="fraction",
                params=dict(kind="hyper3", r=r, b=b, g=g, i=i, j=j, k=k))


# ------------------------------------------------------------- number theory
def _smooth(rng, lo, hi, min_div):
    while True:
        n = 1
        while n < lo:
            n *= rng.choice(SMALL_PRIMES)
        if n < hi and math.prod(e + 1 for e in _factor(n).values()) >= min_div:
            return n


def gen_number_theory(rng, level):
    if level in (1, 4):
        # sigma(n) where n = (smooth part) x (one or two 3-digit primes)
        if level == 1:
            ps = [rng.choice(PRIMES_3D)]
            sm = _smooth(rng, 10 ** 5, 10 ** 7, 16)
        else:
            ps = rng.sample(PRIMES_3D, 2)
            sm = _smooth(rng, 10 ** 5, 10 ** 7, 24)
        n = sm * math.prod(ps)
        q = (f"What is the sum of all positive divisors of {n} (including 1 and {n} itself)? "
             f"{INT}")
        return dict(question=q, answer=str(_sigma(n)), answer_type="int",
                    params=dict(kind="sigma", n=n))
    if level == 2:
        ps = rng.sample(PRIMES_3D, 2)
        sm = _smooth(rng, 10 ** 3, 10 ** 5, 8)
        n = sm * math.prod(ps)
        q = (f"How many integers k with 1 ≤ k ≤ {n} satisfy gcd(k, {n}) = 1? (That is, "
             f"compute Euler's totient of {n}.) {INT}")
        return dict(question=q, answer=str(_phi(n)), answer_type="int",
                    params=dict(kind="phi", n=n))
    while True:
        a, e, m = rng.randint(1000, 9999), rng.randint(100_000, 999_999), rng.randint(10_000, 99_999)
        if a % m not in (0, 1, m - 1) and math.gcd(a, m) == 1:
            break
    q = (f"What is the remainder when {a}^{e} (that is, {a} raised to the power {e}) is "
         f"divided by {m}? {INT}")
    return dict(question=q, answer=str(pow(a, e, m)), answer_type="int",
                params=dict(kind="powmod", a=a, e=e, m=m))


# --------------------------------------------------------------------- logic
def gen_logic(rng, level):
    n, full = {1: (8, False), 2: (9, False), 3: (9, True), 4: (10, True)}[level]
    people = rng.sample(NAMES[:16], n)
    order = people[:]
    rng.shuffle(order)
    pos = {p: i + 1 for i, p in enumerate(order)}
    ask_pos = rng.randint(1, n)

    def random_true_clue():
        while True:
            t = rng.choice(["left_of", "imm_left", "adjacent", "not_adjacent", "not_at", "end",
                            "gap1", "left_of", "not_at"])
            x, y = rng.sample(people, 2)
            if t in ("left_of", "imm_left") and pos[x] > pos[y]:
                x, y = y, x
            if t == "not_at":
                c = (t, x, rng.randint(1, n))
            elif t == "end":
                c = (t, x, n)
            else:
                c = (t, x, y)
            if _clue_holds(c, pos):
                return c

    clues = []
    if rng.random() < 0.5:
        cand = [p for p in people if full or pos[p] != ask_pos]
        x = rng.choice(cand)
        clues.append(("at", x, pos[x]))
    for _ in range(4000):
        if len(_count_solutions(people, clues)) == 1:
            break
        c = random_true_clue()
        if c not in clues:
            clues.append(c)
    assert len(_count_solutions(people, clues)) == 1
    rng.shuffle(clues)
    i = 0
    while i < len(clues):  # prune redundant clues
        trial = clues[:i] + clues[i + 1:]
        if len(_count_solutions(people, trial)) == 1:
            clues = trial
        else:
            i += 1
    roster = ", ".join(sorted(people))
    body = "\n".join(f"- {_clue_text(c)}" for c in clues)
    head = (f"{n} people ({roster}) stand in a single line, in positions numbered 1 to {n} "
            f"from left to right. Each position holds exactly one person. Clues:\n{body}\n")
    if full:
        q = head + (f"Give the complete order from position 1 to position {n}: list all {n} "
                    f"names separated by commas, leftmost first.")
        return dict(question=q, answer=",".join(order), answer_type="namelist",
                    params=dict(people=people, clues=[list(c) for c in clues], full=True))
    q = head + f"Who is in position {ask_pos}? Give only the person's name."
    return dict(question=q, answer=order[ask_pos - 1], answer_type="name",
                params=dict(people=people, clues=[list(c) for c in clues], ask_pos=ask_pos))


# ------------------------------------------------------------------- boolean
BOOL_VARS = ["A", "B", "C", "D", "E", "F", "G", "H"]


def gen_boolean(rng, level):
    nv, n_ops = {1: (7, 16), 2: (8, 20), 3: (8, 26), 4: (8, 32)}[level]
    vars_ = BOOL_VARS[:nv]
    legend = ("NOT, AND, OR and XOR have their usual meanings (XOR is true when exactly one "
              "of its two inputs is true). NOT applies only to the variable or parenthesised "
              "group immediately after it.")
    while True:
        e = _rand_expr(rng, vars_, n_ops)
        text = _expr_text(e)
        if set(re.findall(r"\b[A-H]\b", text)) != set(vars_):
            continue
        count = sum(1 for bits in itertools.product([False, True], repeat=nv)
                    if _expr_eval(e, dict(zip(vars_, bits))))
        if count in (0, 2 ** nv):
            continue
        q = (f"Consider the boolean expression:\n{text}\n{legend} Each of the {nv} variables "
             f"({', '.join(vars_)}) can be True or False, giving {2 ** nv} possible "
             f"assignments. For how many of these assignments is the expression True? {INT}")
        return dict(question=q, answer=str(count), answer_type="int",
                    params=dict(expr=text, vars=vars_))


# -------------------------------------------------------------------- string
def gen_string(rng, level):
    if level == 1:
        s = _rand_letters(rng, 60)
        q = (f"Reverse the string \"{s}\" (write its characters in the opposite order). Give "
             f"only the resulting string.")
        return dict(question=q, answer=s[::-1], answer_type="str",
                    params=dict(kind="reverse", s=s))
    if level in (2, 4):
        n, k = (300, 5) if level == 2 else (600, 4)
        alphabet = "".join(rng.sample("abcdefghijklmnopqrstuvwxyz", k))
        s = _rand_letters(rng, n, alphabet)
        ch = rng.choice(alphabet)
        q = (f"How many times does the letter \"{ch}\" appear in the following string?\n{s}\n"
             f"{INT}")
        return dict(question=q, answer=str(s.count(ch)), answer_type="int",
                    params=dict(kind="count", s=s, ch=ch))
    s = _rand_letters(rng, 48)
    k = rng.randint(3, 23)
    shifted = "".join(chr((ord(c) - 97 + k) % 26 + 97) for c in s)
    out = "".join(c.upper() if c in VOWELS else c for c in shifted[::-1])
    q = (f"Apply these steps, in order, to the string \"{s}\":\n"
         f"1. Replace every letter by the letter {k} positions later in the alphabet, wrapping "
         f"around from z back to a (for example, with a shift of 2, y becomes a).\n"
         f"2. Reverse the resulting string.\n"
         f"3. Convert every vowel (a, e, i, o, u) in it to uppercase; leave all other letters "
         f"lowercase.\nGive only the final string.")
    return dict(question=q, answer=out, answer_type="str",
                params=dict(kind="caesar_rev_vowels", s=s, k=k))


# ------------------------------------------------------------- combinatorics
def gen_combinatorics(rng, level):
    if level in (1, 3):
        lo, hi, nblk = (12, 16, 2) if level == 1 else (14, 18, 3)
        a, b = rng.randint(lo, hi), rng.randint(lo, hi)
        while True:
            blocked = {(rng.randint(1, a - 1), rng.randint(1, b - 1)) for _ in range(nblk)}
            if len(blocked) == nblk:
                break
        bl = sorted(blocked)
        head = (f"A path on a grid starts at the point (0, 0) and ends at the point ({a}, {b}). "
                f"Each step moves exactly one unit right (increasing the first coordinate by 1) "
                f"or one unit up (increasing the second coordinate by 1). ")
        pts = [f"({x}, {y})" for x, y in bl]
        if nblk == 2:
            ask = f"How many such paths pass through neither the point {pts[0]} nor the point {pts[1]}?"
        else:
            ask = (f"How many such paths pass through none of the points {pts[0]}, {pts[1]} and "
                   f"{pts[2]}?")
        return dict(question=f"{head}{ask} {INT}", answer=str(_paths_avoiding(a, b, blocked)),
                    answer_type="int", params=dict(kind="paths", a=a, b=b, blocked=bl))
    if level == 2:
        N = rng.randint(1_000_000, 3_000_000)
        while True:
            x, y, z, w = rng.sample(range(4, 61), 4)
            if any(math.gcd(u, v) > 1 for u, v in itertools.combinations((x, y, z), 2)):
                break
        cnt = sum(1 for i in range(1, N + 1)
                  if (i % x == 0 or i % y == 0 or i % z == 0) and i % w != 0)
        q = (f"How many integers from 1 to {N} (inclusive) are divisible by at least one of "
             f"{x}, {y} and {z}, but are not divisible by {w}? {INT}")
        return dict(question=q, answer=str(cnt), answer_type="int",
                    params=dict(kind="incl_excl4", N=N, x=x, y=y, z=z, w=w))
    while True:
        n = rng.randint(101, 220)
        if n not in (100, 150, 200):
            break
    q = (f"In how many ways can {n} be written as a sum of positive integers, where the order "
         f"of the terms does not matter? (For example, 4 can be written in 5 ways: 4, 3+1, "
         f"2+2, 2+1+1, 1+1+1+1.) {INT}")
    return dict(question=q, answer=str(_partitions(n)), answer_type="int",
                params=dict(kind="partitions", n=n))


# ------------------------------------------------------------------ sequence
def gen_sequence(rng, level):
    if level == 1:
        a1, a2 = rng.randint(-9, 9), rng.randint(-9, 9)
        p, qq = rng.randint(2, 5), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        target = rng.randint(20, 24)
        seq = [a1, a2]
        while len(seq) < target:
            seq.append(p * seq[-1] + qq * seq[-2])
        rule = (f"a(n) = {p}·a(n-1) {'+' if qq > 0 else '-'} "
                f"{'' if abs(qq) == 1 else str(abs(qq)) + '·'}a(n-2)")
        q = (f"A sequence is defined by a(1) = {a1}, a(2) = {a2}, and {rule} for n ≥ 3. What "
             f"is a({target})? {INT}")
        return dict(question=q, answer=str(seq[-1]), answer_type="int",
                    params=dict(kind="linrec", a1=a1, a2=a2, p=p, q=qq, target=target))
    if level == 2:
        a1, target = rng.randint(1000, 9999), rng.randint(60, 90)
        v = a1
        for _ in range(target - 1):
            v += sum(int(ch) for ch in str(v))
        q = (f"A sequence starts with a(1) = {a1}. Each later term is the previous term plus "
             f"the sum of the decimal digits of the previous term (for example, after 47 comes "
             f"47 + 4 + 7 = 58). What is a({target})? {INT}")
        return dict(question=q, answer=str(v), answer_type="int",
                    params=dict(kind="digitsum", a1=a1, target=target))
    if level == 3:
        steps, m = 50, rng.randint(1000, 9999)
        a, c = rng.randint(2, 99), rng.randint(1, 999)
    else:
        steps, m = 100, rng.randint(10_000, 99_999)
        a, c = rng.randint(100, 999), rng.randint(1, 9999)
    x0 = rng.randint(1, m - 1)
    v = x0
    for _ in range(steps):
        v = (a * v + c) % m
    q = (f"Define x(0) = {x0} and, for n ≥ 1, x(n) = ({a}·x(n-1) + {c}) mod {m}, where "
         f"'mod {m}' means the remainder after division by {m}. What is x({steps})? {INT}")
    return dict(question=q, answer=str(v), answer_type="int",
                params=dict(kind="lcg", x0=x0, a=a, c=c, m=m, steps=steps))


# ----------------------------------------------------- instruction following
def gen_instruction_following(rng, level):
    if level == 1:
        while True:
            ws = rng.sample(WORDS, 30)
            pref = sorted({w[:3].upper() for w in ws if w[0] not in VOWELS}, reverse=True)
            if len(pref) >= 14:
                break
        q = (f"Here is a list of words: {', '.join(ws)}. Follow these instructions exactly:\n"
             f"1. Remove every word that starts with a vowel (a, e, i, o, u).\n"
             f"2. Replace each remaining word by its first three letters, in uppercase.\n"
             f"3. Remove duplicates, so that each three-letter string appears only once.\n"
             f"4. Sort the strings in reverse alphabetical order (Z to A).\n"
             f"5. Join them with plus signs (+) and no spaces.\nOutput only the final line.")
        return dict(question=q, answer="+".join(pref), answer_type="str",
                    params=dict(kind="prefix_pipeline", words=ws))
    if level == 2:
        while True:
            ws = rng.sample(WORDS, 40)
            letter = rng.choice("aeilnorst")
            keep = [w[::-1] for w in ws if letter not in w]
            if 14 <= len(keep) <= 30:
                break
        q = (f"Here is a list of words: {', '.join(ws)}. Follow these instructions exactly:\n"
             f"1. Remove every word that contains the letter \"{letter}\".\n"
             f"2. Write each remaining word backwards (for example, \"cat\" becomes \"tac\").\n"
             f"3. Sort the backwards words in alphabetical order.\n"
             f"4. Join them with slashes (/) and no spaces.\nOutput only the final line.")
        return dict(question=q, answer="/".join(sorted(keep)), answer_type="str",
                    params=dict(kind="reverse_pipeline", words=ws, letter=letter))
    if level == 3:
        while True:
            ws = rng.sample(WORDS, 50)
            keep = [w for w in ws if sum(ch in VOWELS for ch in w) == 2]
            if 30 <= len(keep) <= 46:
                break
        keep.sort(key=lambda w: (-len(w), w))
        out = "".join(w[0] for w in keep) + "-" + str(sum(len(w) for w in keep))
        q = (f"Here is a list of words: {', '.join(ws)}. Follow these instructions exactly:\n"
             f"1. Keep only the words that contain exactly two vowels, counting every "
             f"occurrence (vowels are a, e, i, o, u; for example \"banana\" has three).\n"
             f"2. Sort the kept words from longest to shortest; break ties between words of "
             f"equal length alphabetically.\n"
             f"3. Write the first letter of each kept word, in that order, with no separators.\n"
             f"4. Append a hyphen followed by the total number of letters in all kept words.\n"
             f"Output only the final line (for example: tbm-17).")
        return dict(question=q, answer=out, answer_type="str",
                    params=dict(kind="vowel2_pipeline", words=ws))
    while True:
        ws = rng.sample(WORDS, 60)
        L = rng.choice("aeinort")
        kept = [w for w in ws if L in w and len(w) >= 6]
        if not 12 <= len(kept) <= 40:
            continue
        tr = sorted({(w[-2:] + w[:2]).upper() for w in kept})
        if len(tr) >= 10:
            break
    out = ",".join(f"{t}{i}" for i, t in enumerate(tr, 1))
    q = (f"Here is a list of words: {', '.join(ws)}. Follow these instructions exactly:\n"
         f"1. Keep only the words that contain the letter \"{L}\" AND have at least 6 letters.\n"
         f"2. Replace each kept word by its last two letters followed by its first two letters, "
         f"in uppercase (for example, \"planet\" becomes \"ETPL\").\n"
         f"3. Remove duplicates.\n"
         f"4. Sort the resulting strings in alphabetical order.\n"
         f"5. Append to each string its position in the sorted list, starting at 1 (for "
         f"example, ETPL1).\n"
         f"6. Join them with commas and no spaces.\nOutput only the final line.")
    return dict(question=q, answer=out, answer_type="str",
                params=dict(kind="edge_pipeline", words=ws, letter=L))


# --------------------------------------------------------- structured output
def gen_structured_output(rng, level):
    n_rec, n_team, bonus = {1: (32, 4, False), 2: (44, 4, False), 3: (56, 4, False),
                            4: (70, 4, True)}[level]
    score = lambda r: r["points"] + r["bonus"]  # noqa: E731
    while True:
        names = rng.sample(NAMES, n_rec)
        teams = rng.sample(TEAMS, n_team)
        recs = [dict(name=nm, team=teams[i % n_team], points=rng.randint(10, 999),
                     bonus=rng.randint(0, 99) if bonus else 0, active=rng.random() < 0.65)
                for i, nm in enumerate(names)]
        rng.shuffle(recs)
        act = [r for r in recs if r["active"]]
        if not act:
            continue
        tops = [score(r) for r in act]
        if tops.count(max(tops)) > 1:
            continue
        if all(not ts_ or ts_.count(max(ts_)) == 1
               for ts_ in ([score(r) for r in act if r["team"] == t] for t in teams)):
            break
    cols = ["name", "team", "points"] + (["bonus"] if bonus else []) + ["active"]
    table = "\n".join(" | ".join(("yes" if r[c] else "no") if c == "active" else str(r[c])
                                 for c in cols) for r in recs)
    intro = f"Here is a table of records:\n{' | '.join(cols)}\n{table}\n"
    team_list = ", ".join(sorted(teams))
    if level == 1:
        exp = {"teams": {t: {"total": sum(r["points"] for r in act if r["team"] == t),
                             "members": sorted(r["name"] for r in act if r["team"] == t)}
                         for t in teams},
               "overall_top": max(act, key=score)["name"]}
        spec = ("Consider only records whose active value is \"yes\". Return a JSON object with "
                "exactly two keys. The key \"teams\" maps to an object whose keys are ALL team "
                f"names that appear in the table ({team_list}); each value is an object with "
                "\"total\" (integer: total points of that team's active members, 0 if none) and "
                "\"members\" (array of that team's active members' names in alphabetical order, "
                "empty if none). The key \"overall_top\" maps to the name (string) of the active "
                "person with the most points overall.")
    elif level in (2, 3):
        exp = {}
        for t in teams:
            mem = [r for r in act if r["team"] == t]
            exp[t] = {"total": sum(r["points"] for r in mem), "count": len(mem),
                      "top": max(mem, key=score)["name"] if mem else None,
                      "members": sorted(r["name"] for r in mem)}
        spec = ("Consider only records whose active value is \"yes\". Return a JSON object whose "
                f"keys are ALL team names that appear in the table ({team_list}). Each value "
                "must be an object with four fields: \"total\" (integer: total points of the "
                "team's active members), \"count\" (integer: number of active members), \"top\" "
                "(string: name of the team's active member with the most points, or null if the "
                "team has no active members), and \"members\" (array of the active members' "
                "names in alphabetical order).")
        if level == 3:
            exp = {"teams": exp, "inactive": sorted(r["name"] for r in recs if not r["active"])}
            spec = ("Consider only records whose active value is \"yes\" unless stated "
                    "otherwise. Return a JSON object with exactly two keys, \"teams\" and "
                    "\"inactive\". \"teams\" maps to an object whose keys are ALL team names that "
                    f"appear in the table ({team_list}); each value must be an object with four "
                    "fields: \"total\" (integer: total points of the team's active members), "
                    "\"count\" (integer: number of active members), \"top\" (string: name of the "
                    "team's active member with the most points, or null if the team has no "
                    "active members), and \"members\" (array of the active members' names in "
                    "alphabetical order). \"inactive\" maps to an array of the names of all "
                    "people whose active value is \"no\", in alphabetical order.")
    else:
        teams_exp = {}
        for t in teams:
            mem = [r for r in act if r["team"] == t]
            teams_exp[t] = {"score": sum(score(r) for r in mem),
                            "top": max(mem, key=score)["name"] if mem else None,
                            "members": sorted(r["name"] for r in mem)}
        exp = {"teams": teams_exp, "overall_top": max(act, key=score)["name"],
               "inactive_count": sum(1 for r in recs if not r["active"])}
        spec = ("Each person's score is points + bonus. Consider only records whose active "
                "value is \"yes\" unless stated otherwise. Return a JSON object with exactly "
                "three keys. \"teams\" maps to an object whose keys are ALL team names that "
                f"appear in the table ({team_list}); each value is an object with \"score\" "
                "(integer: sum of the scores of the team's active members, 0 if none), \"top\" "
                "(string: name of the team's active member with the highest score, or null if "
                "none) and \"members\" (array of the team's active members' names in "
                "alphabetical order). \"overall_top\" maps to the name of the active person "
                "with the highest score overall. \"inactive_count\" maps to the number of "
                "people (in the whole table) whose active value is \"no\".")
    q = intro + spec + " Output only the JSON object, with no extra text."
    return dict(question=q, answer=json.dumps(exp, sort_keys=True), answer_type="json",
                params=dict(level=level, records=recs, teams=teams))


# ------------------------------------------------------------ code reasoning
def _code_v3(rng, level):
    if level == 1:
        if rng.random() < 0.5:
            a, b, c, d = rng.randint(1, 9), rng.randint(1, 9), rng.randint(2, 4), rng.randint(0, 9)
            N = rng.randint(1000, 9999)
            return (f"def f(n):\n    if n <= 1:\n        return n + {a}\n    if n % 2 == 0:\n"
                    f"        return f(n // 2) + {b}\n    return f(n - 1) * {c} - {d}\n\n"
                    f"print(f({N}))")
        n0, m = rng.randint(1000, 99_999), rng.randint(3, 9)
        return (f"n = {n0}\nsteps = 0\nseen = []\nwhile n != 1 and steps < 45:\n"
                f"    if n % 2 == 0:\n        n = n // 2\n    else:\n        n = 3 * n + 1\n"
                f"    steps += 1\n    if n % {m} == 0:\n        seen.append(n)\n"
                f"print(steps, n, seen)")
    if level == 2:
        A, B, K = rng.randint(20, 30), rng.randint(25, 40), rng.randint(5, 11)
        R = rng.randint(0, K - 1)
        return (f"acc = 0\nfor i in range(1, {A}):\n    for j in range(i, {B}):\n"
                f"        if (i * j) % {K} == {R}:\n            acc += i - j\n"
                f"        elif (i + j) % {K} == 0:\n            acc += 2\nprint(acc)")
    if level == 3:
        xs = [rng.randint(1, 99) for _ in range(rng.randint(10, 14))]
        S, P, Q, M = rng.randint(30, 60), rng.randint(2, 7), rng.randint(2, 9), rng.randint(101, 499)
        return (f"xs = {xs}\nfor step in range({S}):\n    i = (step * {P}) % len(xs)\n"
                f"    xs[i] = (xs[i] * {Q} + xs[(i + 1) % len(xs)]) % {M}\nprint(xs)")
    A, Bc, C, M = rng.randint(2, 19), rng.randint(1, 99), rng.randint(2, 19), rng.randint(200, 999)
    N, K0 = rng.randint(80, 160), rng.randint(1, 199)
    return (f"def g(n, k):\n    if n == 0:\n        return k\n    if n % 3 == 0:\n"
            f"        return g(n - 1, (k * {A} + {Bc}) % {M})\n"
            f"    return g(n - 1, (k + n * {C}) % {M})\n\nprint(g({N}, {K0}))")


def gen_code_reasoning(rng, level):
    code = _code_v3(rng, level)
    out = run_code(code)
    assert "\n" not in out and "'" not in out and '"' not in out
    q = (f"What does the following Python 3 program print? Give the exact printed output only."
         f"\n\n```python\n{code}\n```")
    return dict(question=q, answer=out, answer_type="pyout", params=dict(code=code))


GENERATORS = {
    "arithmetic": gen_arithmetic, "algebra": gen_algebra, "probability": gen_probability,
    "number_theory": gen_number_theory, "logic": gen_logic, "boolean": gen_boolean,
    "string": gen_string, "combinatorics": gen_combinatorics, "sequence": gen_sequence,
    "instruction_following": gen_instruction_following,
    "structured_output": gen_structured_output, "code_reasoning": gen_code_reasoning,
}


def generate_dataset(split, seed, per_cell, exclude=None, version=GENERATOR_VERSION):
    """Generate per_cell questions for every (category, level) cell (seeded per cell)."""
    if version == 1:
        from mnm import benchmarks_v1
        gens = benchmarks_v1.GENERATORS
    elif version == 2:
        from mnm import benchmarks_v2
        gens = benchmarks_v2.GENERATORS
    elif version == 3:
        gens = GENERATORS
    else:
        raise ValueError(f"unknown generator version {version}")
    items = []
    for cat in CATEGORIES:
        for level in LEVELS:
            rng = random.Random(f"{seed}|{split}|{cat}|{level}")
            seen, k = set(), 0
            while k < per_cell:
                item = gens[cat](rng, level)
                if item["question"] in seen or item["question"] in (exclude or ()):
                    continue
                seen.add(item["question"])
                k += 1
                rec = dict(id=f"{split}-{CATEGORY_ABBR[cat]}-L{level}-{k:02d}", split=split,
                           category=cat, level=level, **item)
                if version != 1:
                    rec["generator_version"] = version
                items.append(rec)
    return items
