# Peer review: "Make No Mistakes: An Empirical Investigation of the Most Optimistic Prompt in Large Language Models"

*Reviewer 2 of 4: machine-learning researcher (prompting and LLM evaluation). Written by a fresh-context Claude Code subagent with read-only access to the repository, briefed with `research/peer_review/brief.md`. Saved verbatim; responses are in `responses.md`.*

**Reviewer perspective:** machine-learning researcher working on prompting and LLM evaluation. I focused on construct validity, external validity, ceiling and floor effects, the choice of control prompts, the mechanism outcomes, and how fairly the paper treats related work.

**What I checked:** I read every section of `paper/`, the protocol and its amendment, the experiment log, the generators, grader, collector, plan builder and analysis code, and the figures. I re-derived numbers from `results/processed/graded_main.csv`, `results/raw/m1.jsonl`, `results/raw/m2.jsonl` and `results/processed/analysis_main.json` with read-only Python. I modified nothing in the repository.

## Summary of the submission

The study runs Claude Haiku, Sonnet and Opus (served as `claude-*-5-5`) as fresh Claude Code Workflow subagents at medium effort. Each subagent answers one of 240 procedurally generated, exactly gradable questions (12 task families × 4 levels × 5 items) through a structured-output tool. Each question is asked under six conditions:

- P0: no suffix (baseline)
- P1: "Make no mistakes."
- P10: "Proceed with the task." (placebo)
- P8: "Double-check your answer before responding."
- P9: "Think step by step."
- P0r: a byte-identical replicate of P0, collected in the second stage

That gives 4,320 graded responses. The headline claims are:

- The Make No Mistakes Effect (P1 − P0) is +0.7 pp, with a 90% CI inside the preregistered ±3 pp margin.
- The phrase is equivalent to the placebo and to the double-check prompt.
- The phrase raises thinking tokens and latency by about 11%.
- An A/A re-run moved accuracy more than the phrase did.

## Strengths

- **Strong infrastructure.** The preregistration, the amendment trail and the logging are unusually careful. The served model ID, effort level and delivered-prompt integrity are read from the transcripts, not assumed.
- **Well-chosen controls.** Including both a placebo arm and an A/A arm is the right instinct. The placebo also works as intended on the mechanism outcome. P10 vs P0 thinking tokens have a median per-pair ratio of 0.996, with 48% of pairs higher. So the P1 thinking increase (69% of pairs higher, median ratio about 1.08) is specific to the phrase's content, not an effect of adding any suffix. This is the paper's most solid behavioural finding.
- **Honesty about the benchmark.** The authors state openly that the benchmark was too easy, and they report the relative error reduction (RER) alongside the absolute effect.
- **Numbers reproduce.** Every number I checked against the released data matched (list at the end).

## Major issues

### M1. The equivalence claim comes from mixing in ceiling items; on the informative items it does not hold (major)

**Evidence that most of the benchmark carries no information:**

- At baseline, 6 of 12 families are at 100% for every model (I confirmed this from `graded_main.csv`).
- 148 of 240 questions were answered correctly by every model under every condition.
- 81% of (model, question) pairs are correct in all six conditions.
- Only 49 of 720 P0 responses are wrong.

So about half of the 720 H1 pairs cannot improve. A ±3 pp absolute margin on this mixture is roughly ±44% of the baseline errors. The paper concedes this (`results.tex:29`, `discussion.tex:8`). But the abstract (`abstract.tex:2`), the Results sentence "on this benchmark, the phrase neither raises nor lowers accuracy by as much as three percentage points" (`results.tex:18`), and the conclusion (`conclusion.tex:4`) all lead with equivalence.

**My reanalysis (post hoc, exploratory).** I identified the informative items using only data that are independent of the P0 and P1 draws:

- **Pairs with an error in stage M2.** I took the 94 (model, question) pairs where any of P0r, P8 or P9 was wrong. On those pairs:
  - H1 = **+8.0 pp**, 90% CI [−2.1, +18.2], with n10/n01 = 20/12 and exact McNemar p = 0.22. Accuracy went from 63.8% to 72.3%.
  - H2 (P1 vs the placebo) = +7.8 pp, 90% CI [−2.7, +18.3].
- **Families below 100% at P0r.** These are 7 families and 420 pairs. H1 = +2.6 pp, 90% CI [−0.2, +5.5].

On neither subset is the result "equivalent" under the paper's own rule. None of this shows that the phrase works. It shows that the equivalence verdict describes the item mix, not the phrase.

