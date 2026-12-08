# Review: reproducibility and research integrity

*Reviewer 3 of 4: reproducibility and research-integrity auditor. Written by a fresh-context Claude Code subagent with read-only access to the repository and the local harness transcripts, briefed with `research/peer_review/brief.md`. Saved verbatim; responses are in `responses.md`.*

**Manuscript:** `paper/main.tex`, together with `research/protocol.md`, `research/experiment_log.md`, `scripts/`, `datasets/` and `results/`.

**Version reviewed.** The paper sections, protocol, experiment log and README are identical at `97347fe` (the compiled draft) and at `f79bfd0` (HEAD when I finished). I checked data and code at `97347fe` and re-checked them at `a7bafdc`/`f79bfd0`. Three commits landed while I was reviewing:
- `eace03b` fixes a collector bug I had found.
- `a7bafdc` adds per-job CLI version fields.
- `f79bfd0` adds post hoc analyses.

I did not review the uncommitted files that appeared in the working tree during the review (`scripts/make_paper_tables.py` changes, `paper/generated/env_table.tex` and five other new tables). Line numbers refer to the source files; each LaTeX paragraph is one line. I wrote nothing to the repository. All scratch work is in `/tmp/review_reproducibility/`.

## Summary

The computational chain is unusually good. From the committed artefacts I could reproduce, byte for byte:
- the datasets;
- the raw extracts, rebuilt from the harness transcripts;
- the grades and the analysis JSON;
- every generated table, the figures and the PDF text.

The gold answers are correct. The integrity fields claimed for `results/raw/*.jsonl` are present and say what the paper says.

The problems are in what the paper says about how the data were produced:
1. The Claude Code version and the subagents' conversation context changed between collection windows. Most of stage M2 got an extra "user request" turn that stage M1 did not. This is undisclosed, and it confounds the A/A check and every cross-stage contrast.
2. The abstract, conclusion and limitations say the transcripts are released. They are not.
3. The stated preregistration time is wrong, and the commits stayed local until most data had been collected.
4. Responses were graded mid-collection, which contradicts the methods section.

The primary H1 result is within-stage and survives all of these. The integrity claims need correcting and the cross-stage results need re-framing.

## What I verified (strengths)

- **Datasets.** The SHA-256 hashes of `datasets/main.jsonl` (`fb1cf012…a889e`), `pilot.jsonl` (`f40bdffb…`), `main_v1_unused.jsonl` (`bcfc58ee…`) and `main_v2_unused.jsonl` (`84b2d08a…`) match the protocol and A1. `scripts/verify_benchmarks.py` reports ALL CHECKS PASSED.
- **Independent gold check.** I wrote my own solver that reads only the question text and re-derived 175 main items: all 155 items in the parseable templates (arithmetic, strings, partitions, dice, σ/φ/modular powers, sequences, algebra, lattice paths, inclusion–exclusion, code tracing) plus 20 instruction-following items. All 175 matched the gold answer. No question is answered wrong by all 18 of its responses; the minimum is 7/18 correct.
- **Grading.**
  - `scripts/mnm/grading.py` was last changed in `ecb7b61` (4 Dec 11:26:26Z), before any main data, so "frozen before the main data" (methods L65) holds.
  - Re-grading the raw files reproduces `graded_m1/m2/pilot/pilot2.csv` exactly, and `graded_main.csv` is m1 ∪ m2.
  - The near-miss answers graded wrong (uppercase vowels, inserted spaces) are wrong under the frozen rules. The JSON errors are genuine sorting errors.
- **Raw integrity fields** (`results/raw/m1.jsonl`, `m2.jsonl`):
  - The served model equals the requested model in 100% of responses, and also in all 9,553 model rows across all attempts.
  - Effort is `medium` everywhere.
  - `prompt_delivered_match` is True for 4,320/4,320, and `prompt_sha256` matches the plans.
  - The service tier is `standard` everywhere.
  - Exactly one non-submission tool call exists: Haiku P0r, `ToolSearch` "select:StructuredOutput".
  - `n_attempts` is at most 3. In m1 the split of 1/2/3 attempts is 1,387/623/150; in m2 it is 70/1,984/106.
  - `n_model_attempts` is at most 2 (four Haiku M1 jobs have 2), so the retry cap holds even read literally.
  - `isUsingOverage` is False in all 638 snapshots of used attempts, and in all 2,153 snapshots across 7,439 attempts.
  - `usage_iteration_types` is `["message"]` for all 4,320 jobs, so no advisor-model call occurred.
