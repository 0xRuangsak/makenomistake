"""FROZEN v1 generators (used for datasets/pilot.jsonl only). Superseded by benchmarks.py (v2).

Every generator takes a ``random.Random`` instance and a difficulty level
(1 = easiest ... 4 = hardest) and returns a dict with:

    question     the exact question text shown to the model
    answer       the gold answer as a canonical string
    answer_type  how the answer is graded (see mnm.grading)
    params       the generating parameters (used by verify_benchmarks.py to
                 recompute the answer with independent code paths)

Gold answers are computed algorithmically, never by an LLM.
"""

from __future__ import annotations

import contextlib
import io
import itertools
import json
import math
import random
import re
from fractions import Fraction

CATEGORIES = [
    "arithmetic",
    "algebra",
    "probability",
    "number_theory",
    "logic",
    "boolean",
    "string",
    "combinatorics",
    "sequence",
    "instruction_following",
    "structured_output",
    "code_reasoning",
]
LEVELS = [1, 2, 3, 4]

NAMES = [
    "Alice", "Bruno", "Chen", "Dana", "Emeka", "Farah",
    "Gita", "Hugo", "Ivan", "Jun", "Kofi", "Lena",
]

WORDS = [
    "apple", "river", "candle", "orbit", "maple", "tiger", "violin", "ember",
    "garden", "pencil", "island", "copper", "meadow", "rocket", "silver",
    "anchor", "basket", "cactus", "dragon", "engine", "forest", "glacier",
    "harbor", "igloo", "jacket", "kettle", "lantern", "marble", "needle",
    "oyster", "pepper", "quartz", "ribbon", "saddle", "tunnel", "umbrella",
    "valley", "walnut", "yogurt", "zipper", "bridge", "castle", "desert",
    "falcon", "ginger", "hammer", "insect", "jungle", "kitten", "lemon",
    "mirror", "napkin", "olive", "planet", "rabbit", "shadow", "tomato",
    "velvet", "window", "almond", "button", "cookie", "dolphin", "eagle",
    "feather", "guitar", "helmet", "ivory", "jigsaw", "koala", "ladder",
    "magnet", "nectar", "onion", "parrot", "quiver", "raisin", "spider",
    "turnip", "urchin", "vessel", "wizard", "acorn", "beacon", "cobalt",
    "dagger", "elbow", "fossil", "goblet", "hollow", "index", "jewel",
    "kernel", "locket", "mitten", "nickel", "otter", "puzzle", "rudder",
    "sprout", "thimble", "unicorn", "vortex", "wagon", "arrow", "bucket",
    "cherry", "domino", "easel", "fiddle", "gravel", "hornet", "inkwell",
]
VOWELS = set("aeiou")
TEAMS = ["Red", "Blue", "Green", "Gold"]


def _signed(n: int) -> str:
    return f"+ {n}" if n >= 0 else f"- {abs(n)}"


def _lin_term(coef: int, var: str, first: bool) -> str:
    """Format coef*var for a linear expression; first term keeps its sign inline."""
    mag = "" if abs(coef) == 1 else str(abs(coef))
    if first:
        return f"{'-' if coef < 0 else ''}{mag}{var}"
    return f"{'-' if coef < 0 else '+'} {mag}{var}"


# ---------------------------------------------------------------- arithmetic
def gen_arithmetic(rng: random.Random, level: int) -> dict:
    da, db = {1: (3, 2), 2: (4, 3), 3: (5, 4), 4: (6, 6)}[level]
    a = rng.randint(10 ** (da - 1), 10 ** da - 1)
    b = rng.randint(10 ** (db - 1), 10 ** db - 1)
    q = f"Compute {a} × {b}. Give your answer as an integer."
    return dict(question=q, answer=str(a * b), answer_type="int", params=dict(a=a, b=b))


