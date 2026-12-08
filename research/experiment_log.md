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

## 2026-12-04 — Pilot 2 result and the v3 decision

* **Pilot 2 ran 11:24:58–11:27:36Z** in three concurrent workflows (`wf_98f62ad7-780` Haiku, `wf_b15191df-2c9` Sonnet, `wf_6e62d03d-6ff` Opus): 144/144 invocations completed with 0 failures, 0 non-submission tool calls, 0 parse failures and 144/144 prompts delivered byte-exact. The served model IDs were `claude-haiku-5-5`, `claude-sonnet-5-5` and `claude-opus-5-5`, and every effort was recorded as `medium`.
* **P0 accuracy: 48/48 for every model (100%).** We checked by hand whether this was real. No response called a tool, and every response is a single API response with the answer submitted through the structured-output tool. No answer string appears in its question, apart from expected coincidences: names in logic puzzles and small integers in Boolean items. Example: on the 14×14-digit multiplication, Opus used 1,372 thinking tokens and returned the exact 27-digit product.
* **Decision under the pre-committed rule (11:26Z):** 100% > 90%, so **v2 is rejected**, and v3 is built and used **without a further pilot**.
* One deviation from the 11:26 note ("Pilot-2 data are used only for this decision and for cost estimation"): to choose how far to scale v3, we also looked at mean pilot-2 *P0 thinking tokens* by category and level. This is disclosed in protocol amendment A1. It contains no information about any condition effect.
* The v3 generators, the verifier extensions (closed-form dice counts, falling-factorial hypergeometric, factorisation-based φ, backtracking logic solver, 8-variable Boolean parser, four-divisor inclusion–exclusion) and the regenerated main set (sha256 `fb1cf012…`) were completed by 11:37Z. Two further checks followed: `verify_benchmarks.py` reported ALL CHECKS PASSED, and 239/240 single-parameter mutations of main items were detected. The one miss is a genuine symmetry: for 7 dice, P(sum = 24) = P(sum = 25).
* All five dataset files regenerate byte for byte, and the test suite passes (16 tests).
* Overage flag: `false` on all 384 pilot invocations so far (240 in pilot 1, 144 in pilot 2).
* Protocol amendment A1 (benchmark v3, staged allocation M1–M4 with the P0r replicate baseline, and the resulting analysis changes) was written at about 11:40Z and is committed together with this entry, **before any main-experiment invocation**.

## 2026-12-04 — M1 (primary stage): first window and usage-limit interruption

* **M1 launched 11:38:03Z** as 18 concurrent workflows (6 per model, 40 questions × 3 conditions per chunk, randomised order within chunk; run ids in `results/raw/m1.jsonl` → `batch_id`).
* **11:48:07Z onwards:** invocations began to fail. All 773 failed invocations (Haiku 298, Sonnet 231, Opus 244) carry the same harness message, *"You've hit your 5-hour limit · resets 2:40pm (UTC)"*. The subscription's rolling usage limit was reached. The session did **not** switch to paid extra usage: it stopped serving requests. 1,387 of 2,160 M1 invocations completed between 11:38:03Z and 11:51:35Z.
* No accuracy was inspected. Only the blind monitor (`scripts/monitor.py`: counts, latency, token use, tool calls, overage flag) was read.
* **Overage flag coverage.** `isUsingOverage` is read from the harness's prompt-cache diagnostic snapshot (`agent-<id>.prefix.json`). The harness writes this file for only some subagents: 250 of the 1,387 completed M1 invocations have it, and all 250 read `false`. The other 1,137 have no snapshot, so their flag is recorded as missing rather than imputed. As a complementary record, the collector now stores the API `service_tier` reported in every response's usage block. It is `standard` for all 1,387 completed invocations. The usage-limit errors themselves show that requests were refused rather than billed as overage.
* **16:23Z — limit reset confirmed by the user; retries launched.** Every job without a result is re-run once in a fresh subagent with an identical prompt (protocol §6.4 allows up to two retries). The 19 chunked scripts are `workflows/m1/mnm-m1-retry-*.js`, generated by `scripts/build_retry.py`.
* **Consequence for the design.** Because chunks interleave conditions in random order, the interruption is unrelated to condition. It does split some question pairs across two time windows about 4.5 hours apart. A sensitivity analysis restricted to pairs whose members were both answered in the same window is added as an *exploratory* check, flagged as a deviation (A1 does not mention it).