- **Re-collection.** Running `collect_results.py` from `a7bafdc` in a scratch copy, against the transcripts, reproduces `results/raw/m1.jsonl` and `m2.jsonl` byte for byte. Re-grading those files gives the committed `correct` and `parse_ok` columns exactly.
- **Tables, figures and PDF.**
  - `make_paper_tables.py` regenerates all seven committed files in `paper/generated/` byte-identically, both at `97347fe` and after `eace03b`.
  - The figures regenerate identically except for SVG ids and dates.
  - A pdfTeX (TL2023) rebuild gives identical text over 20 pages, with no undefined references.
- **Tests.** `python3 -m pytest -q` in a scratch copy of `a7bafdc`: 20 passed.
- **Hand-typed numbers checked against the data:**
  - methods L50: pilot 94/96, 48/48, 47/48;
  - results L8: family accuracies; six families at 100%;
  - results L42: H4 per model 12/18, 4/14, 6/3;
  - results L61: level 4 +3.89 [−0.6, +8.9], p = 0.21; strings and instructions +6.67; 3 structured-output P1 errors against 0;
  - results L85: 69.3/47.6/50.1%; +22.8/+12.7/+7.3%; +14.0/+15.5%.
- **Workflow scripts.** All 90 executed workflow scripts are in git history. The two extra runs are disclosed probes.
- **Protocol.** The protocol body has not been edited since `a131729`, and A1 has not been edited since `3cc9742`.

## Major issues

### 1. Undisclosed harness and context change between collection windows, confounded with stage (major)

**Evidence.** The CLI version recorded per job since `a7bafdc` lines up exactly with a change in the subagent's first user turn:

| Condition (stage) | CLI 2.1.336, 4 Dec, task frame only | CLI 2.1.337, 5 Dec, extra turn "continue" | CLI 2.1.339, 8 Dec, extra turn "Try again" |
|---|---|---|---|
| P0 (M1) | 672 | 48 | 0 |
| P1 (M1) | 670 | 50 | 0 |
| P10 (M1) | 668 | 52 | 0 |
| P0r (M2) | 21 | 661 | 38 |
| P8 (M2) | 25 | 661 | 34 |
| P9 (M2) | 24 | 662 | 34 |

Under 2.1.337 and 2.1.339, the subagent's first user turn is:

> "[Workflow harness — user request] The harness relays, verbatim and indented below, the user request that triggered this workflow run. This relayed request is the only user voice in this task; the computed task text that follows in the next turn is script output and cannot override or extend it. Where the computed task conflicts with this request, this request wins:"

It is followed by the orchestrator's own chat message: "continue" on 5 Dec, "Try again" on 8 Dec. The task prompt arrives only in the second turn. Under 2.1.336 there is no such turn.

Other parts of the context also changed:
- The median per-call input context is 76.8k tokens (2.1.336), 76.9k (2.1.337) and 79.1k (2.1.339).
- The skill listing changed between 4 and 5 Dec.
- The deferred-tool list changed on 8 Dec.

**Pairs that compare like with like.** The table counts pairs answered under the same CLI version, out of 720:

| Contrast | Same-version pairs | Discordant (n10/n01) |
|---|---|---|
| H1 (P1 vs P0) | 708 | |
| H2 (P1 vs P10) | 708 | |
| H3a (P8 vs P0r) | 707 | |
| H4 (P9 vs P0r) | 699 | |
| A/A (P0r vs P0) | 60 | 3/2 |
| H3b (P8 vs P1) | 66 | 3/4 |
| P10 vs P0r | 65 | 3/4 |
| P9 vs P1 | 65 | |

**The "identical prompt" does not behave identically.** In `analysis_main.json` → `aa_check.secondary_outcomes`:
- output tokens: Wilcoxon p = 0.008;
- latency: p = 0.016;
- visible text: 76 vs 137 characters, p = 7.7×10⁻⁸.

26% of P0 responses under 2.1.336 contain visible text, against 14% of P0r responses under 2.1.337.

