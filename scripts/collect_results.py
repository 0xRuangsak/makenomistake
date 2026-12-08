#!/usr/bin/env python3
"""Collect real subject responses from Claude Code workflow transcripts.

    python scripts/collect_results.py pilot
    python scripts/collect_results.py main
    python scripts/collect_results.py m1 --transcripts /path/to/workflows

Sources (written by the Claude Code harness as each subagent finishes):
  ~/.claude/projects/<project>/<session>/subagents/workflows/<runId>/journal.jsonl
  ~/.claude/projects/<project>/<session>/subagents/workflows/<runId>/agent-<id>.jsonl
  ~/.claude/projects/<project>/<session>/subagents/workflows/<runId>/agent-<id>.prefix.json

For each planned job (matched by its opaque label), we extract the served model
ID, requested model, effort, token usage (incl. thinking tokens), timestamps, any
tool calls, the visible response and the submitted answer, and verify that the
task text delivered to the subagent equals the planned prompt. Nothing is
imputed: fields the transcript does not expose are null.

Output: results/raw/<plan>.jsonl, one record per job that has at least one
attempt (idempotent; re-running overwrites with the same content plus any new
completions). If a job has several attempts (retries), all are listed and the
first successful one is used.
"""
import glob
import hashlib
import json
import os
import pathlib
import sys
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
# Transcript location. Override with --transcripts DIR (a directory holding the workflow run
# directories, i.e. the parent of wf_*) or the MNM_TRANSCRIPTS environment variable.
PROJECT_GLOB = os.path.expanduser("~/.claude/projects/-home-user-makenomistake/*/subagents/workflows/*")
REQUEST_MARK = "[Workflow harness — user request]"
SUBMIT_TOOLS = {"StructuredOutput", "SubagentHandback"}
FRAME_MARK = "The computed task text follows:\n"


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def delivered_task_text(content):
    """Recover the task text from the harness frame (lines indented by two spaces)."""
    if isinstance(content, list):
        content = "".join(c.get("text", "") for c in content if isinstance(c, dict))
    if not isinstance(content, str) or FRAME_MARK not in content:
        return None
    body = content.split(FRAME_MARK, 1)[1]
    lines = body.split("\n")
    return "\n".join(l[2:] if l.startswith("  ") else l for l in lines)