**The benchmark also failed the authors' own calibration target.** The pilot-2 acceptance rule (`protocol.md:194`) required every model to score ≤ 90% at baseline. In the main set, Sonnet scored 94.6% and Opus 96.7%. The paper never says this.

**To resolve:**

- Report H1 and H2 on an informative subset defined independently of P0 and P1, as above, labelled exploratory.
- Say in the abstract and conclusion that equivalence holds only for absolute accuracy on this mostly-solved mix.
- Remove "make about as many mistakes" (`abstract.tex:2`) or qualify it with the RER interval.
- Ideally, collect new data cheaply. Re-sample the roughly 90–130 non-ceiling (model, question) pairs 10–20 times per condition, as the Prompting Science Reports cited in the paper do. That buys far more power per invocation than adding items. Pair it with a margin stated in relative terms.

### M2. There is no positive control, so the setup's sensitivity is not shown (major)

None of the five manipulations moved accuracy (`hypothesis_table.tex`, `exploratory_table.tex`). With no condition known to change accuracy in this harness, the design cannot separate two explanations:

1. The phrase has no effect.
2. This setup cannot detect suffix-level effects at all. Candidate reasons are the ceiling, a 77k-token agentic system prompt, medium effort with adaptive thinking, and a script-computed task frame.

An equivalence claim needs this kind of check (in clinical non-inferiority trials it is called "assay sensitivity"). The A/A arm measures noise, not sensitivity.

**To resolve:** Add a manipulation with a known effect on the informative items. Examples:

- effort low vs medium vs high
- an instruction known to suppress deliberation, such as "Answer immediately"
- the vendor-recommended wording "Think the problem through before you answer." (see M7)

Show that it moves accuracy detectably. If that is not possible, state plainly that the study cannot establish that the setting could have shown an effect of the phrase, and weaken the equivalence interpretation to match.

### M3. Construct validity: what counts as a "mistake" here (major)

The benchmark measures exact, tool-free recall or long serial computation. The paper generalises that to "mistakes" (title, abstract, `discussion.tex:12`, `conclusion.tex:4`). Several features undercut the generalisation.

**(a) Some families measure memorised tables, which contradicts the contamination claim** ("procedurally generated, which reduces contamination concerns", `related_work.tex:12`; also `limitations.tex:8`):

- Partition numbers p(n) for n in [101, 220] (`benchmarks.py:326-334`) and exact dice-sum probabilities for 7–10 dice (`benchmarks.py:108-117`) are standard tabulated sequences.
- Opus answers the 10-dice items with a median of 312 thinking tokens (maximum 590) and is 100% correct. That is far too few tokens for inclusion–exclusion with 10 dice.
- Opus's median on the partition items is 482 tokens.
- Haiku's 21 partition refusals explicitly cite memorised anchor values, for example "p(120) = 1,844,349,560" and "p(200) = 3,972,999,029,388" (rows `main-com-L4-0x` in `graded_main.csv`).

**(b) Many errors are off-by-one letter counts.** Of the 93 P0 and P1 errors, 27 come from the string-counting items. Of those 27, 24 are off by exactly 1. These are counts over 300–600-character strings drawn from 4–5 letters (`benchmarks.py:270-278`). This is a tokenisation-bound perception problem, unlike the careless slips the folklore is about. Another 26 errors are word-list pipelines.

**(c) Abstentions count as mistakes.** The 21 partition refusals are arguably the calibrated behaviour that "Make no mistakes" asks for. There is no option to abstain, so the documented "safety tax" mechanism (`ebrahimzadeh2026needles`; also `lin2022truthfulqa`, which is in the bib but not cited) cannot be observed.

**(d) "Level" is a template index, not a difficulty scale.** In the string family, L1 (reverse) is 93% correct at P0, L2 (count in 300 characters) 53%, L3 (Caesar shift) 100%, and L4 (count in 600 characters) 40%. In combinatorics, L4 is the partition template. Yet `results.tex:8` and `results.tex:61`, Figure 5, and `discussion.tex:8` ("the harder strata… level 4 +3.9 pp") read level as difficulty.

**To resolve:**

- Add a table that classifies every baseline and treatment error (counting slip, sort/pipeline slip, recall failure, abstention, format failure).
- Report H1 by error type or by family rather than by level.
- Remove or qualify the contamination claim for the dice and partition families.
- Describe the construct accurately in the title and abstract, for example "accuracy on exact, tool-free computation".

### M4. External validity of the harness: the phrase arrives without user authority, and tools are forbidden (major)

**The framing.** `limitations.tex:5` says the harness frame states that the task text "carries no user authority". So the suffix reaches the model as script-computed text explicitly stripped of user standing. The phrase's plausible mechanism is pragmatic: it signals what the user wants and what is at stake. This framing could plausibly weaken that signal.