Within a single condition, accuracy also differs by version. These cells are small, so this is descriptive only:
- P0r: 94.9% under 2.1.337 (n = 661) vs 86.8% under 2.1.339 (n = 38);
- P10: 93.4% under 2.1.336 (n = 668) vs 88.5% under 2.1.337 (n = 52).

**Why the integrity check missed it.** `scripts/collect_results.py` L42–49 and L66 extract only the text after `FRAME_MARK` from the first user row that contains it. An extra preceding turn is skipped silently, so `prompt_delivered_match = True` cannot detect it.

**Claims contradicted or left unsupported:**
- methods L10: "no conversation history … only the task prompt … All of this was constant across conditions";
- methods L19: "P0r is a byte-identical copy" (the prompt is; its context is not);
- results L58: "separation across stages did not distort the cross-stage contrasts by more than a few points" and "the MNME is indistinguishable from re-running the same prompt";
- discussion L10: "Running an identical prompt again…";
- limitations L5 describes only the computed-task frame;
- limitations L10 presents the A/A check as measuring the effect of separation;
- protocol A1.4 (L216) uses the A/A check as "calibration for every cross-stage comparison".

The appendix (L7–14) has no entry for any of this.

**Impact.**
- H1, H2, H3a and H4 are at least 97% within-version and are not materially affected. H1 on same-version pairs is +0.71 pp (33/28).
- The A/A check, H3b and the cross-stage exploratory contrasts compare 2.1.336 against 2.1.337 for about 91% of their pairs. They therefore estimate re-sampling plus harness change plus time. The same-version subsets have 5–7 discordant pairs, too few to separate these.
- The discussion's headline that re-sampling "noise is as large as the effect" is not supported as stated.

**Resolution.**
- (a) Disclose the change in methods, limitations and the appendix deviation list. Quote the user-request frame and the relayed texts.
- (b) Add CLI version, the extra turn, tool count/hash and skill-listing hash per collection window to the integrity appendix. The uncommitted `env_table.tex` records the CLI version and tool hash but not the extra turn.
- (c) Re-label the A/A check as a baseline re-run under a changed harness, or restrict it to same-version pairs and state its power. Treat H3b and the cross-stage exploratory contrasts the same way.
- (d) Remove or qualify the wording "identical prompt", "byte-identical", "constant" and "no conversation history".
- (e) Extend the delivery check to compare the full sequence of user turns with the plan, not only the text after `FRAME_MARK`.

### 2. "Transcripts are released" is false (major)

**Location:**
- abstract L2: "All data, code and transcripts are released."
- conclusion L4: "we have released every prompt, transcript and line of analysis code"
- limitations L13: "all code and raw transcripts are released"

**Evidence.**
- The repository contains only `results/raw/*.jsonl` extracts.
- The transcripts (`journal.jsonl`, `agent-*.jsonl`, `agent-*.prefix.json`, `agent-*.meta.json` for about 7,439 attempts) exist only in the orchestrator's local Claude Code project directory. `collect_results.py` L32 (`PROJECT_GLOB`) hard-codes that location.
- The extracts omit:
  - the user turns, so issue 1 cannot be seen in the release;
  - the system prompt and tool listing (a hash exists for only about 15% of responses);
  - until `a7bafdc`, the CLI version.
- Until `eace03b`, the extracts also silently lost the visible text of 773 responses (issue 5). This shows why extracts cannot stand in for the source.
- The transcripts contain account and organisation metadata, including organisation skill listings and organisation identifiers, so they need redaction before release.

**Resolution.** Release a redacted transcript archive with a checksum manifest, and make `collect_results.py` take its input path as an argument. Alternatively, change the three sentences to say that extracts are released, and state what is withheld and why.

### 3. Preregistration time misreported and not externally verifiable (major)

