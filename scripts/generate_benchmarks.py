#!/usr/bin/env python3
"""Generate the pilot and main benchmark datasets (deterministic, seeded).

Usage:
    python scripts/generate_benchmarks.py            # writes datasets/pilot.jsonl, datasets/main.jsonl

The pilot and main splits use different seeds and are checked to share no
question text. Each record contains the question, the algorithmically computed
gold answer, the answer type used by the grader, and generating parameters.
"""
import hashlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mnm.benchmarks import generate_dataset  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPLITS = {
    # split: (seed, questions per (category, level) cell)
    "pilot": (11_2026, 2),
    "main": (20_261_204, 5),
}


def main():
    out_dir = ROOT / "datasets"
    out_dir.mkdir(exist_ok=True)
    texts = {}
    for split, (seed, per_cell) in SPLITS.items():
        items = generate_dataset(split, seed, per_cell, exclude=set(texts))
        for it in items:
            if it["question"] in texts:
                raise SystemExit(f"duplicate question across splits: {it['id']} / {texts[it['question']]}")
            texts[it["question"]] = it["id"]
        path = out_dir / f"{split}.jsonl"
        with path.open("w") as f:
            for it in items:
                f.write(json.dumps(it, sort_keys=True, ensure_ascii=False) + "\n")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"{split}: {len(items)} items -> {path.relative_to(ROOT)} sha256={digest}")


if __name__ == "__main__":
    main()
