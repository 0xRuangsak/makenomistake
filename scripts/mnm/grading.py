"""Deterministic answer normalisation and grading (pre-registered rules).

Primary rule: a response is correct iff its submitted ``answer`` string,
after the type-specific normalisation below, equals the gold answer.
Unparseable answers are graded incorrect (a formatting failure is a mistake).

Normalisation shared by all types: strip surrounding whitespace; strip one
layer of matching surrounding quotes/backticks; strip a single trailing period
for non-string types.

Type-specific rules: int (separators/trailing period tolerated), intlist (all
integers in order), fraction (value equality), bool, name (case-insensitive),
namelist (alphabetic tokens in order, case-insensitive), str (exact,
case-sensitive), json (object equality), pyout (printed Python output compared
token-wise: numbers, words and punctuation in order, whitespace ignored).
"""

from __future__ import annotations

import json
import re
from fractions import Fraction

_QUOTES = [('"', '"'), ("'", "'"), ("`", "`"), ("“", "”")]


def _strip_wrapping(s: str) -> str:
    s = s.strip()
    if s.startswith("```") and s.endswith("```") and len(s) >= 6:
        s = s[3:-3]
        s = re.sub(r"^[a-zA-Z]+\n", "", s)  # drop a language tag line
        s = s.strip()
    for lq, rq in _QUOTES:
        if len(s) >= 2 and s.startswith(lq) and s.endswith(rq):
            s = s[len(lq):-len(rq)].strip()
            break
    return s


def _parse_int(s: str):
    t = _strip_wrapping(s).rstrip(".").strip()
    t = t.replace(",", "").replace("_", "").replace(" ", "").replace("\u2212", "-")
    t = t.lstrip("+")
    return int(t) if re.fullmatch(r"-?\d+", t) else None


def _parse_intlist(s: str):
    t = _strip_wrapping(s).replace("\u2212", "-")
    nums = re.findall(r"-?\d+", t)
    return [int(n) for n in nums] if nums else None


def _parse_fraction(s: str):
    t = _strip_wrapping(s).rstrip(".").strip().replace(" ", "").replace("\u2212", "-")
    m = re.fullmatch(r"\\d?frac\{(-?\d+)\}\{(\d+)\}", t)
    if m:
        t = f"{m.group(1)}/{m.group(2)}"
    if re.fullmatch(r"-?\d+(/\d+)?", t):
        try:
            return Fraction(t)
        except ZeroDivisionError:
            return None
    return None


def _parse_bool(s: str):
    t = _strip_wrapping(s).rstrip(".").strip().lower()
    return {"true": True, "false": False}.get(t)


def _parse_name(s: str):
    t = _strip_wrapping(s).rstrip(".").strip()
    return t.lower() if t else None


def _parse_str(s: str):
    t = _strip_wrapping(s)
    return t if t else None


def _parse_json(s: str):
    t = _strip_wrapping(s)
    try:
        return json.loads(t)
    except (json.JSONDecodeError, ValueError):
        return None


def _parse_namelist(s: str):
    names = re.findall(r"[A-Za-z]+", _strip_wrapping(s))
    return [n.lower() for n in names] if names else None


def _pyout_tokens(s: str):
    """Tokenise printed Python output so that '[1, 2]' == '[1,2]' but '12 2' != '122'."""
    return re.findall(r"-?\d+|[A-Za-z_]+|[^\s\w]", s)


def _parse_pyout(s: str):
    t = _strip_wrapping(s)
    toks = _pyout_tokens(t)
    return toks if toks else None


PARSERS = {
    "namelist": _parse_namelist,
    "pyout": _parse_pyout,
    "int": _parse_int,
    "intlist": _parse_intlist,
    "fraction": _parse_fraction,
    "bool": _parse_bool,
    "name": _parse_name,
    "str": _parse_str,
    "json": _parse_json,
}


def gold_value(answer: str, answer_type: str):
    if answer_type == "json":
        return json.loads(answer)
    if answer_type == "name":
        return answer.lower()
    if answer_type == "intlist":
        return [int(x) for x in answer.split(",")]
    if answer_type == "namelist":
        return [x.lower() for x in answer.split(",")]
    if answer_type == "pyout":
        return _pyout_tokens(answer)
    if answer_type == "fraction":
        return Fraction(answer)
    if answer_type == "bool":
        return {"True": True, "False": False}[answer]
    if answer_type == "int":
        return int(answer)
    return answer


def grade(response_answer, gold: str, answer_type: str) -> dict:
    """Return {'parsed': ..., 'parse_ok': bool, 'correct': bool}."""
    if response_answer is None or not isinstance(response_answer, str):
        return {"parsed": None, "parse_ok": False, "correct": False}
    parsed = PARSERS[answer_type](response_answer)
    if parsed is None:
        return {"parsed": None, "parse_ok": False, "correct": False}
    correct = parsed == gold_value(gold, answer_type)
    if isinstance(parsed, Fraction):
        parsed_out = f"{parsed.numerator}/{parsed.denominator}"
    elif isinstance(parsed, (dict, list)):
        parsed_out = json.dumps(parsed, sort_keys=True)
    else:
        parsed_out = str(parsed)
    return {"parsed": parsed_out, "parse_ok": True, "correct": bool(correct)}