def parse_agent(run_dir, agent_id):
    path = os.path.join(run_dir, f"agent-{agent_id}.jsonl")
    if not os.path.exists(path):
        return None
    rows = [json.loads(l) for l in open(path)]
    first_ts, last_ts = None, None
    task_text = None
    pre_task_turns = []  # user turns the harness placed before the task turn (not in the plan)
    seen_assistant = False
    msgs = {}  # message id -> latest assistant row (usage is identical across a message's rows)
    contents = {}  # message id -> all content blocks; the harness writes one row per block
    order = []
    for r in rows:
        t = r.get("timestamp")
        if t and first_ts is None:
            first_ts = t
        if r.get("type") == "user" and task_text is None and not seen_assistant:
            content = r.get("message", {}).get("content")
            task_text = delivered_task_text(content)
            if task_text is None:
                if isinstance(content, list):
                    content = "".join(c.get("text", "") for c in content if isinstance(c, dict))
                if isinstance(content, str) and content:
                    pre_task_turns.append(content)
        if r.get("type") == "assistant":
            seen_assistant = True
            m = r["message"]
            mid = m.get("id") or r.get("requestId") or r.get("uuid")
            if mid not in msgs:
                order.append(mid)
                contents[mid] = []
            msgs[mid] = r
            contents[mid].extend(m.get("content") or [])
            last_ts = t
    versions = sorted({r.get("version") for r in rows if r.get("version")})
    served, requested, efforts, tiers, iter_types = [], [], [], [], []
    usage = dict(input_tokens=0, cache_creation_input_tokens=0, cache_read_input_tokens=0,
                 output_tokens=0, thinking_tokens=0)
    blocks, tools = [], []
    harness_errors = []
    for mid in order:
        r = msgs[mid]
        m = r["message"]
        if m.get("model") == "<synthetic>":
            # harness-generated message (e.g. a usage-limit refusal), not a model response
            harness_errors += [c.get("text") for c in contents[mid] if c.get("type") == "text"]
            continue
        served.append(m.get("model"))
        requested.append(r.get("requestedModel"))
        efforts.append(r.get("effort"))
        u = m.get("usage") or {}
        tiers.append(u.get("service_tier"))
        # usage.iterations lists each model call behind this response (an advisor-model
        # call would appear here with another type); recorded so readers can check it
        iter_types += [it.get("type") for it in (u.get("iterations") or [])]
        for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens",
                  "output_tokens"):
            usage[k] += u.get(k) or 0
        usage["thinking_tokens"] += (u.get("output_tokens_details") or {}).get("thinking_tokens") or 0
        for c in contents[mid]:
            ct = c.get("type")
            if ct == "text":
                blocks.append({"type": "text", "text": c.get("text", "")})
            elif ct == "tool_use":
                blocks.append({"type": "tool_use", "name": c.get("name"), "input": c.get("input")})
                if c.get("name") not in SUBMIT_TOOLS:
                    tools.append(c.get("name"))
            elif ct in ("thinking", "redacted_thinking"):
                blocks.append({"type": ct, "text": None})  # content not exposed
    prefix = {}
    pp = os.path.join(run_dir, f"agent-{agent_id}.prefix.json")
    if os.path.exists(pp):
        st = json.load(open(pp)).get("state", {})
        prefix = dict(system_hash=st.get("systemHash"), tools_hash=st.get("toolsHash"),
                      n_tools=len(st.get("toolNames") or []), thinking_mode=st.get("thinkingMode"),
                      effort_value=st.get("effortValue"),
                      is_using_overage=st.get("isUsingOverage"))
    meta = {}
    mp = os.path.join(run_dir, f"agent-{agent_id}.meta.json")
    if os.path.exists(mp):
        meta = json.load(open(mp))
    latency = None
    if first_ts and last_ts:
        latency = int((ts(last_ts) - ts(first_ts)).total_seconds() * 1000)
    return dict(served_models=sorted(set(filter(None, served))),
                requested_models=sorted(set(filter(None, requested))),
                efforts=sorted(set(filter(None, efforts))),
                service_tiers=sorted(set(filter(None, tiers))),
                usage_iteration_types=sorted(set(filter(None, iter_types))),
                pre_task_turns=pre_task_turns,
                cli_versions=versions,
                n_api_responses=len(order) - sum(1 for mid in order
                                                 if msgs[mid]["message"].get("model") == "<synthetic>"),
                harness_errors=harness_errors, usage=usage, response_blocks=blocks,
                tool_calls=tools, delivered_task_text=task_text,
                started_at=first_ts, finished_at=last_ts, latency_ms=latency,
                subagent_type=meta.get("agentType"), meta_model=meta.get("model"), **prefix)


