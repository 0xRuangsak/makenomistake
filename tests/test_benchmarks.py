import copy
import json
import pathlib

import verify_benchmarks as vb
from mnm.benchmarks import CATEGORIES, LEVELS, generate_dataset

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_deterministic():
    a = generate_dataset("main", 20_261_204, 1)
    b = generate_dataset("main", 20_261_204, 1)
    assert a[0]["generator_version"] == 3
    assert a == b
    assert len(a) == len(CATEGORIES) * len(LEVELS)


def test_committed_datasets_match_generator():
    import generate_benchmarks as gb
    cache = {}
    for stem in gb.OUTPUTS:  # every file in datasets/, including superseded ones
        cache[stem] = gb.build(stem, cache)
        on_disk = [json.loads(l) for l in (ROOT / "datasets" / f"{stem}.jsonl").open()]
        assert [json.loads(json.dumps(r, sort_keys=True)) for r in cache[stem]] == on_disk, stem
    assert sorted(p.stem for p in (ROOT / "datasets").glob("*.jsonl")) == sorted(gb.OUTPUTS)


def test_live_splits_disjoint():
    qs = [json.loads(l)["question"] for s in ("pilot", "pilot2", "main")
          for l in (ROOT / "datasets" / f"{s}.jsonl").open()]
    assert len(qs) == len(set(qs))


def test_verifier_recomputes_all_main_items():
    for line in (ROOT / "datasets" / "main.jsonl").open():
        it = json.loads(line)
        assert vb.expected(it) == it["answer"], it["id"]


def test_verifier_detects_corruption():
    it = json.loads((ROOT / "datasets" / "main.jsonl").open().readline())
    bad = copy.deepcopy(it)
    bad["question"] = bad["question"].replace("×", "×", 1)
    a, b = map(int, __import__("re").search(r"Compute (\d+) × (\d+)", it["question"]).groups())
    bad["question"] = it["question"].replace(str(a), str(a + 1), 1)
    assert vb.expected(bad) != it["answer"]


def test_no_question_leaks_gold_string_for_strings():
    for line in (ROOT / "datasets" / "main.jsonl").open():
        it = json.loads(line)
        if it["category"] in ("string",) and it["answer_type"] == "str":
            assert it["answer"] not in it["question"], it["id"]
