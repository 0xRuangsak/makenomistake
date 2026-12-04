#!/usr/bin/env python3
"""Blind progress monitor (protocol §6.5): completion, failure, tool-use, parse and overage
counts pooled over conditions, plus latency/token totals. Never reports accuracy."""
import glob
import json
import os
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from collect_results import PROJECT_GLOB, parse_agent  # noqa: E402

plan = sys.argv[1]
jobs = {json.loads(l)["job_id"]: json.loads(l) for l in (ROOT / "results" / "plans" / f"{plan}.jsonl").open()}
started = done = tools = overage = 0
lat, out_tok = [], []
per_model = {}
for run_dir in glob.glob(PROJECT_GLOB):
    jp = os.path.join(run_dir, "journal.jsonl")
    if not os.path.exists(jp):
        continue
    lab, res = {}, set()
    for l in open(jp):
        e = json.loads(l)
        if e.get("type") == "started" and e.get("label") in jobs:
            lab[e["agentId"]] = e["label"]
        elif e.get("type") == "result":
            res.add(e["agentId"])
    for aid, label in lab.items():
        started += 1
        m = jobs[label]["model"]
        pm = per_model.setdefault(m, [0, 0])
        pm[0] += 1
        if aid in res:
            done += 1
            pm[1] += 1
            info = parse_agent(run_dir, aid) or {}
            tools += bool(info.get("tool_calls"))
            overage += bool(info.get("is_using_overage"))
            if info.get("latency_ms"):
                lat.append(info["latency_ms"] / 1000)
            out_tok.append((info.get("usage") or {}).get("output_tokens") or 0)
print(f"{plan}: {done}/{len(jobs)} done ({started} started); per model started/done {per_model}")
print(f"  invocations with non-submission tool calls: {tools}; overage=true: {overage}")
if lat:
    print(f"  latency s median {statistics.median(lat):.0f} p90 {sorted(lat)[int(.9*len(lat))]:.0f}; "
          f"output tokens mean {statistics.mean(out_tok):.0f} max {max(out_tok)}")
