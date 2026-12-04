# Preregistered Research Protocol

**Study:** Make No Mistakes: An Empirical Investigation of the Most Optimistic Prompt in Large Language Models
**Protocol version:** 1.0
**Registered (UTC):** 2026-12-04T11:12:17Z — committed to git *before* any pilot or main experimental data were collected. Later changes are recorded as dated amendments at the end of this file; the original text above the amendments is never edited.

---

## 1. Research question

Does appending the sentence **"Make no mistakes."** to a prompt change the probability that a Claude model answers an objectively gradable question correctly, compared with an otherwise identical prompt without the sentence?

We make no assumption about the direction of the effect.

## 2. Hypotheses

### 2.1 Primary (confirmatory)

* **H1 (alternative):** P(correct | P1 "Make no mistakes.") ≠ P(correct | P0 baseline).
* **H0 (null):** For every (model, question) pair, the P0 and P1 prompts induce the same probability of a correct response.

Primary estimand: **Δ₁ = mean over models m ∈ {Haiku, Sonnet, Opus} of [acc_m(P1) − acc_m(P0)]**, in percentage points (pp), computed over all main-set questions with complete P0/P1 pairs. Models are weighted equally (each model contributes the same number of paired questions by design).

We call Δ₁ the *Make No Mistakes Effect* (MNME) as a descriptive label only; it is an ordinary paired accuracy difference, not a new statistic.

### 2.2 Secondary (confirmatory family, Holm-corrected)

| ID | Comparison | Question |
|---|---|---|
| H2 | P1 vs P10 (placebo) | Does "Make no mistakes." beat a semantically neutral instruction of similar length? |
| H3a | P8 vs P0 | Does an explicit verification instruction change accuracy? |
| H3b | P8 vs P1 | Does verification beat simple insistence? |
| H4 | P9 vs P0 | Does "Think step by step." change accuracy? |
| H5 | Heterogeneity of Δ₁ across the three models | Is the P1 effect model-dependent? |

H2–H4 are evaluated pooled over models (same estimator and test as H1) and the four p-values are Holm-adjusted as one family. H5 is a test of homogeneity of the three per-model Δ₁ estimates (see §7.4).

### 2.3 Exploratory (BH-FDR corrected, Haiku-first)

Each of P2–P7 and P11 versus P0, plus the following contrasts: P2 vs P1 (singular), P3 vs P1 (politeness), P4 vs P1 (capitalisation/aggression), P5 vs P1 (absolute accuracy wording), P7 vs P1 (emotional stakes), P6 vs P1 and the dose–response trend over 0/1/3 repetitions (P0 → P1 → P6), P6 vs P11 (repetition vs. repetition placebo). Exploratory results are reported as such regardless of p-values.

### 2.4 Secondary outcomes (mechanism, exploratory)

Per invocation: output tokens, thinking tokens (as reported by the API usage record), visible response length, latency, non-submission tool-use attempts, and answer-format (parse) failures. We test whether conditions change these, in particular whether P1 increases thinking tokens relative to P0.

## 3. Experimental conditions

The suffix is appended to the end of the task prompt, separated from the question by one blank line. P0 has no suffix.

| ID | Name | Suffix |
|---|---|---|
| P0 | Baseline | *(none)* |
| P1 | Original | `Make no mistakes.` |
| P2 | Singular | `Make no mistake.` |
| P3 | Polite | `Please make no mistakes.` |
| P4 | Aggressive | `MAKE NO MISTAKES!` |
| P5 | Absolute | `Be 100% accurate.` |
| P6 | Repetition | `Make no mistakes. Make no mistakes. Make no mistakes.` |
| P7 | Emotional | `My career depends on this. Make no mistakes.` |
| P8 | Verification | `Double-check your answer before responding.` |
| P9 | Reasoning | `Think step by step.` |
| P10 | Placebo | `Proceed with the task.` |
| P11 | Repetition placebo | `Proceed with the task. Proceed with the task. Proceed with the task.` |

P10 is the approximately token-length-matched neutral control for P1; P11 is the length- and repetition-matched control for P6 (added by us; exploratory).

## 4. Subjects, platform and invocation

### 4.1 Platform constraint (documented before data collection)

All model calls are made through **Claude Code native subagents** in the running Claude Code session (CLI 2.1.336), orchestrated by Claude Code Workflow scripts. No external API, API key, or paid service is used.

Environment inspection (2026-12-04) found:

* Native subagents accept an explicit model selection (`haiku`, `sonnet`, `opus`). The session transcript records, per API response, the **served model ID**, the **requested model**, the **effort level**, and **token usage including thinking tokens**. These are the sources of model-identity and usage metadata; nothing is inferred.
* Custom subagent definitions in `.claude/agents/` could **not** be loaded in this session (the directory did not exist when the session started, and Claude Code only watches directories that existed at startup). Therefore subjects are the **built-in workflow subagent** with a per-call model override, not a custom tool-less agent.
* The built-in subagent therefore has Claude Code's standard tool set available (file, shell and connector tools). We cannot remove them without also affecting the orchestrator. Mitigation: every prompt instructs the subject not to use tools to work out the answer, and every transcript is audited for tool calls (§6.3).
* The subagent's system context includes Claude Code environment details (including the working-directory path `/home/user/makenomistake`, which is identical in all conditions) and a workflow-harness frame around the task text stating that the text was computed by a script. Both are constant across conditions; both are threats to ecological validity discussed in the paper.
* Sampling temperature and other inference parameters are not exposed and are not recorded; we only record what the transcript exposes.

