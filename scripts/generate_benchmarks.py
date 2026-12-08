#!/usr/bin/env python3
"""Generate the benchmark datasets (deterministic, seeded).

Usage:
    python scripts/generate_benchmarks.py

Writes every file listed in OUTPUTS to datasets/ and prints its sha256. The
live splits (pilot, pilot2, main) share no question text. Superseded datasets
are regenerated too (suffix _unused) so that every file in datasets/ can be
reproduced byte-for-byte; they were never shown to a subject.

Each record contains the question, the algorithmically computed gold answer,
the answer type used by the grader, and generating parameters.
"""
import hashlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mnm.benchmarks import generate_dataset  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
# file stem: (split name used in ids/seeding, seed, questions per (category, level) cell,
#             generator version, file stems whose questions are excluded)
OUTPUTS = {
    "pilot": ("pilot", 11_2026, 2, 1, []),                      # pilot 1 (v1): ceiling
    "main_v1_unused": ("main", 20_261_204, 5, 1, ["pilot"]),    # superseded before use
    "pilot2": ("pilot2", 22_2026, 1, 2, ["pilot"]),             # pilot 2 (v2): ceiling
    "main_v2_unused": ("main", 20_261_204, 5, 2, ["pilot", "pilot2"]),  # superseded before use
    "main": ("main", 20_261_204, 5, 3, ["pilot", "pilot2", "main_v1_unused", "main_v2_unused"]),
}
LIVE = ["pilot", "pilot2", "main"]
# Backwards-compatible view used by the tests: live split -> (seed, per_cell, version)
SPLITS = {k: OUTPUTS[k][1:4] for k in LIVE}


def build(stem, cache):
    split, seed, per_cell, version, excl = OUTPUTS[stem]
    exclude = set()
    for e in excl:
        exclude |= {it["question"] for it in cache[e]}
    return generate_dataset(split, seed, per_cell, exclude=exclude, version=version)


def main():
    out_dir = ROOT / "datasets"
    out_dir.mkdir(exist_ok=True)
    cache = {}
    for stem in OUTPUTS:
        cache[stem] = build(stem, cache)
    seen = {}
    for stem in LIVE:
        for it in cache[stem]:
            if it["question"] in seen:
                raise SystemExit(f"duplicate question across live splits: {it['id']} / {seen[it['question']]}")
            seen[it["question"]] = it["id"]
    for stem, items in cache.items():
        path = out_dir / f"{stem}.jsonl"
        with path.open("w") as f:
            for it in items:
                f.write(json.dumps(it, sort_keys=True, ensure_ascii=False) + "\n")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"{stem}: {len(items)} items -> {path.relative_to(ROOT)} sha256={digest}")


if __name__ == "__main__":
    main()