def main():
    global PROJECT_GLOB
    args = sys.argv[1:]
    if "--transcripts" in args:
        i = args.index("--transcripts")
        PROJECT_GLOB = os.path.join(os.path.expanduser(args[i + 1]), "*")
        del args[i:i + 2]
    elif os.environ.get("MNM_TRANSCRIPTS"):
        PROJECT_GLOB = os.path.join(os.path.expanduser(os.environ["MNM_TRANSCRIPTS"]), "*")
    plan = args[0]
    jobs = [json.loads(l) for l in (ROOT / "results" / "plans" / f"{plan}.jsonl").open()]
    by_id = {j["job_id"]: j for j in jobs}
    attempts = {}
    for run_dir in sorted(glob.glob(PROJECT_GLOB)):
        jp = os.path.join(run_dir, "journal.jsonl")
        if not os.path.exists(jp):
            continue
        run_id = os.path.basename(run_dir)
        label_of, results = {}, {}
        for l in open(jp):
            e = json.loads(l)
            if e.get("type") == "started" and e.get("label") in by_id:
                label_of[e["agentId"]] = e["label"]
            elif e.get("type") == "result":
                results[e["agentId"]] = e
        for agent_id, label in label_of.items():
            res = results.get(agent_id)
            info = parse_agent(run_dir, agent_id) or {}
            attempts.setdefault(label, []).append(dict(
                run_id=run_id, agent_id=agent_id, has_result=res is not None,
                result=(res or {}).get("result"), **info))
    out_path = ROOT / "results" / "raw" / f"{plan}.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    n_ok = n_fail = 0
    with out_path.open("w") as f:
        for j in jobs:
            atts = attempts.get(j["job_id"])
            if not atts:
                continue
            atts.sort(key=lambda a: a.get("started_at") or "")
            good = [a for a in atts if a["has_result"] and isinstance(a["result"], dict)]
            use = good[0] if good else atts[-1]
            answer = use["result"].get("answer") if good else None
            delivered = use.get("delivered_task_text")
            rec = dict(
                job_id=j["job_id"], plan=plan, seq=j["seq"], chunk=j["chunk"],
                question_id=j["question_id"], condition=j["condition"],
                requested_model=j["model"], effort_requested=j["effort"],
                served_models=use.get("served_models"), efforts_recorded=use.get("efforts"),
                prompt=j["prompt"],
                prompt_sha256=hashlib.sha256(j["prompt"].encode()).hexdigest(),
                prompt_delivered_match=(delivered == j["prompt"]) if delivered is not None else None,
                # The plan specifies a single user turn (the framed task). Some harness versions
                # first relay the user request that triggered the workflow run; record it.
                n_pre_task_turns=len(use.get("pre_task_turns") or []),
                relayed_user_request=next(
                    ("\n".join(l[2:] if l.startswith("  ") else l
                               for l in t.split(":\n", 1)[1].split("\n")).strip()
                     for t in (use.get("pre_task_turns") or []) if t.startswith(REQUEST_MARK)
                     and ":\n" in t), None),
                context_matches_plan=(delivered == j["prompt"] and not use.get("pre_task_turns"))
                if delivered is not None else None,
                response_blocks=use.get("response_blocks"), submitted_answer=answer,
                tool_calls=use.get("tool_calls"), invocation_id=use.get("agent_id"),
                batch_id=use.get("run_id"), started_at=use.get("started_at"),
                finished_at=use.get("finished_at"), latency_ms=use.get("latency_ms"),
                usage=use.get("usage"), n_api_responses=use.get("n_api_responses"),
                subagent_type=use.get("subagent_type"), system_hash=use.get("system_hash"),
                tools_hash=use.get("tools_hash"), n_tools=use.get("n_tools"),
                thinking_mode=use.get("thinking_mode"),
                # isUsingOverage comes from the harness's prompt-cache diagnostic snapshot
                # (agent-<id>.prefix.json), which the harness writes for only some agents.
                is_using_overage=use.get("is_using_overage"),
                service_tiers=use.get("service_tiers"),
                usage_iteration_types=use.get("usage_iteration_types"),
                cli_versions=use.get("cli_versions"),
                error_status=None if good else "no_result",
                harness_errors=sorted({e for a in atts for e in (a.get("harness_errors") or [])}),
                n_attempts=len(atts),
                # attempts that reached a model (>=1 API response); usage-limit refusals do not
                n_model_attempts=sum(1 for a in atts if (a.get("n_api_responses") or 0) > 0),
                attempts=[dict(run_id=a["run_id"], agent_id=a["agent_id"],
                               has_result=a["has_result"],
                               n_api_responses=a.get("n_api_responses")) for a in atts])
            n_ok += bool(good)
            n_fail += not good
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    missing = len(jobs) - n_ok - n_fail
    print(f"{plan}: {n_ok} completed, {n_fail} attempted without result, {missing} not yet attempted "
          f"(of {len(jobs)}) -> {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