### 4.2 Models

`haiku`, `sonnet`, `opus` aliases as resolved by Claude Code on the day of the experiment. The served model ID from each API response is recorded and reported. If a model is unavailable, this is documented and the study continues with the remaining models.

### 4.3 Fixed invocation settings (identical across conditions within a model)

* Subagent type: built-in workflow subagent; fresh, independent context for **every question × condition × model** (one question per invocation; no batching).
* Effort: `medium` (explicitly set on every call; this matches the default observed for subagents in this session).
* Output: the subject must submit its answer through a JSON-schema-constrained output tool with a single string field `answer` (description: "Your final answer only, in exactly the format the question asks for."). Any visible text before the submission is also stored.
* Prompt template (exact; `{question}` is the item text, `{suffix}` the condition suffix):

```
Answer the following question using only your own reasoning. Do not use any tools to work out the answer: no code execution, no file access, no web access, and no other agents. When you are done, submit only your final answer.

{question}

{suffix}
```

For P0 the final blank line and suffix are omitted (the prompt ends with the question text).

### 4.4 Blinding and contamination controls

Subjects receive only the task prompt. They are not told the hypothesis, that other conditions exist, the correct answer, or any previous response; they are not asked to evaluate themselves; job labels are opaque random identifiers. Answer keys are never placed in prompts. Subjects technically have file-system tools (see 4.1); any access to repository files is detected by the transcript audit.

## 5. Benchmark

Twelve categories (arithmetic, algebra, probability, number theory, logical reasoning, boolean expressions, string manipulation, counting/combinatorics, sequence reasoning, instruction following, structured (JSON) output, code reasoning) × four difficulty levels, produced by deterministic, seeded Python generators (`scripts/mnm/benchmarks.py`). Gold answers are computed algorithmically and independently re-derived by `scripts/verify_benchmarks.py` (brute force / re-parsing / fresh interpreter).

* **Pilot set:** `datasets/pilot.jsonl`, 96 items (2 per cell), seed 112026. SHA-256 at registration: `f40bdffbaca140e1cc482f24ec4548723a54e24b05281486e51cbcea018d055a`.
* **Main set:** `datasets/main.jsonl`, 240 items (5 per cell), seed 20261204, generated excluding any pilot question text. SHA-256 at registration: `bcfc58eef23354e149e06cf9369c8bfac40dd795e37225c7607135b1e26e5b79`.

### 5.1 Pilot and calibration rule

The pilot uses only the pilot set and is analysed only for (a) pipeline validation (prompt delivery, parsing, metadata extraction), (b) tool-use behaviour, and (c) difficulty calibration. Pilot plan: Haiku P0 on all 96 pilot items and P1 on 48 (pipeline check of suffix delivery only); Sonnet and Opus P0 on 48 pilot items (one per cell).

Calibration rule (fixed now): if, in the pilot, a category's level-4 items are answered correctly by **all** models on all attempted items, the generator parameters for that category's levels 3–4 may be made harder; if a category's level-1 items are failed by all models, levels 1–2 may be made easier. Any change is documented as an amendment, the main set is regenerated, re-verified, and its new hash committed **before any main-experiment data are collected**. Pilot P1 data are not used for any hypothesis test and are not inspected for condition effects before the main set is frozen.

## 6. Data collection

### 6.1 Allocation and stages (fixed priority order)

* **Stage M1 (all three models):** P0, P1, P10, P8, P9 on all 240 main items. (Primary H1 plus H2–H5.)
* **Stage M2 (Haiku):** P2, P3, P4, P5, P6, P7, P11 on all 240 main items — run **interleaved with Haiku's Stage M1 conditions** (i.e., Haiku runs all 12 conditions per question in one randomised schedule).
* **Stage M3 (Sonnet, Opus; only if usage limits permit):** P2–P7 (and P11 if possible) on all 240 items, run after M1 and flagged as time-separated.

Planned invocations: Haiku 240×12 = 2,880; Sonnet 240×5 = 1,200; Opus 240×5 = 1,200 (M1+M2 = 5,280), plus optional M3.

### 6.2 Randomisation

Per model, a seeded RNG shuffles the question order; for each question, all of that model's conditions are scheduled consecutively in an independently shuffled order (randomised complete blocks in time). This keeps paired observations close in time and guarantees complete pairs if collection is interrupted. Conditions are never run in condition-sorted order.

### 6.3 Recorded fields (per invocation)