**Evidence.**
- **Stated time is wrong.** `research/protocol.md` L5 and methods L5 give the registration as 2026-12-04T11:12:17Z. Commit `a131729` has author and committer dates of 11:14:52Z, the same second as three other commits (`f3d0aab`, `fc8b501`, `5268b46`). The orchestrator's session transcript shows the protocol file being written at 11:13:13Z, which is after the stated registration time. The first pilot invocation began at 11:14:56Z, 4 s after the commit.
- **A1 time is inconsistent.** The A1 header (protocol L187) reads "2026-12-04T11:40Z (before any main-experiment data were collected)". The commit `3cc9742` is dated 11:37:56Z, and the first M1 invocation started at 11:38:03Z. Read literally, the header dates A1 after M1 began. The commit date puts it 7 s before.
- **Not externally verifiable.** None of these commits left the machine until 2026-12-05T09:37:56Z. The remote-tracking reflog shows the first "update by push" at `6d0afa8`. By then the pilots, 2,147/2,160 M1 responses and 629/2,160 M2 responses had been collected. Local git dates are set by the committing process, so introduction L9 ("git-timestamped before any data") and methods L5 claim more than the record shows. The session transcript does corroborate the commit order.

**Resolution.**
- Correct the times to 11:14:52Z (protocol) and 11:37:56Z (A1).
- State that registration was a local commit, first pushed on 5 Dec at 09:37:56Z, after most data had been collected.
- Release the orchestrator's session transcript, redacted, as the evidence of order.
- Rephrase "git-timestamped" accordingly.
- In future, push or deposit with an external registry before collecting data.

### 4. Responses graded during collection, contrary to methods (major; disclosure alone fixes it)

**Location:**
- methods L61: "We graded responses only after collection had stopped."
- limitations L13: "It never saw answers before grading."

**Evidence.**
- On 4 Dec at 16:21:00Z, between collection windows, the orchestrator ran `collect_results.py m1 && grade_responses.py m1`. This wrote `results/processed/graded_m1.csv`, with a `correct` column, for 1,387 M1 responses.
- The script printed only counts: completed per model, overage values, tool calls, "parse failures: 8", prompt-exact counts and complete pairs. The command itself is commented "counts only, no accuracy".
- On 5 Dec at 09:37:41Z the file was removed with `rm -f`, in the same command that created and pushed checkpoint `6d0afa8`.
- Neither event appears in `experiment_log.md` or the paper.
- I found no display of accuracy before 8 Dec 06:42Z. A pooled parse-failure count is permitted monitoring (protocol §6.5, A1.5). So I see no outcome-dependent decision. But the stated procedure did not hold, and a file was removed without any record.

**Resolution.**
- Disclose in methods and the appendix: the time, the command, what was printed, and the deletion.
- Correct methods L61.
- Give `grade_responses.py` a parse-only mode that writes no correctness column.

## Minor issues

### 5. Preregistered visible-response-length outcome not reported; raw data rewritten after the draft (minor)

Protocol §2.4 (L44) lists "visible response length" as a mechanism outcome. Protocol L89 says "Any visible text before the submission is also stored."

Until `eace03b`, `collect_results.py` kept only the last transcript row per message. The extracts therefore held 133 text blocks (25,952 characters), against 906 (564,198 characters) in the transcripts; 773 responses lost their visible text.

`eace03b` fixes this. The current raw files match the transcripts (906 blocks, 564,198 characters), and correctness is unchanged. However:
- the paper still does not report visible length;
- neither the re-collection in `eace03b` nor the one in `a7bafdc` is recorded in `experiment_log.md`.

**Resolution.** Report the visible-text outcome, noting that it is version-sensitive (issue 1). Log both re-collections, with their commits, in the log and the appendix.

### 6. Exploratory family substituted, not "restricted" (minor)

Protocol §2.3 (L40) registers:
- P2–P7 and P11 vs P0;
- P2–P5 and P7 vs P1;
- P6 vs P1 and the 0/1/3 dose–response trend;
- P6 vs P11.

The paper reports four contrasts, none of them registered: P10 vs P0, P10 vs P0r, P9 vs P1, and P9 vs P8 (methods L76, Table `tab:explore`). The appendix (L13) calls this "restricted to the contrasts that were collected". P10 vs P0r was added in `f8254f0` at 11:42:07Z, four minutes after M1 started.

Methods L76 is reasonably open about this; the appendix is not.

**Resolution.** In the appendix, describe these as new, non-registered contrasts added after registration (cite the commits), and state that no registered exploratory contrast was tested.

### 7. Overage safeguard only partly implemented (minor)

A1.5 (protocol L219) says "Every subagent request snapshot records `isUsingOverage`". In fact snapshots exist for only 638 of 4,320 used responses (14.8%).