## 2026-12-04/05 — Weekly usage limit; M2 launched; retry accounting

* **~16:30Z (Dec 4):** M1 retries ran. With M1 about 90% complete, **M2 was launched** as 18 workflows, 2,160 invocations.
* **~16:40Z:** the subscription's **weekly** usage limit was reached. Every later request was refused by the harness with *"You've hit your weekly limit · resets 11pm (UTC)"*. At that point M1 had 2,010/2,160 completed and M2 70/2,160. As before, requests were refused and not billed; no invocation reported `isUsingOverage = true`.
* **Dec 5, 09:31Z:** after the reset, a single non-experimental Haiku probe ("Reply with the single word: ok") confirmed that requests were served again. It is not part of any dataset.
* **Retry accounting (deviation from the letter of §6.4).** §6.4 allows at most two retries per job. A usage-limit refusal is a harness message (logged with model `<synthetic>`, zero tokens) and never reaches a model. We therefore count toward the cap only the attempts that produced at least one real model response (`n_model_attempts` in `results/raw/*.jsonl`); refusals are listed separately in `harness_errors`. Under this rule, 148 of the 150 outstanding M1 jobs had never reached a model, and 2 had one attempt that reached Haiku but did not submit an answer before the refusal. All 2,090 outstanding M2 jobs had never reached a model. The collector now also excludes `<synthetic>` messages from served-model and token accounting.
* **09:40Z:** remaining M1 (150) and M2 (2,090) jobs relaunched (7 + 18 workflows, `workflows/m{1,2}/mnm-m*-retry-*.js`).
* **Scope decision, made before any condition effect was inspected.** M3 (Haiku exploratory variants, 1,680 invocations) and M4 (optional) are **deferred**. The weekly limit is shared with all of the account owner's other use of Claude. After M1 (primary) and M2 (confirmatory secondary family + A/A check), spending a large share of a fresh weekly allowance on exploratory conditions would not respect the subscription's usage limits as the study brief requires. The M3 plan and scripts are committed and can be run unchanged (`workflows/m3/`). The exploratory family is reported only for the conditions collected (P10 vs P0, P10 vs P0r, P9 vs P1, P9 vs P8).

## 2026-12-05/08 — M1 complete; M2 retries; second 5-hour-limit interruption

* **Dec 5, ~09:50Z:** M1 complete (2,160/2,160). 2 jobs had an earlier attempt that reached a model; 623 completed on a retry after a refusal. Raw data committed (`60a3043`).
* **Dec 5, ~10:00Z:** during the M2 retries, the subscription's **5-hour** limit was reached again (*"You've hit your 5-hour limit · resets 2pm (UTC)"*). 106 M2 jobs (Haiku 49, Sonnet 40, Opus 17) were refused by the harness. All 106 had `n_model_attempts = 0`: no attempt had reached a model. M2 then stood at 2,054/2,160. No overage flag was `true`, and every completed response reported the `standard` service tier.
* The session was paused until the user resumed it on **Dec 8 (~06:30Z)**. The 106 jobs were then relaunched with byte-identical prompts in fresh subagents (`workflows/m2/mnm-m2-retry-*.js`, regenerated by `scripts/build_retry.py m2 40`). These jobs form a third M2 collection window, three days after the first. Because conditions are interleaved within question blocks, the window is unrelated to condition. The A/A check (P0r vs P0) and the same-window sensitivity analysis are reported as planned.
* Still no accuracy or condition effect has been inspected. Grading runs only after collection stops (§6.5).
* **Dec 8, ~06:45Z: M2 complete (2,160/2,160).** All 106 relaunched jobs completed on their first model-reaching attempt, with no further refusals. **Collection stopped.** Final integrity: 4,320/4,320 jobs answered. The served model always matched the requested alias (`claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`), effort was always `medium`, the prompt was always delivered byte-identical, every service tier was `standard`, and no overage flag was `true`. Across both stages, 4 M1 jobs (all Haiku) needed a second model-reaching attempt because the first ended without a submitted answer; all are within the two-retry cap. Grading starts only now.