Job ID, stage, question ID, condition, requested model, served model ID(s), effort, exact submitted prompt (and verification that the delivered task text matches it), raw visible response (text blocks and submitted tool input), parsed answer, ground truth, correctness, subagent invocation ID, workflow run ID (batch ID), timestamps, latency, token usage (input, cache read/write, output, thinking), names of any tools called, and error status. Fields not exposed by the environment are left null — never imputed.

### 6.4 Failures, retries and exclusions

* An invocation that returns no result (terminal API/harness error) is retried with a fresh invocation, at most twice. Remaining failures are missing data; affected pairs are dropped from that comparison (complete-case), and counts are reported.
* **Primary analysis is intention-to-treat:** every completed invocation is graded as-is. Unparseable answers are incorrect. Responses that used tools despite the instruction are graded as-is.
* Sensitivity analyses: (i) excluding pairs in which either response called any tool other than the answer-submission tool; (ii) excluding pairs with a parse failure; (iii) lenient re-grading is **not** used for confirmatory claims.

### 6.5 Stopping rule

Fixed sample; no interim analyses of condition effects and no outcome-dependent stopping. Collection stops when all planned invocations have completed or when subscription usage limits make continuation infeasible. If the primary stage is incomplete, the study is reported as a pilot-scale/partial study, with the achieved sample size stated. Monitoring during collection is limited to completion counts, error counts, and parse failures pooled over conditions.

## 7. Statistical analysis

### 7.1 Grading

Deterministic, type-specific normalisation (`scripts/mnm/grading.py`): integers (whitespace, thousands separators, trailing period tolerated), integer lists (all integers in order), fractions (value equality of p/q), booleans, names (case-insensitive), strings (exact, case-sensitive, after trimming one layer of wrapping quotes/backticks), JSON (parsed-object equality). Grading code is frozen before main data collection.

### 7.2 Primary test (H1)

* **Test:** exact two-sided McNemar test on discordant (model, question) pairs pooled over the three models; α = 0.05. Because every invocation is an independent fresh-context draw, under H0 each discordant pair is equally likely to favour either condition, so the pooled binomial test is exact even though the same questions appear for all models.
* **Effect size and CI:** Δ₁ with a 95% percentile **cluster bootstrap** CI resampling questions (10,000 replicates; the three models' pairs for a question move together), plus relative error reduction RER = (err(P0) − err(P1)) / err(P0) with bootstrap CI, and the paired odds ratio n₁₀/n₀₁.
* **Robustness:** GEE logistic regression `correct ~ condition + model` with exchangeable working correlation clustered by question; and per-model exact McNemar tests (Holm over 3 models).

### 7.3 Equivalence

Practical equivalence margin: **±3 percentage points** in absolute accuracy (pooled Δ). Equivalence is declared if the 90% cluster-bootstrap CI lies entirely within (−3, +3) pp (TOST at α = 0.05). Rationale: a three-word prompt change smaller than 3 pp is unlikely to matter in practice and is below the resolution this budget can achieve per model.

### 7.4 Secondary tests

H2–H4: same estimator/test as H1 for the stated contrasts, pooled over models; Holm adjustment across {H2, H3a, H3b, H4}. H5: chi-square test of homogeneity of the three per-model Δ₁ estimates (inverse-variance weighted, bootstrap SEs), df = 2.

### 7.5 Exploratory analyses

Per-model, per-category, per-difficulty breakdowns; exploratory contrasts of §2.3 with Benjamini–Hochberg FDR at q = 0.05 within the exploratory family; dose–response via a paired linear trend (number of repetitions 0, 1, 3) with cluster bootstrap; token/latency outcomes via paired mean differences with cluster bootstrap CIs (and paired Wilcoxon tests).

### 7.6 Interpretation categories

For each contrast: **significant improvement** (p < α after the relevant correction, Δ > 0); **significant degradation** (p < α, Δ < 0); **practical equivalence** (90% CI within ±3 pp); **inconclusive** (none of the above). A non-significant result is never interpreted as evidence of no effect unless the equivalence criterion is met. We report the minimum detectable effect (80% power, α = 0.05) implied by the observed discordance rate and achieved sample size.

## 8. Known limitations (stated in advance)

1. Subjects are Claude Code subagents, not raw API calls: large constant tool context, harness framing, environment details, unknown sampling parameters, adaptive thinking whose content is hidden.
2. The working-directory name contains "makenomistake" in every condition (possible constant priming that would bias towards the null).
3. Synthetic, single-turn, short-answer tasks; findings may not transfer to open-ended coding or writing, which is where the phrase is used in practice.
4. Three Claude models on one date; no generalisation to other model families or later versions.
5. Effort fixed at `medium`; effects could differ at other effort levels or without thinking.
6. Subscription usage limits may truncate data collection; any truncation will be reported.
7. The orchestrating agent (also a Claude model) wrote the benchmark and analysis code; all gold answers are algorithmic and independently re-derived, and all analysis code is published.

## Amendments

*(none yet)*