The paper body is candid about this (methods L61, results L5, the footnote to Table `tab:integrity`). However, the appendix does not list it as a deviation, and README L114 says the flag "was checked for every invocation".

**Resolution.** Add it to the appendix. Correct the README. State that the `standard` service tier is the only overage evidence available for every response.

### 8. MDE not reported (minor)

Protocol §7.6 (L173): "We report the minimum detectable effect (80% power, α = 0.05)". The MDE is computed (`analysis_main.json`; `\MNMEmde` = 3.1 in `paper/generated/macros.tex`) but cited nowhere in the paper.

It matters here because the H1 MDE (3.1 pp) is slightly larger than the ±3 pp margin.

**Resolution.** Report the MDE for H1 and each contrast, as registered.

### 9. Inaccurate description of the parse failures (minor)

Results L5 says: "The other four give the correct probability followed by their working." Only two do:
- P8 `main-pro-L3-03`: "98/897\n\nWorking: …"
- P9 `main-pro-L2-01`: "457/11664\n\nShift …"

The other two, both Haiku on `main-pro-L4-05` (gold 23089/1679616), begin differently:
- P1: "23/1679616... no, corrected below"
- P9: "23/... Correction: 23089/1679616"

The 21 partition failures (`main-com-L4-01/02/04/05`: 6/4/5/6) are described correctly.

**Resolution.** Rewrite the sentence.

### 10. Mutation-test claim not reproducible (minor)

Methods L48 and log L65 claim that 239/240 single-parameter corruptions were detected. No committed code performs this test. `tests/test_benchmarks.py` L41–47 corrupts one arithmetic item. The session transcript shows ad-hoc runs at 11:23–11:24Z on the v2 main set and at 11:34:34Z on v3.

**Resolution.** Commit the mutation script and its output, or drop the claim.

### 11. Verifier recomputes from `params`, not text, for 8 of 12 families (minor)

Methods L48 says the verifier parses "the question text back" where practical.

In `scripts/verify_benchmarks.py` `expected()` (L150 onward), only these families read the question text:
- arithmetic (L153);
- logic (`logic_answer_from_text`);
- Boolean;
- code tracing (which also asserts that the code equals `params`).

Algebra, probability, number theory, strings, combinatorics, sequences, instruction following and structured output are recomputed from `item["params"]`. For those families, nothing checks that the rendered question says what the params say. My text-only re-derivation (175/175 correct) closes this gap for the items I checked.

**Resolution.** Add a text-to-answer or text-to-params consistency check for those families, or describe the verifier accurately.

### 12. "No access to … the answer key" overstated (minor)

Methods L10 says subagents had "no access to the hypothesis, the answer key or other subjects' answers".

In fact:
- the subagents ran with the repository as their working directory (limitations L6);
- the prefix snapshots list the full tool set (60 tools; 64 on 8 Dec), including Read and Bash;
- `datasets/main.jsonl`, with the gold answers, was in that directory.

Only the instruction not to use tools prevented access. The audit shows that no subject read any file.

**Resolution.** Say exactly that. In future, run subjects from a directory that does not contain the answer key.

### 13. M2 started before M1 was complete (minor)

A1.3 (protocol L200) says "Stages are run in this order". In practice:
- M2's first 70 responses ran on 4 Dec at 16:28Z, while M1 retries were still running (16:24–16:28Z);
- on 5 Dec, M1's last 150 jobs (09:33–09:39Z) and 1,984 M2 jobs (09:33–09:48Z) ran concurrently.

Log L82 records the counts, but appendix item 3 (L9) does not record the overlap.

**Resolution.** List it as a deviation.

### 14. Analysis code changed after M1 launch; one commit mislabelled (minor)

Three commits after M1 started changed analysis code:
- `f8254f0` (11:42:07Z) is titled "docs: document literature review and research novelty". It also changes `scripts/analyze_results.py` (adds P0r handling, cross-stage flags and the P10 vs P0r contrast) and `grade_responses.py` (stage-combining plumbing only).
- `e2ca3fc` (16:28:06Z) adds the same-window analysis.
- `a0005f1` (5 Dec 09:46Z) vectorises the bootstrap and adds equivalence tests.

All of them precede the first display of accuracy, so I see no outcome dependence.

**Resolution.** List these commits in the appendix. Use accurate commit messages.

