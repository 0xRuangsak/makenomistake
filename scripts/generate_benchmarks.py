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
    # split: (seed, questions per (category, level) cell, generator version)
    "pilot": (11_2026, 2, 1),        # v1 pilot (frozen; revealed the ceiling effect)
    "pilot2": (22_2026, 1, 2),       # v2 calibration pilot (amendment A1)
    "main": (20_261_204, 5, 2),      # v2 main set (amendment A1)
}


def main():
    out_dir = ROOT / "datasets"
    out_dir.mkdir(exist_ok=True)
    texts = {}
    for split, (seed, per_cell, version) in SPLITS.items():
        items = generate_dataset(split, seed, per_cell, exclude=set(texts), version=version)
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
