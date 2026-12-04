# Experiment log

Chronological, append-only record of what was done, when (UTC), and why. Times are taken
from the system clock at the moment of writing; data timestamps come from the transcripts.

## 2026-12-04

**~10:57 — Environment inspection (Phase 1).**
* Claude Code CLI 2.1.336 in a managed cloud container (4 CPUs). Python 3.13; numpy, pandas,
  scipy, statsmodels, matplotlib, pytest installed via pip. No LaTeX installed at start.
* Authentication is host-managed (no API key in the environment). To guarantee zero additional
  cost and to follow the brief, **all model calls are Claude Code native subagents**; nested
  `claude -p` processes were considered and rejected (billing path not verifiable).
* Native subagents accept `model: haiku | sonnet | opus`. Verified from transcripts: served model
  IDs `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`; effort recorded per request.
* Custom subagents in `.claude/agents/` were **not loadable** in this session: the directory did
  not exist at session start and Claude Code only watches directories that existed at startup
  (documented behaviour; confirmed by an "Agent type not found" error). A diagnostic probe file
  was created and then deleted.
* A diagnostic `general-purpose` probe (Haiku) reported its environment: working directory
  `/home/user/makenomistake`, model line "Haiku 5.5 / claude-haiku-5-5", no git-status snapshot,
  ~60 tools (file, shell, connector, remote-session tools). Subagent context ≈ 77k tokens.
* A one-agent Workflow probe showed the workflow subagent has the same context and that the task
  text is wrapped in a "[Workflow harness — computed task]" frame. Its answer ("391" for 17×23) is
  a diagnostic, not experimental data.
* Decision: subjects = built-in workflow subagents with per-call model override, orchestrated by
  generated Workflow scripts (deterministic order, journaled, resumable). Tool use is forbidden by
  instruction and audited from transcripts.

**~11:01 — Literature review delegated** to a background research agent with strict
verification rules (only sources whose primary page was fetched may enter references.bib).

**11:12 — Protocol v1.0 written; committed (a131729) before any data collection.**

**11:15–11:18 — Pilot (v1 items; first subagent started 11:14:56).** 240/240 invocations completed (Haiku 144, Sonnet 48,
Opus 48), no failures, no tool calls, no parse failures, prompt delivery byte-exact.
Per-invocation context cost: ≈19k cache-write + ≈58k cache-read input tokens.
**Finding: ceiling effect** — P0 accuracy 97.9% (Haiku), 100% (Sonnet), 97.9% (Opus); ≥92% at
every level for every model. Pilot P1 rows were checked only for delivery/parsing.

**~11:18–11:24 — Recalibration (amendment A1, in preparation).** v1 generators frozen in
`scripts/mnm/benchmarks_v1.py`; v2 generators written with much harder parameters at every
level (same 12 categories × 4 levels). New split `pilot2` (48 items, 1 per cell) for calibration.
The registered v1 main set was renamed `datasets/main_v1_unused.jsonl` (never used).
Grader gained two answer types: `namelist` (full line-up order) and `pyout` (token-wise
comparison of printed Python output).

**11:25 — Pilot 2 launched (first subagent started 11:24:58)** (v2 items, P0 only, all three models, 144 invocations).

**Acceptance rule for v2, written at 11:26 while pilot 2 was still running and before inspecting any pilot-2 results:** v2 is accepted for the main
experiment if every model's pilot-2 P0 accuracy is ≤ 90% and Opus's is ≥ 20%. Otherwise the
level parameters are adjusted once more (v3) and v3 is accepted without a further pilot (flagged
in the paper). Pilot-2 data are used only for this decision and for cost estimation.

**Cost safeguard:** every subagent request snapshot carries an `isUsingOverage` flag. Collection
is halted immediately if any invocation reports `true` (would imply paid extra usage). All 294
requests so far: `false`.