**The ecological-validity claim is inaccurate.** The same paragraph says "this is how many users actually meet the phrase: inside an agentic coding tool". That is not so. Users type the phrase as a user turn to the main agent. They do not send it through a de-authorised subagent task frame.

**Missing details:**

- The frame text is not reproduced anywhere. Only "[Workflow harness — computed task]" (`experiment_log.md:24`) and the marker "The computed task text follows:" (`collect_results.py:34`) appear.
- The roughly 77k-token system prompt is not characterised. It may already contain accuracy or verification guidance, which would make the suffix redundant.
- Haiku's system prompt hash differs from Sonnet's and Opus's (`raw/*.jsonl`: `system_hash` 3644403277 for Haiku vs 483444025 for Sonnet and Opus). So H5 (does the effect differ by model?) confounds model with system prompt.

**Tools.** Each subject sees about 60 tools but is told not to use them (`methods.tex:10`). That removes the main channel through which the phrase might help in its natural setting: more verification, such as running tests.

**To resolve:**

- Quote the frame verbatim.
- Delete the "how users meet the phrase" sentence or correct it.
- Summarise the relevant parts of the subagent system prompt (or at least whether it contains accuracy or verification instructions).
- Report system and tool hashes per model.
- Ideally, replicate H1 on the informative subset with the phrase delivered as an ordinary user turn, and say clearly that the conclusions do not cover agentic use with tools.

### M5. The mechanism outcomes are partly redundant, partly misreported and over-interpreted (major)

**(a) "Output tokens" are not an independent outcome.** `output_tokens` includes thinking (`collect_results.py:91-94`). The reported +269 output tokens is the +270 thinking tokens restated (`results.tex:85`, `macros.tex`). Non-thinking output did not change (P1 − P0 = −1.6 tokens).

**(b) The claim about P9 is wrong.** `results.tex:85` says P8 and P9 "raised thinking by similar amounts (+14% and +16%)… All three instructions are heard and acted on". The +16% for P9 is a difference of means, driven by a few very long responses (the maximum is 86,645 tokens).

| P9 vs P0r, thinking tokens | Haiku | Sonnet | Opus |
|---|---|---|---|
| Pairs where P9 thought more | 56% | 53% | 50% |
| Wilcoxon p | 0.05 | 0.08 | 0.69 |
| Median per-pair ratio | 1.023 | 1.012 | 1.001 |

For comparison, P8 shows 69–75% of pairs higher, with p < 1e-7 for every model. What P9 does change is non-thinking output for Sonnet and Opus (Wilcoxon p ≈ 1e-11), even though visible text and answer length are unchanged. This accounting gap needs an explanation.

**(c) The per-model ranking depends on the mean.** "Largest for Opus (+23%)… +13% Sonnet… +7% Haiku" (`results.tex:85`) is a ratio of means. Opus's P10 vs P0 is also +13% by means. The median per-pair ratios for P1 vs P0 are 1.08 (Haiku), 1.11 (Sonnet) and 1.08 (Opus), so the ordering does not hold.

**(d) The deliberation claim is unsupported.** "In this setting, extra deliberation is not what limits accuracy" (`results.tex:85`, echoed in `discussion.tex:6` and the section title) does not follow:

- The phrase changed deliberation by only about 8% at the median.
- Within discordant pairs, the correct response used more thinking in 491 of 831 pairwise comparisons across conditions (59%). These comparisons are not independent. Two contrasts are individually significant: P8 vs P0r, 34/52 (p = 0.036), and P10 vs P0, 38/57 (p = 0.016).

**(e) The cost claim mixes token types.** "Paying roughly a tenth more in tokens" (`discussion.tex:12`) conflates output tokens with total tokens. Each call also uses about 77k input tokens, so +270 tokens is about 0.3% of the total.

**To resolve:**

- Replace "output tokens" with non-thinking output tokens.
- Report per-model medians or log-ratios and the fraction of pairs that increased.
- Correct the P9 statement.
- Drop the per-model ranking, or base it on robust statistics.
- Remove the deliberation claim, or test it by manipulating effort (see M2).
- State cost as a share of total tokens or of billed cost.

### M6. Drift between stages is not reported, and the A/A headline is over-read (major)

**The environment was not constant.** `methods.tex:10` says "All of this was constant across conditions". But every one of the 106 Dec-8 M2 jobs ran with 64 tools (tool hash 191496829) instead of 60 (3279208203), about 2.2k more context tokens (`results/raw/m2.jsonl`, fields `n_tools` and `tools_hash`).

