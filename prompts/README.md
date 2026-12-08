# Prompts

The exact prompt template, condition suffixes, answer schema and effort setting live in
[`scripts/mnm/conditions.py`](../scripts/mnm/conditions.py) (single source of truth) and are
exported verbatim to [`conditions.json`](conditions.json) by `scripts/build_plan.py`.
Every submitted prompt is also stored verbatim in `results/plans/*.jsonl` and
`results/raw/*.jsonl`.
