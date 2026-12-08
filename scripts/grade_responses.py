#!/usr/bin/env python3
"""Grade collected responses against the algorithmic answer key.

    python scripts/grade_responses.py pilot
    python scripts/grade_responses.py m1      # one stage
    python scripts/grade_responses.py main    # combine graded stage files
    python scripts/grade_responses.py m1 --parse-only   # integrity check during collection:
                                                         # writes no correctness column

Reads results/raw/<plan>.jsonl and datasets/*.jsonl; writes
results/processed/graded_<plan>.csv (one row per job) using the preregistered
grading rules in scripts/mnm/grading.py. Primary rule: unparseable answers and
failed invocations are graded incorrect / missing respectively (protocol §6.4).
"""
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mnm.grading import grade  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]

FIELDS = ["job_id", "plan", "seq", "chunk", "question_id", "category", "level",
          "answer_type", "condition", "requested_model", "served_model", "effort",
          "submitted_answer", "parsed_answer", "ground_truth", "parse_ok", "correct",
          "completed", "error_status", "n_tool_calls", "tool_calls", "prompt_delivered_match",
          "visible_text_chars", "input_tokens", "cache_creation_input_tokens",
          "cache_read_input_tokens", "output_tokens", "thinking_tokens", "latency_ms",
          "n_api_responses", "invocation_id", "batch_id", "started_at", "finished_at",
          "system_hash", "tools_hash", "is_using_overage", "service_tiers", "n_attempts",
          "cli_version", "relayed_user_request", "context_matches_plan"]


STAGES = ["m1", "m2", "m3", "m4"]


def combine_main():
    """graded_main.csv = union of the graded stage files (the `plan` column names the stage)."""
    parts = [ROOT / "results" / "processed" / f"graded_{st}.csv" for st in STAGES]
    rows = []
    for path in parts:
        if path.exists():
            with path.open() as f:
                rows.extend(csv.DictReader(f))
    out = ROOT / "results" / "processed" / "graded_main.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"main: combined {len(rows)} rows from {[p.stem for p in parts if p.exists()]} -> "
          f"{out.relative_to(ROOT)}")


def main():
    parse_only = "--parse-only" in sys.argv
    plan = [a for a in sys.argv[1:] if not a.startswith("--")][0]
    if plan == "main":
        return combine_main()
    key = {}
    for path in sorted((ROOT / "datasets").glob("*.jsonl")):
        if path.stem.endswith("_unused"):
            continue
        for l in path.open():
            it = json.loads(l)
            key[it["id"]] = it
    rows = []
    for l in (ROOT / "results" / "raw" / f"{plan}.jsonl").open():
        r = json.loads(l)
        it = key[r["question_id"]]
        completed = r["error_status"] is None
        g = grade(r["submitted_answer"], it["answer"], it["answer_type"]) if completed else \
            {"parsed": None, "parse_ok": False, "correct": None}
        u = r.get("usage") or {}
        served = r.get("served_models") or []
        vis = sum(len(b.get("text") or "") for b in (r.get("response_blocks") or [])
                  if b.get("type") == "text")
        rows.append(dict(
            job_id=r["job_id"], plan=plan, seq=r["seq"], chunk=r["chunk"],
            question_id=r["question_id"], category=it["category"], level=it["level"],
            answer_type=it["answer_type"], condition=r["condition"],
            requested_model=r["requested_model"],
            served_model="|".join(served) if served else None,
            effort="|".join(r.get("efforts_recorded") or []) or None,
            submitted_answer=r["submitted_answer"], parsed_answer=g["parsed"],
            ground_truth=it["answer"], parse_ok=g["parse_ok"],
            correct=None if g["correct"] is None else int(g["correct"]),
            completed=int(completed), error_status=r["error_status"],
            n_tool_calls=len(r.get("tool_calls") or []),
            tool_calls="|".join(r.get("tool_calls") or []),
            prompt_delivered_match=r.get("prompt_delivered_match"),
            visible_text_chars=vis,
            input_tokens=u.get("input_tokens"),
            cache_creation_input_tokens=u.get("cache_creation_input_tokens"),
            cache_read_input_tokens=u.get("cache_read_input_tokens"),
            output_tokens=u.get("output_tokens"), thinking_tokens=u.get("thinking_tokens"),
            latency_ms=r.get("latency_ms"), n_api_responses=r.get("n_api_responses"),
            invocation_id=r.get("invocation_id"), batch_id=r.get("batch_id"),
            started_at=r.get("started_at"), finished_at=r.get("finished_at"),
            system_hash=r.get("system_hash"), tools_hash=r.get("tools_hash"),
            is_using_overage=r.get("is_using_overage"),
            service_tiers="|".join(r.get("service_tiers") or []),
            n_attempts=r.get("n_attempts"),
            cli_version="|".join(r.get("cli_versions") or []) or None,
            relayed_user_request=r.get("relayed_user_request"),
            context_matches_plan=r.get("context_matches_plan")))
    fields = FIELDS
    if parse_only:
        fields = [f for f in FIELDS if f != "correct"]
        for row in rows:
            row.pop("correct")
    out = ROOT / "results" / "processed" / f"{'parsed' if parse_only else 'graded'}_{plan}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    done = [r for r in rows if r["completed"]]
    print(f"{plan}: graded {len(done)} completed responses ({len(rows) - len(done)} without result) "
          f"-> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