**Byte-identical prompts behaved differently across stages.** P0 (stage M1) and P0r (stage M2) differ in how often a visible text preamble precedes the submission: 5.0% vs 1.1%, with 32 vs 4 discordant pairs (exact McNemar p < 1e-4). For Haiku the rates are 9.6% in M1 and 3.9% in M2. The rate of responses that needed two API calls shows the same stage pattern.

**Consequences:**

- The A/A contrast measures drift plus sampling noise, not sampling noise alone.
- "Re-running an identical baseline prompt moved accuracy by +1.1 points, more than the phrase did" (`abstract.tex:2`) and "the MNME is indistinguishable from re-running the same prompt" (`results.tex:58`, `discussion.tex:10`) compare a within-stage contrast with a cross-stage one.

**To resolve:**

- Report the tool and system hashes per collection window.
- Disclose the change in tool set.
- Use within-stage disagreement as the noise reference. P10 vs P0 disagree on 7.9% of pairs and P1 vs P10 on 7.5%. Alternatively, run a within-stage A/A.
- Rephrase the A/A claim in the abstract accordingly.

### M7. The discussion's recommendation is not supported by the study, and vendor guidance that predicts the results is not engaged (major)

**The recommendation was never tested.** `discussion.tex:12` and `conclusion.tex:4` recommend that readers "describe the mistakes you want avoided". No condition tests a specific instruction. The only support is grey literature on fabrication in field extraction (`eahd2026folklore`), which is a different construct.

**Anthropic's documentation is cited but not engaged** (`related_work.tex:10`). According to the authors' own notes (`literature_review.md:468-494`), it says:

- For Sonnet 5.5, on reasoning tasks with JSON output at low or medium effort, the model "often answers without thinking first", and "Think the problem through before you answer." raises accuracy. That is exactly this paper's setting. The paper's own data contradict the premise: Sonnet thought in 99.6% of responses. The authors should discuss why.
- For Opus 5, "double-check" instructions "add cost without improving results".
- For Opus 5.5, removing "think carefully" instructions gave faster replies with no clear quality loss.
- `meincke2025psr2` likewise reports that chain-of-thought (CoT) prompting on reasoning models adds tokens and time for marginal gains.

So the mechanism finding (more tokens, no accuracy gain) was anticipated by this prior work. The paper presents it as its own insight in the discussion title and `discussion.tex:4`.

**The comparison wordings are dated.** P9 uses the 2022 wording "Think step by step." rather than the vendor-recommended "think the problem through". With thinking always on, it also conflicts with the header's "submit only your final answer" and the schema field "Your final answer only".

**To resolve:**

- Label the advice as untested speculation, or add a specific-instruction arm.
- Discuss the vendor predictions and how the results relate to them.
- Credit prior work for the tokens-without-accuracy pattern.
- Explain why the P9 wording was chosen over the vendor-recommended one.

## Minor issues

1. **Prior informal tests are mischaracterised** (`introduction.tex:4`). The intro says they "use a handful of runs per condition and report confidence intervals wide enough to include large effects in either direction". That fits Spielerando (14 per arm). It does not fit Luu (80 runs per arm per effort level, 160 per condition; `literature_review.md:46`) or eahd (95% range −2.2 to +6.6 pp, which excludes large effects). It also contradicts the paper's own `related_work.tex:4` ("about 80 runs per arm"). *Fix:* describe each test accurately.

2. **The sign of the eahd result is unclear** (`related_work.tex:4`). "+2.1 pp (−2.2 to +6.6) on fabricated fields" is an *increase* in fabrication (69.4% → 71.5%), a slight harm. *Fix:* state the direction.

3. **Citations are lumped together** (`related_work.tex:8`, `discussion.tex:6`).
   - `dokme2026temper` reports consistent 2–10 pp *losses* from emotionally rewriting the problem, not "small or null" effects.
   - `meincke2025psr1` concerns politeness and commanding prefixes, not exhortation.
   - `meincke2025psr3` tested Gemini 1.5/2.0 Flash, GPT-4o and o4-mini, which are not "current models" in December 2026.

   *Fix:* separate and describe each.

4. **Self-correction work is misdescribed** (`related_work.tex:10`). "Intrinsic self-correction within a single response": `huang2024cannot` studies multi-turn, after-the-fact self-correction prompts on 2023 non-reasoning models, and `tyen2024cannot` studies locating mistakes. *Fix:* reword.