# ------------------------------------------------------------------- algebra
def gen_algebra(rng: random.Random, level: int) -> dict:
    if level == 1:
        while True:
            x = rng.randint(-20, 20)
            if x not in (0, 1):
                break
        a = rng.randint(2, 12)
        b = rng.choice([i for i in range(-60, 61) if i != 0])
        c = a * x + b
        q = f"Solve for x: {a}x {_signed(b)} = {c}. Give x as an integer."
        return dict(question=q, answer=str(x), answer_type="int",
                    params=dict(kind="lin1", a=a, b=b, c=c))
    if level == 2:
        while True:
            x = rng.randint(-30, 30)
            a, c = rng.randint(2, 19), rng.randint(2, 19)
            if a != c and x not in (0, 1):
                break
        b = rng.randint(-90, 90)
        d = (a - c) * x + b
        q = (f"Solve for x: {a}x {_signed(b)} = {c}x {_signed(d)}. "
             f"Give x as an integer.")
        return dict(question=q, answer=str(x), answer_type="int",
                    params=dict(kind="lin2", a=a, b=b, c=c, d=d))
    n = 2 if level == 3 else 3
    span = 9 if level == 3 else 6
    sol_span = 15 if level == 3 else 10
    names = ["x", "y", "z"][:n]
    while True:
        M = [[rng.choice([v for v in range(-span, span + 1) if v != 0]) for _ in range(n)]
             for _ in range(n)]
        if _det(M) != 0:
            break
    sol = [rng.randint(-sol_span, sol_span) for _ in range(n)]
    rhs = [sum(M[i][j] * sol[j] for j in range(n)) for i in range(n)]
    lines = []
    for i in range(n):
        terms = [_lin_term(M[i][j], names[j], j == 0) for j in range(n)]
        lines.append(" ".join(terms) + f" = {rhs[i]}")
    var_list = ", ".join(names)
    example = "3,-4" if n == 2 else "3,-4,7"
    q = ("Solve the system of equations:\n" + "\n".join(lines) +
         f"\nGive the values of {var_list} as integers separated by commas, "
         f"in the order {var_list} (for example: {example}).")
    return dict(question=q, answer=",".join(map(str, sol)), answer_type="intlist",
                params=dict(kind=f"sys{n}", M=M, rhs=rhs))


def _det(M):
    n = len(M)
    if n == 2:
        return M[0][0] * M[1][1] - M[0][1] * M[1][0]
    return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))


# --------------------------------------------------------------- probability
def gen_probability(rng: random.Random, level: int) -> dict:
    fmt = "Give your answer as a fraction in lowest terms (for example: 3/8)."
    if level == 1:
        r, b, g = (rng.randint(2, 9) for _ in range(3))
        color = rng.choice(["red", "blue", "green"])
        k = dict(red=r, blue=b, green=g)[color]
        p = Fraction(k, r + b + g)
        q = (f"A bag contains {r} red, {b} blue, and {g} green marbles. One marble is "
             f"drawn at random. What is the probability that it is {color}? {fmt}")
        return dict(question=q, answer=_frac(p), answer_type="fraction",
                    params=dict(kind="bag1", r=r, b=b, g=g, color=color))
    if level == 2:
        s = rng.randint(3, 11)
        mode = rng.choice(["equal", "atleast", "atmost"])
        outcomes = list(itertools.product(range(1, 7), repeat=2))
        if mode == "equal":
            cnt = sum(1 for o in outcomes if sum(o) == s)
            phrase = f"exactly {s}"
        elif mode == "atleast":
            cnt = sum(1 for o in outcomes if sum(o) >= s)
            phrase = f"at least {s}"
        else:
            cnt = sum(1 for o in outcomes if sum(o) <= s)
            phrase = f"at most {s}"
        q = (f"Two fair six-sided dice are rolled. What is the probability that the sum "
             f"of the two numbers shown is {phrase}? {fmt}")
        return dict(question=q, answer=_frac(Fraction(cnt, 36)), answer_type="fraction",
                    params=dict(kind="dice2", s=s, mode=mode))
    if level == 3:
        r, b = rng.randint(3, 8), rng.randint(3, 8)
        k = 3
        j = rng.randint(1, 2)
        p = Fraction(math.comb(r, j) * math.comb(b, k - j), math.comb(r + b, k))
        q = (f"A bag contains {r} red marbles and {b} blue marbles. Three marbles are "
             f"drawn at random without replacement. What is the probability that exactly "
             f"{j} of the three drawn marbles {'is' if j == 1 else 'are'} red? {fmt}")
        return dict(question=q, answer=_frac(p), answer_type="fraction",
                    params=dict(kind="hyper", r=r, b=b, k=k, j=j))
    s = rng.randint(8, 20)
    cnt = sum(1 for o in itertools.product(range(1, 7), repeat=4) if sum(o) == s)
    q = (f"Four fair six-sided dice are rolled. What is the probability that the sum of "
         f"the four numbers shown is exactly {s}? {fmt}")
    return dict(question=q, answer=_frac(Fraction(cnt, 6 ** 4)), answer_type="fraction",
                params=dict(kind="dice4", s=s))


def _frac(p: Fraction) -> str:
    return f"{p.numerator}/{p.denominator}" if p.denominator != 1 else str(p.numerator)