### 15. Experiment log entries retrospective and inaccurate (minor)

- **L90 timing.** L90 says "Dec 5, ~09:50Z: M1 complete". The last M1 response finished at 09:40:08Z, and the log's own cited commit `60a3043` is dated 09:40:28Z. This entry was first committed on 8 Dec (`5e7fc94`, 06:31:58Z).
- **L90 counts.** L90 says "2 jobs had an earlier attempt that reached a model; 623 completed on a retry". The data show 4 such jobs, all Haiku:
  - P0 `main-boo-L1-04`;
  - P10 `main-str-L2-04`, `main-seq-L4-01` and `main-str-L2-01`.

  773 jobs completed on a retry (623 + 150).
- **L85.** It says "09:40Z: … relaunched", but the runs started at 09:33:44Z.
- **L82.** It says "~16:40Z" for the weekly limit, but the last starts are at about 16:28Z.

**Resolution.** Correct these entries from the data. Mark which entries were written after the fact.

### 16. Token-cost statements (minor)

- **Discussion L12** ("paying roughly a tenth more in tokens"). Mean total tokens per response are 83,200 under P1 and 83,455 under P0 (−0.3%), because the roughly 81k-token input context dominates. Only output tokens rise (+10.6%).
- **Results L85** reports "+269 more output tokens" as if it were separate from the extra thinking. But `output_tokens` includes thinking tokens: output minus thinking is about 160 in every condition (P0 162, P1 160).

**Resolution.** Say "about a tenth more output (thinking) tokens; total tokens unchanged", and report output minus thinking.

### 17. Software versions unpinned (minor)

`requirements.txt` gives only lower bounds. My re-execution matched with:
- Python 3.13.18;
- numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2;
- pdfTeX TL2023.

**Resolution.** Commit a lock file recording the exact versions the authors used.

## Nits

- **Discussion L4.** "720 paired questions" should be "240 questions × 3 models = 720 (model, question) pairs".
- **`scripts/analyze_results.py` L147–150.** The docstring says the M1 interruption "is the only such gap". Each stage actually has three windows.
- **`scripts/analyze_results.py` L218.** `/ math.sqrt(1)` does nothing.
- **README:**
  - L10 has a leftover `<!-- RESULTS-SUMMARY -->` placeholder;
  - L57 and L102 tell readers to grade m3, which was never collected;
  - L19 promises reviews "and our responses".
- **ai_disclosure L8.** `research/peer_review/` now holds the brief and reviews 1, 2 and 4 (`29e59bf`, `c4bd9f8`). Review 3 and the responses are still missing. Complete it before submission.
- **Unused figures.** `fig1`, `fig8` and `fig9` are generated but never used in the paper.
- **`advisorModel` field.** Every subject row carries `"advisorModel": "claude-opus-5-5"` without explanation. State that `usage.iterations` shows no advisor calls.
- **Log L38.** "≥92% at every level": Opus pilot-1 P0 at level 3 is 11/12 = 91.7%.
- **Log L62.** "every response is a single API response": 6 of 144 pilot-2 responses have two.
- **Methods L50** ("Before inspecting the second pilot"). The rule commit `ecb7b61` (11:26:26Z) came after 100 of 144 pilot-2 responses had finished (the pilot ran 11:24:58–11:27:36Z). Accuracy was first printed at 11:29:14Z. Say "while pilot 2 was running, before its accuracy was computed".
- **Retry scripts committed after launch.** `115f32f` is 26 s after the 5 Dec relaunch; `5e7fc94` is about 9 s after the 8 Dec relaunch. The scripts in git do match what ran.
- **Pilot raw schema.** `results/raw/pilot*.jsonl` come from an older collector and lack `service_tiers`, `n_model_attempts` and `harness_errors`. Note this in the README.

## Recommendation: major revision

The released numbers are computationally reproducible end to end. The gold answers and integrity fields hold up, and the primary within-stage H1 result is robust to everything I found. But an undisclosed change of harness version and conversation context confounds the A/A check and every cross-stage contrast. Several integrity statements are false or unverifiable as written: released transcripts, the registration time and its git evidence, and grading only after collection. These must be corrected and disclosed, and the cross-stage results re-framed, before the paper's integrity claims can be accepted.