5. **Citations for "benefit shrinks or disappears for models that already reason"** (`related_work.tex:10`).
   - `liu2024mindyourstep` shows CoT hurting on task types where deliberation also hurts humans.
   - `gema2025inverse` uses constructed inverse-scaling tasks.
   - `sprague2025cot` finds that CoT helps *mainly on math and symbolic reasoning*, which describes this benchmark and cuts against the paper's framing.

   *Fix:* cite precisely and address Sprague's prediction.

6. **A vendor document is cited as "the literature"** (`limitations.tex:7`, citing `anthropic2026sonnet55`). *Fix:* call it vendor guidance.

7. **"Adequately powered"** (`related_work.tex:14`). The paper's own RER CI is −27% to +36%, and no per-model estimate is equivalent. *Fix:* say "powered for a ±3 pp pooled absolute effect".

8. **The title generalises to "Large Language Models"**, while `limitations.tex:12` says "certainly not to 'LLMs' in general". *Fix:* name Claude in the title or subtitle.

9. **The placebo is not purely "semantically neutral"** (`methods.tex:19`). "Proceed with the task." is a mild procedural imperative. Its null effect on thinking and accuracy is reassuring and should be reported as evidence that it is neutral. A placebo matched in syntactic form (a "Make no X." sentence with irrelevant X) would control for the form of the instruction more tightly. *Fix:* soften "semantically neutral" and report the P10 vs P0 thinking result in the mechanism section.

10. **Token accounting is unexplained.** For Opus, P9 non-thinking output rises from 118 to 234 tokens, while visible text and answer length are unchanged. Sonnet's non-thinking output is 232 at P0 vs 153 at P0r. *Fix:* document what `output_tokens − thinking_tokens` contains in this harness.

11. **Latency** is wall-clock time between transcript timestamps (`collect_results.py:117-119`) under concurrent workflows. It adds little beyond tokens and shows drift between stages (P0r − P0 median +275 ms). *Fix:* present it as a secondary outcome and note the concurrency.

12. **The peer-review directory is empty.** `ai_disclosure.tex:8` (and the README) point to reviews in `research/peer_review/`, which contains nothing. *Fix:* populate it or reword.

13. **The calibration outcome is not stated.** The v3 main set would have failed the pre-written v2 acceptance rule for Sonnet and Opus (see M1). `methods.tex:50` should say so.

## Nits

- `methods.tex:61`: "run consecutively" should be "launched in shuffled order under a concurrency cap". The workflows use `parallel()`, and the three conditions for a question start a median of about 10 s apart.
- The Figure 10 caption repeats "Thinking tokens are counted from the usage block".
- The header of `references.bib` says Holm (1979) was "deliberately NOT included", but `holm1979simple` is present and cited.
- `jozefiak2026lazyprompt` (effort settings interact strongly with outcomes on these exact models) and `lin2022truthfulqa` (careful instructions buy truthfulness through abstention) are in the bib but not cited, though both are relevant to M3 and M4.
- `discussion.tex:4`: "optimistic mainly about its own cost-effectiveness" is rhetoric that adds nothing.

## Claims I verified against the data (all match)

- **Accuracy table:** Haiku 88.3, 89.6, 90.4, 90.4, 87.1, 88.3; Sonnet and Opus also match.
- **Baseline error and families:** pooled P0 error 6.8%; 6 families at 100% at baseline; family accuracies 72% (string), 75% (instruction following) and 87% (combinatorics).
- **H1 counts:** n10/n01 = 33/28 overall; per model 17/12, 10/8 and 6/8; discordance 8.5%.
- **A/A:** discordance 6.9%.
- **P9 per-model gains and losses:** 12/18 (Haiku), 4/14 (Sonnet), 6/3 (Opus).
- **Strata:** level 4 n10/n01 = 15/8; structured output 0 gained / 3 lost.
- **Parse failures:** 25, of which 21 are partition refusals.
- **Thinking tokens:** +270 (+11%), and +343 vs the placebo; pairs with more thinking: 69% (P1 vs P0), 48% (placebo), 50% (A/A).
- **Latency:** +11%.

## Recommendation: major revision

The infrastructure, preregistration and data release are strong, and the numbers reproduce.

But the headline "practical equivalence" depends on a benchmark that is about half at ceiling. On independently identified informative items, the estimate is +8 pp and not equivalent. The study also has no positive control to show that the setup could detect a suffix effect. And it delivers the phrase in a de-authorised, tool-forbidden subagent frame that the paper wrongly presents as the typical user experience.

Several headline interpretations go beyond the evidence:

- the A/A comparison, which mixes in drift between stages
- "all three instructions are acted on" and "deliberation is not what limits accuracy"
- the advice to "describe the mistakes"

These need correcting, and the related-work framing needs to be made fair, before the conclusions can be accepted as stated.