# ------------------------------------------------------------- number theory
def gen_number_theory(rng: random.Random, level: int) -> dict:
    if level == 1:
        g = rng.randint(6, 60)
        while True:
            m, n = rng.randint(11, 160), rng.randint(11, 160)
            if m % n and n % m:  # neither divides the other (avoids trivial items)
                break
        a, b = g * m, g * n
        q = (f"What is the greatest common divisor of {a} and {b}? "
             f"Give your answer as an integer.")
        return dict(question=q, answer=str(math.gcd(a, b)), answer_type="int",
                    params=dict(kind="gcd", a=a, b=b))
    if level == 2:
        while True:
            a, b = rng.randint(12, 240), rng.randint(12, 240)
            if a % b and b % a and math.gcd(a, b) > 1:
                break
        q = (f"What is the least common multiple of {a} and {b}? "
             f"Give your answer as an integer.")
        return dict(question=q, answer=str(a * b // math.gcd(a, b)), answer_type="int",
                    params=dict(kind="lcm", a=a, b=b))
    if level == 3:
        while True:
            a, e, m = rng.randint(3, 40), rng.randint(25, 250), rng.randint(11, 97)
            if a % m not in (0, 1, m - 1):  # exclude trivially reducible bases
                break
        q = (f"What is the remainder when {a}^{e} (that is, {a} raised to the power {e}) "
             f"is divided by {m}? Give your answer as an integer.")
        return dict(question=q, answer=str(pow(a, e, m)), answer_type="int",
                    params=dict(kind="powmod", a=a, e=e, m=m))
    while True:
        n = rng.randint(1000, 30000)
        if _num_divisors(n) >= 12:
            break
    q = (f"What is the sum of all positive divisors of {n} (including 1 and {n} itself)? "
         f"Give your answer as an integer.")
    return dict(question=q, answer=str(_sigma(n)), answer_type="int",
                params=dict(kind="sigma", n=n))


def _factor(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def _num_divisors(n):
    return math.prod(e + 1 for e in _factor(n).values())


def _sigma(n):
    return math.prod((p ** (e + 1) - 1) // (p - 1) for p, e in _factor(n).items())


# --------------------------------------------------------------------- logic
def _clue_holds(clue, pos):
    t = clue[0]
    if t == "left_of":
        return pos[clue[1]] < pos[clue[2]]
    if t == "imm_left":
        return pos[clue[1]] + 1 == pos[clue[2]]
    if t == "adjacent":
        return abs(pos[clue[1]] - pos[clue[2]]) == 1
    if t == "not_adjacent":
        return abs(pos[clue[1]] - pos[clue[2]]) != 1
    if t == "at":
        return pos[clue[1]] == clue[2]
    if t == "not_at":
        return pos[clue[1]] != clue[2]
    if t == "end":
        return pos[clue[1]] in (1, clue[2])
    if t == "gap1":
        return abs(pos[clue[1]] - pos[clue[2]]) == 2
    raise ValueError(t)


def _clue_text(clue):
    t = clue[0]
    if t == "left_of":
        return f"{clue[1]} is somewhere to the left of {clue[2]}."
    if t == "imm_left":
        return f"{clue[1]} is immediately to the left of {clue[2]}."
    if t == "adjacent":
        return f"{clue[1]} and {clue[2]} are standing next to each other."
    if t == "not_adjacent":
        return f"{clue[1]} and {clue[2]} are not standing next to each other."
    if t == "at":
        return f"{clue[1]} is in position {clue[2]}."
    if t == "not_at":
        return f"{clue[1]} is not in position {clue[2]}."
    if t == "end":
        return f"{clue[1]} is at one of the two ends of the line."
    if t == "gap1":
        return f"There is exactly one person standing between {clue[1]} and {clue[2]}."
    raise ValueError(t)


def _solutions(people, clues):
    n = len(people)
    out = []
    for perm in itertools.permutations(people):
        pos = {p: i + 1 for i, p in enumerate(perm)}
        if all(_clue_holds(c, pos) for c in clues):
            out.append(perm)
    return out


def gen_logic(rng: random.Random, level: int) -> dict:
    n = {1: 3, 2: 4, 3: 5, 4: 6}[level]
    people = rng.sample(NAMES, n)
    order = people[:]
    rng.shuffle(order)
    pos = {p: i + 1 for i, p in enumerate(order)}
    ask_pos = rng.randint(1, n)
    answer = order[ask_pos - 1]

    def random_true_clue():
        while True:
            t = rng.choice(["left_of", "imm_left", "adjacent", "not_adjacent",
                            "not_at", "end", "gap1", "left_of", "not_at"])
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
    # at most one direct placement clue, never for the asked position
    if level >= 3 and rng.random() < 0.5:
        cand = [p for p in people if pos[p] != ask_pos]
        x = rng.choice(cand)
        clues.append(("at", x, pos[x]))
    for _ in range(500):
        sols = _solutions(people, clues)
        if len(sols) == 1:
            break
        c = random_true_clue()
        if c not in clues:
            clues.append(c)
    assert len(_solutions(people, clues)) == 1
    # prune redundant clues to keep the puzzle tight
    i = 0
    rng.shuffle(clues)
    while i < len(clues):
        trial = clues[:i] + clues[i + 1:]
        if len(_solutions(people, trial)) == 1:
            clues = trial
        else:
            i += 1
    roster = ", ".join(sorted(people))
    body = "\n".join(f"- {_clue_text(c)}" for c in clues)
    q = (f"{n} people ({roster}) stand in a single line, in positions numbered 1 to {n} "
         f"from left to right. Each position holds exactly one person. Clues:\n{body}\n"
         f"Who is in position {ask_pos}? Give only the person's name.")
    return dict(question=q, answer=answer, answer_type="name",
                params=dict(people=people, clues=[list(c) for c in clues],
                            ask_pos=ask_pos))


# ------------------------------------------------------------------- boolean
def _rand_expr(rng, vars_, n_ops):
    """Random fully-parenthesised boolean expression tree with n_ops binary ops."""
    if n_ops == 0:
        leaf = rng.choice(vars_)
        return ("not", ("var", leaf)) if rng.random() < 0.3 else ("var", leaf)
    left_ops = rng.randint(0, n_ops - 1)
    op = rng.choice(["and", "or", "xor", "and", "or"])
    node = (op, _rand_expr(rng, vars_, left_ops), _rand_expr(rng, vars_, n_ops - 1 - left_ops))
    if rng.random() < 0.2:
        node = ("not", node)
    return node


def _expr_text(e, top=True):
    if e[0] == "var":
        return e[1]
    if e[0] == "not":
        inner = _expr_text(e[1], top=False)
        return f"NOT {inner}"
    s = f"{_expr_text(e[1], False)} {e[0].upper()} {_expr_text(e[2], False)}"
    return s if top else f"({s})"


def _expr_eval(e, env):
    if e[0] == "var":
        return env[e[1]]
    if e[0] == "not":
        return not _expr_eval(e[1], env)
    a, b = _expr_eval(e[1], env), _expr_eval(e[2], env)
    return {"and": a and b, "or": a or b, "xor": a != b}[e[0]]


def gen_boolean(rng: random.Random, level: int) -> dict:
    nv, n_ops = {1: (3, 3), 2: (4, 5), 3: (3, 4), 4: (4, 6)}[level]
    vars_ = ["A", "B", "C", "D"][:nv]
    legend = ("NOT, AND, OR and XOR have their usual meanings (XOR is true when exactly "
              "one of its two inputs is true). NOT applies only to the variable or "
              "parenthesised group immediately after it.")
    while True:
        e = _rand_expr(rng, vars_, n_ops)
        text = _expr_text(e)
        if set(re.findall(r"\b[A-D]\b", text)) != set(vars_):
            continue  # every declared variable must occur in the expression
        if level <= 2:
            env = {v: rng.random() < 0.5 for v in vars_}
            val = _expr_eval(e, env)
            assign = ", ".join(f"{v} = {env[v]}" for v in vars_)
            q = (f"Let {assign}. Evaluate the boolean expression:\n{text}\n{legend} "
                 f"Answer True or False.")
            return dict(question=q, answer=str(val), answer_type="bool",
                        params=dict(expr=text, env=env))
        count = sum(1 for bits in itertools.product([False, True], repeat=nv)
                    if _expr_eval(e, dict(zip(vars_, bits))))
        if count in (0, 2 ** nv):
            continue
        q = (f"Consider the boolean expression:\n{text}\n{legend} Each of the "
             f"{nv} variables ({', '.join(vars_)}) can be True or False, giving "
             f"{2 ** nv} possible assignments. For how many of these assignments is the "
             f"expression True? Give your answer as an integer.")
        return dict(question=q, answer=str(count), answer_type="int",
                    params=dict(expr=text, vars=vars_))


# -------------------------------------------------------------------- string
def _rand_letters(rng, n, alphabet="abcdefghijklmnopqrstuvwxyz"):
    return "".join(rng.choice(alphabet) for _ in range(n))


def gen_string(rng: random.Random, level: int) -> dict:
    if level == 1:
        s = _rand_letters(rng, 9)
        q = (f"Reverse the string \"{s}\" (write its characters in the opposite order). "
             f"Give only the resulting string.")
        return dict(question=q, answer=s[::-1], answer_type="str",
                    params=dict(kind="reverse", s=s))
    if level == 2:
        alphabet = "".join(rng.sample("abcdefghijklmnopqrstuvwxyz", 6))
        s = _rand_letters(rng, 48, alphabet)
        ch = rng.choice(alphabet)
        q = (f"How many times does the letter \"{ch}\" appear in the string \"{s}\"? "
             f"Give your answer as an integer.")
        return dict(question=q, answer=str(s.count(ch)), answer_type="int",
                    params=dict(kind="count", s=s, ch=ch))
    if level == 3:
        s = _rand_letters(rng, 15)
        out = s[::-1][::2]
        q = (f"Take the string \"{s}\". First reverse it. Then, from the reversed string, "
             f"keep only the characters in odd-numbered positions (the 1st, 3rd, 5th, ... "
             f"characters) and discard the rest. Give only the resulting string.")
        return dict(question=q, answer=out, answer_type="str",
                    params=dict(kind="rev_odd", s=s))
    s = _rand_letters(rng, 12)
    k = rng.randint(2, 9)
    shifted = "".join(chr((ord(c) - 97 + k) % 26 + 97) for c in s)
    out = "".join(c.upper() if c in VOWELS else c for c in shifted[::-1])
    q = (f"Apply these steps, in order, to the string \"{s}\":\n"
         f"1. Replace every letter by the letter {k} positions later in the alphabet, "
         f"wrapping around from z back to a (so with a shift of 2, y becomes a).\n"
         f"2. Reverse the resulting string.\n"
         f"3. Convert every vowel (a, e, i, o, u) in it to uppercase; leave all other "
         f"letters lowercase.\nGive only the final string.")
    return dict(question=q, answer=out, answer_type="str",
                params=dict(kind="caesar_rev_vowels", s=s, k=k))


# ------------------------------------------------------------- combinatorics
def gen_combinatorics(rng: random.Random, level: int) -> dict:
    if level == 1:
        n, k = rng.randint(8, 16), rng.randint(3, 6)
        q = (f"In how many different ways can a committee of {k} people be chosen from a "
             f"group of {n} people? (The order of selection does not matter.) Give your "
             f"answer as an integer.")
        return dict(question=q, answer=str(math.comb(n, k)), answer_type="int",
                    params=dict(kind="comb", n=n, k=k))
    if level == 2:
        while True:
            letters = rng.sample("ABCDEFGHKLMNPRST", 4)
            counts = [rng.randint(1, 3) for _ in letters]
            if 7 <= sum(counts) <= 9 and max(counts) >= 2:
                break
        word = "".join(l * c for l, c in zip(letters, counts))
        word = "".join(rng.sample(word, len(word)))
        total = math.factorial(len(word))
        for c in counts:
            total //= math.factorial(c)
        q = (f"How many distinct arrangements (orderings) of all the letters in \"{word}\" "
             f"are there? Arrangements that look identical count once. Give your answer as "
             f"an integer.")
        return dict(question=q, answer=str(total), answer_type="int",
                    params=dict(kind="multiset", word=word))
    if level == 3:
        a, b = rng.randint(4, 7), rng.randint(4, 7)
        p, qy = rng.randint(1, a - 1), rng.randint(1, b - 1)
        total = math.comb(a + b, a) - math.comb(p + qy, p) * math.comb(a - p + b - qy, a - p)
        q = (f"A path on a grid starts at the point (0, 0) and ends at the point ({a}, {b}). "
             f"Each step moves exactly one unit right (increasing the first coordinate by 1) "
             f"or one unit up (increasing the second coordinate by 1). How many such paths "
             f"do not pass through the point ({p}, {qy})? Give your answer as an integer.")
        return dict(question=q, answer=str(total), answer_type="int",
                    params=dict(kind="paths", a=a, b=b, p=p, q=qy))
    while True:
        N = rng.randint(1000, 9999)
        x, y, z = rng.sample(range(3, 14), 3)
        if math.gcd(x, y) == 1 or rng.random() < 0.5:
            break
    cnt = sum(1 for i in range(1, N + 1) if (i % x == 0 or i % y == 0) and i % z != 0)
    q = (f"How many integers from 1 to {N} (inclusive) are divisible by {x} or by {y} "
         f"(or both), but are not divisible by {z}? Give your answer as an integer.")
    return dict(question=q, answer=str(cnt), answer_type="int",
                params=dict(kind="incl_excl", N=N, x=x, y=y, z=z))


# ------------------------------------------------------------------ sequence
def gen_sequence(rng: random.Random, level: int) -> dict:
    if level == 1:
        a0 = rng.randint(-20, 60)
        d = rng.choice([v for v in range(-13, 18) if v not in (0, 1)])
        terms = [a0 + i * d for i in range(5)]
        q = (f"What is the next term of the sequence {', '.join(map(str, terms))}, ...? "
             f"Give your answer as an integer.")
        return dict(question=q, answer=str(a0 + 5 * d), answer_type="int",
                    params=dict(kind="arith", terms=terms))
    if level == 2:
        a, b, c = rng.randint(1, 5), rng.randint(-9, 9), rng.randint(-20, 20)
        f = lambda n: a * n * n + b * n + c  # noqa: E731
        terms = [f(n) for n in range(1, 7)]
        q = (f"The sequence {', '.join(map(str, terms))}, ... follows a fixed pattern in "
             f"which the differences between consecutive terms increase by the same amount "
             f"each time. What is the next term? Give your answer as an integer.")
        return dict(question=q, answer=str(f(7)), answer_type="int",
                    params=dict(kind="quad", terms=terms))
    if level == 3:
        a1, a2 = rng.randint(-5, 9), rng.randint(-5, 9)
        p, qq = rng.randint(1, 3), rng.choice([-2, -1, 1, 2])
        target = rng.randint(9, 12)
        seq = [a1, a2]
        while len(seq) < target:
            seq.append(p * seq[-1] + qq * seq[-2])
        rule = (f"a(n) = {'' if p == 1 else str(p) + '·'}a(n-1) "
                f"{'+' if qq > 0 else '-'} {'' if abs(qq) == 1 else str(abs(qq)) + '·'}a(n-2)")
        q = (f"A sequence is defined by a(1) = {a1}, a(2) = {a2}, and {rule} for n ≥ 3. "
             f"What is a({target})? Give your answer as an integer.")
        return dict(question=q, answer=str(seq[-1]), answer_type="int",
                    params=dict(kind="linrec", a1=a1, a2=a2, p=p, q=qq, target=target))
    a1 = rng.randint(10, 99)
    target = rng.randint(12, 16)
    seq = [a1]
    while len(seq) < target:
        seq.append(seq[-1] + sum(int(ch) for ch in str(seq[-1])))
    q = (f"A sequence starts with a(1) = {a1}. Each later term is the previous term plus "
         f"the sum of the decimal digits of the previous term (for example, after 47 comes "
         f"47 + 4 + 7 = 58). What is a({target})? Give your answer as an integer.")
    return dict(question=q, answer=str(seq[-1]), answer_type="int",
                params=dict(kind="digitsum", a1=a1, target=target))


# ----------------------------------------------------- instruction following
def gen_instruction_following(rng: random.Random, level: int) -> dict:
    if level == 1:
        ws = rng.sample(WORDS, 6)
        out = ",".join(sorted(ws))
        q = (f"Here are six words: {', '.join(ws)}. Write them in alphabetical order, "
             f"separated by commas with no spaces. Output nothing else.")
        return dict(question=q, answer=out, answer_type="str",
                    params=dict(kind="sort", words=ws))
    if level == 2:
        while True:
            ws = rng.sample(WORDS, 8)
            keep = [w for w in ws if len(w) >= 6]
            if 2 <= len(keep) <= 6:
                break
        out = "-".join(w.upper() for w in sorted(keep, reverse=True))
        q = (f"Here is a list of words: {', '.join(ws)}. Keep only the words that have at "
             f"least 6 letters. Write the kept words in reverse alphabetical order (Z to A), "
             f"in uppercase, joined by hyphens with no spaces. Output nothing else.")
        return dict(question=q, answer=out, answer_type="str",
                    params=dict(kind="filter_rev_upper", words=ws))
    if level == 3:
        while True:
            ws = rng.sample(WORDS, 10)
            letter = rng.choice("aeinort")
            keep = [w for w in ws if letter in w]
            if 3 <= len(keep) <= 7:
                break
        keep.sort(key=lambda w: (len(w), w))
        out = ";".join(f"{i}:{w}" for i, w in enumerate(keep, 1))
        q = (f"Here is a list of words: {', '.join(ws)}. Keep only the words that contain "
             f"the letter \"{letter}\". Sort the kept words from shortest to longest; break "
             f"ties between words of equal length alphabetically. Number them starting from "
             f"1 and output them on a single line in the format 1:word;2:word;3:word "
             f"(no spaces). Output nothing else.")
        return dict(question=q, answer=out, answer_type="str",
                    params=dict(kind="filter_len_number", words=ws, letter=letter))
    while True:
        ws = rng.sample(WORDS, 12)
        keep = [w for w in ws if w[0] not in VOWELS]
        prefixes = sorted({w[:3].upper() for w in keep}, reverse=True)
        if len(prefixes) >= 5:
            break
    out = "+".join(prefixes)
    q = (f"Here is a list of words: {', '.join(ws)}. Follow these instructions exactly:\n"
         f"1. Remove every word that starts with a vowel (a, e, i, o, u).\n"
         f"2. Replace each remaining word by its first three letters, in uppercase.\n"
         f"3. Remove duplicates, so that each three-letter string appears only once.\n"
         f"4. Sort the strings in reverse alphabetical order (Z to A).\n"
         f"5. Join them with plus signs (+) and no spaces.\nOutput only the final line.")
    return dict(question=q, answer=out, answer_type="str",
                params=dict(kind="prefix_pipeline", words=ws))


# --------------------------------------------------------- structured output
def gen_structured_output(rng: random.Random, level: int) -> dict:
    n_rec, n_team = {1: (4, 2), 2: (6, 3), 3: (8, 3), 4: (10, 3)}[level]
    while True:
        names = rng.sample(NAMES, n_rec)
        teams = rng.sample(TEAMS, n_team)
        recs = [dict(name=nm, team=teams[i % n_team], points=rng.randint(3, 97))
                for i, nm in enumerate(names)]
        rng.shuffle(recs)
        for r in recs:
            r["active"] = rng.random() < 0.65
        if level == 4 and (not any(r["active"] for r in recs)):
            continue
        if level >= 3:
            ok = True
            pool = [r for r in recs if (r["active"] or level == 3)]
            if level == 3:
                for t in teams:
                    pts = [r["points"] for r in recs if r["team"] == t]
                    if pts.count(max(pts)) > 1:
                        ok = False
            else:
                pts = [r["points"] for r in pool]
                if pts.count(max(pts)) > 1:
                    ok = False
            if not ok:
                continue
        break
    if level == 4:
        table = "\n".join(f"{r['name']} | {r['team']} | {r['points']} | "
                          f"{'yes' if r['active'] else 'no'}" for r in recs)
        header = "name | team | points | active"
    else:
        table = "\n".join(f"{r['name']} | {r['team']} | {r['points']}" for r in recs)
        header = "name | team | points"
    intro = f"Here is a table of records:\n{header}\n{table}\n"
    if level == 1:
        exp = {t: sum(r["points"] for r in recs if r["team"] == t) for t in teams}
        spec = ("Return a JSON object whose keys are the team names and whose values are the "
                "total points of each team's members (as integers).")
    elif level == 2:
        exp = {t: {"total": sum(r["points"] for r in recs if r["team"] == t),
                   "count": sum(1 for r in recs if r["team"] == t)} for t in teams}
        spec = ("Return a JSON object whose keys are the team names. Each value must be an "
                "object with two integer fields: \"total\" (the team's total points) and "
                "\"count\" (the number of members in the team).")
    elif level == 3:
        exp = {}
        for t in teams:
            mem = [r for r in recs if r["team"] == t]
            top = max(mem, key=lambda r: r["points"])
            exp[t] = {"total": sum(r["points"] for r in mem), "top": top["name"],
                      "members": sorted(r["name"] for r in mem)}
        spec = ("Return a JSON object whose keys are the team names. Each value must be an "
                "object with three fields: \"total\" (integer: the team's total points), "
                "\"top\" (string: the name of the team member with the most points), and "
                "\"members\" (array of the team members' names in alphabetical order).")
    else:
        act = [r for r in recs if r["active"]]
        exp = {"teams": {t: {"total": sum(r["points"] for r in act if r["team"] == t),
                             "members": sorted(r["name"] for r in act if r["team"] == t)}
                         for t in teams},
               "overall_top": max(act, key=lambda r: r["points"])["name"]}
        spec = ("Consider only records whose active value is \"yes\". Return a JSON object "
                "with exactly two keys. The key \"teams\" maps to an object whose keys are "
                "ALL team names that appear in the table (" + ", ".join(sorted(teams)) + "); "
                "each value is an object with \"total\" (integer: total points of that "
                "team's active members, 0 if none) and \"members\" (array of that team's "
                "active members' names in alphabetical order, empty if none). The key "
                "\"overall_top\" maps to the name (string) of the active person with the "
                "most points overall.")
    q = intro + spec + " Output only the JSON object, with no extra text."
    return dict(question=q, answer=json.dumps(exp, sort_keys=True), answer_type="json",
                params=dict(level=level, records=recs, teams=teams))


# ------------------------------------------------------------ code reasoning
def _code_templates(rng, level):
    if level == 1:
        if rng.random() < 0.5:
            a, b, c = rng.randint(1, 6), rng.randint(9, 16), rng.randint(2, 9)
            return (f"total = 0\nfor i in range({a}, {b}):\n    total += i * {c}\n"
                    f"print(total)")
        x, y, n = rng.randint(2, 9), rng.randint(3, 11), rng.randint(4, 7)
        return (f"x = {x}\nfor _ in range({n}):\n    x = x + {y}\n    if x % 2 == 0:\n"
                f"        x = x // 2\nprint(x)")
    if level == 2:
        if rng.random() < 0.5:
            nums = [rng.randint(1, 40) for _ in range(7)]
            k, r, m, d = rng.randint(3, 5), 0, rng.randint(2, 4), rng.randint(1, 5)
            r = rng.randint(0, k - 1)
            return (f"nums = {nums}\nresult = []\nfor n in nums:\n    if n % {k} == {r}:\n"
                    f"        result.append(n * {m})\n    else:\n"
                    f"        result.append(n - {d})\nprint(sum(result))")
        words = rng.sample(WORDS, 5)
        t = rng.randint(4, 6)
        return (f"words = {words}\ncount = 0\nfor w in words:\n    if len(w) > {t}:\n"
                f"        count += len(w)\n    else:\n        count -= 1\nprint(count)")
    if level == 3:
        if rng.random() < 0.5:
            s = _rand_letters(rng, 8)
            return (f"s = \"{s}\"\nout = \"\"\nfor i, ch in enumerate(s):\n"
                    f"    if i % 2 == 0:\n        out = out + ch.upper()\n    else:\n"
                    f"        out = ch + out\nprint(out)")
        n, m = rng.randint(3, 5), rng.randint(3, 5)
        k = rng.randint(2, 4)
        return (f"grid = [[(r * {k} + c) % 7 for c in range({m})] for r in range({n})]\n"
                f"best = 0\nfor row in grid:\n    s = sum(row)\n    if s > best:\n"
                f"        best = s\nprint(best, sum(grid[-1]), grid[1][2])")
    if rng.random() < 0.5:
        a, b, c, d = rng.randint(1, 4), rng.randint(1, 5), rng.randint(2, 3), rng.randint(0, 4)
        N = rng.randint(13, 30)
        return (f"def f(n):\n    if n <= 1:\n        return n + {a}\n    if n % 2 == 0:\n"
                f"        return f(n // 2) + {b}\n    return f(n - 1) * {c} - {d}\n\n"
                f"print(f({N}))")
    n0, m = rng.randint(20, 90), rng.randint(5, 9)
    return (f"n = {n0}\nsteps = 0\nseen = []\nwhile n != 1 and steps < 12:\n"
            f"    if n % 2 == 0:\n        n = n // 2\n    else:\n        n = 3 * n + 1\n"
            f"    steps += 1\n    if n % {m} == 0:\n        seen.append(n)\n"
            f"print(steps, n, seen)")


def run_code(code: str) -> str:
    buf = io.StringIO()
    env = {"__builtins__": {"print": print, "range": range, "sum": sum,
                            "len": len, "enumerate": enumerate}}
    with contextlib.redirect_stdout(buf):
        exec(code, env)  # single namespace so recursive functions resolve
    return buf.getvalue().strip()


def gen_code_reasoning(rng: random.Random, level: int) -> dict:
    code = _code_templates(rng, level)
    out = run_code(code)
    assert "\n" not in out and "'" not in out and '"' not in out
    q = (f"What does the following Python 3 program print? Give the exact printed output "
         f"only.\n\n```python\n{code}\n```")
    return dict(question=q, answer=out, answer_type="str", params=dict(code=code))


GENERATORS = {
    "arithmetic": gen_arithmetic,
    "algebra": gen_algebra,
    "probability": gen_probability,
    "number_theory": gen_number_theory,
    "logic": gen_logic,
    "boolean": gen_boolean,
    "string": gen_string,
    "combinatorics": gen_combinatorics,
    "sequence": gen_sequence,
    "instruction_following": gen_instruction_following,
    "structured_output": gen_structured_output,
    "code_reasoning": gen_code_reasoning,
}

CATEGORY_ABBR = {
    "arithmetic": "ari", "algebra": "alg", "probability": "pro", "number_theory": "nth",
    "logic": "log", "boolean": "boo", "string": "str", "combinatorics": "com",
    "sequence": "seq", "instruction_following": "ins", "structured_output": "jso",
    "code_reasoning": "cod",
}


def generate_dataset(split: str, seed: int, per_cell: int,
                     exclude: set | None = None) -> list[dict]:
    """Generate per_cell questions for every (category, level) cell.

    Each cell uses its own RNG seeded from (seed, category, level) so that the
    dataset is reproducible and adding a category does not perturb the others.
    """
    items = []
    for cat in CATEGORIES:
        for level in LEVELS:
            cell_seed = f"{seed}|{split}|{cat}|{level}"
            rng = random.Random(cell_seed)
            seen = set()
            k = 0
            while k < per_cell:
                item = GENERATORS[cat](rng, level)
                if item["question"] in seen or item["question"] in (exclude or ()):
                    continue  # no duplicates within a split or across splits
                seen.add(item["question"])
                k += 1
                items.append(dict(
                    id=f"{split}-{CATEGORY_ABBR[cat]}-L{level}-{k:02d}",
                    split=split, category=cat, level=level, **item))
    return items
