# Statistical review: "Make No Mistakes" (paper/main.tex)

*Reviewer 1 of 4: statistician (paired designs, multiple testing, equivalence testing). Written by a fresh-context Claude Code subagent with read-only access to the repository, briefed with `research/peer_review/brief.md`. Saved verbatim; responses are in `responses.md`.*

**Reviewer perspective:** statistician working on paired designs, multiple testing and equivalence testing.

**Scope:** I read the protocol and amendment A1, the experiment log, `scripts/analyze_results.py`, `scripts/make_paper_tables.py`, `scripts/collect_results.py`, `scripts/build_plan.py`, every paper section and every generated table. I recomputed the numbers from `results/processed/graded_main.csv` and `results/raw/m{1,2}.jsonl` with my own read-only code. Scratch scripts are in `/tmp/review_statistics/`. I changed no repository file.

## 1. What I verified independently

| Quantity | Paper | My recomputation | Agrees |
|---|---|---|---|
| P0 / P1 pooled accuracy | 93.2 / 93.9 % | 93.194 / 93.889 % | yes |
| Δ₁ (equal model weights) | +0.7 pp | +0.694 pp | yes |
| n₁₀ / n₀₁ (pooled) | 33 / 28 | 33 / 28 | yes |
| Exact McNemar p (pooled) | 0.609 | 0.6089 (mid-p 0.526) | yes |
| Haiku: acc, Δ, n₁₀/n₀₁, p | 88.3→90.4, +2.1, 17/12, 0.458 | 88.33→90.42, +2.08, 17/12, 0.4583 | yes |
| Sonnet | 94.6→95.4, +0.8, 10/8, 0.815 | same | yes |
| Opus | 96.7→95.8, −0.8, 6/8, 0.791 | same | yes |
| Discordance rate; baseline error rate | 8.5 %; 6.8 % | 8.47 %; 6.81 % | yes |
| 90 % CI (bootstrap) | [−1.1, +2.5] | [−1.11, +2.50] (own resampler, different seed); analytic cluster SE 1.12 pp | yes |
| 95 % CI | [−1.4, +2.9] | [−1.53, +2.92] | yes, within bootstrap Monte Carlo error (see n2) |
| TOST p (normal approximation, cluster SE) | not reported | 0.020 (upper), <0.001 (lower) | equivalence holds |
| GEE odds ratio, p | 1.12, 0.533 | 1.124, 0.533; clustering on (model, question) instead gives p = 0.52 | yes |
| H5 Q, p | 1.25, 0.534 | 1.25, 0.534 | yes |
| Holm (H2–H4; per model), BH (exploratory) | as tabled | recomputed by hand from the raw p values | yes |
| Same-window H1 | 701 pairs, +0.6, p = 0.699 | 701, +0.58, 0.699 | yes |
| Thinking tokens: +270 (+11 %); share of pairs with more thinking under P1 / P10 / P0r; per-model relative change | 69 / 48 / 50 %; Haiku +7, Sonnet +13, Opus +23 % | 69.3 / 47.6 / 50.1 %; +7.3, +12.7, +22.8 % | yes |
| Parse failures, tool calls | 25 (Haiku only; 21 partition-number items, 4 probability), 1 (Haiku P0r) | same | yes |

**Data-integrity checks:**
- Re-grading all 4,320 raw responses in memory with the frozen grader (`scripts/mnm/grading.py`) gives **0 mismatches** with `correct`.
- Every row's condition label matches its prompt suffix.
- There are no duplicate (model, question, condition) rows.
- The M1 plan is reproduced exactly from seed 7101. The condition-by-position imbalance in M1 (simulated permutation-null p ≈ 0.008) is therefore chance under a valid randomisation. It is irrelevant for fresh-context accuracy.

**Implementation checks.** In `analyze_results.py`, the Holm (l.53–60) and BH (l.63–71) implementations, the exact McNemar (l.46–50), the Clopper–Pearson-based paired odds-ratio CI (l.201–205) and the vectorised multinomial cluster bootstrap (l.104–144) are correct. The classification rule (l.224–236) implements protocol §7.6 as written.

**Bottom line on the primary hypothesis.** H1 is computed correctly. Its classification as "practical equivalence" under the preregistered ±3 pp absolute margin is reproducible and robust:
- TOST p ≈ 0.02;
- the GEE model, the parse-failure exclusion and the same-window restriction all agree;
- the decision sits 0.5 pp inside the margin, well beyond bootstrap Monte Carlo error.

The problems below concern secondary claims, framing and preregistered reporting, not the primary computation.

## 2. Major issues

### M1. "Equivalent to an explicit request to double-check" is a cross-stage claim, and it does not survive the design's own drift calibration
- **Where:** abstract.tex l.2 ("The phrase was also equivalent … to an explicit request to double-check"); discussion.tex l.4; conclusion.tex l.4 ("practically equivalent … to an instruction to double-check").
- **The problem:**
  - The claim rests only on H3b (P8 in stage M2 vs P1 in stage M1). Amendment A1.4 itself flags this contrast as cross-stage.
  - The cluster bootstrap over questions treats any stage shift as zero bias.
  - The study added the P0r replicate precisely to measure that shift. It estimates M2 − M1 at **+1.1 pp (95 % CI −0.8 to +3.1)**, so a drift of about 3 pp cannot be excluded.
  - I built the drift-corrected contrast that P0r makes possible, (P8 − P0r) − (P1 − P0), with a question-cluster bootstrap (B = 20,000). It gives **−0.97 pp, 90 % CI [−3.47, +1.53]**. This is not within ±3 pp, so the result is *inconclusive* under that analysis.
  - Equivalence is not transitive. H1 (P1 ≈ P0) and H3a (P8 ≈ P0r) being separately equivalent does not imply P8 ≈ P1.
  - The same applies to the exploratory P9 vs P1: drift-corrected −2.5 pp, 90 % CI [−5.0, 0.0].
- **Resolution:**
  - In the abstract, discussion and conclusion, either drop the P8 ≈ P1 equivalence claim, or qualify it as "cross-stage; assumes no drift between stages".
  - Report the drift-corrected contrast (or a model with a stage term) as a sensitivity analysis, and state that under it H3b is inconclusive.
  - The within-stage claims (P1 ≈ P0, P1 ≈ P10, P8 ≈ P0r) can stand.

## 3. Minor issues

### m1. The preregistered minimum detectable effect (MDE) is not reported, and "adequately powered" is unsupported
- **Protocol:** §7.6 (protocol.md l.173) requires reporting the MDE at 80 % power.
- **The paper:** the MDE is computed (analyze_results.py l.215–218; `\MNMEmde` = 3.1 in macros.tex l.14) but never used.
  - The pooled MDE is 3.1 pp. That is about the size of the equivalence margin and about 46 % of the baseline errors.
  - The per-model MDEs are roughly 4.4–6.2 pp.
  - With true Δ = 0 and SE ≈ 1.1 pp, the probability of declaring equivalence was only about 74 %.
  - related_work.tex l.14 calls the study "adequately powered", but the protocol contains no a priori power analysis.
- **Resolution:** report the MDE (pooled and per model) in the Results. Delete or justify "adequately powered".

### m2. The stratified "positive where errors are common" pattern is vulnerable to regression to the mean
- **Where:**
  - results.tex l.61 and the Fig. 4 caption (l.73, "Families at 100 % can only get worse"; families sorted by Δ and labelled with P0 accuracy);
  - discussion.tex l.8 ("The only places where errors were common enough to show an effect are the harder strata. There the point estimates were positive (level 4: +3.9 pp)").
- **The problem:** Δ = P1 − P0 shares P0's sampling noise with the stratifier "baseline (P0) accuracy". Even under the null, strata where P0 happened to do badly drift toward Δ > 0, and strata where P0 scored 100 % can only show Δ ≤ 0. My checks:
  - **Level 4 against other baselines.** At level 4, P0 accuracy (87.2 %) was lower than P10 (89.4 %) and P0r (90.0 %). Against those baselines the level-4 effect is **+1.7 pp (vs P10)** and **+1.1 pp (vs P0r)**, not +3.9 pp.
  - **Interaction with independently measured difficulty.** I defined item difficulty only from conditions outside the contrast: a pair is "hard" if P10 or P0r failed. The cluster-robust interaction is **p = 0.54**: Δ = +4.3 pp on 70 hard pairs vs +0.3 pp on 650 others.
  - **Noise level.** The same procedure applied to the placebo (P10 − P0, with difficulty taken from P1 and P0r) gives −7.0 pp on its "hard" pairs. Differences of this size are within noise.
  - **Family level.** A family-level correlation persists (r = −0.82 with independent difficulty). But it rests on 12 points, 6 of them ceiling families.
- **Resolution:**
  - Stratify by difficulty measured independently of the contrast (P10/P0r, or the mean of P0 and P1).
  - Report a single interaction test.
  - Temper discussion.tex l.8, and label the Fig. 4 ordering as descriptive.

### m3. The exploratory family is a post hoc replacement, not a restriction
- **Where:** methods.tex l.76 ("the family contains the contrasts that the collected conditions allow"); appendix.tex l.13 ("restricted to the contrasts that were collected").
- **The problem:** protocol §2.3 (l.40) lists P2–P7 and P11 vs P0, the wording variants vs P1, and P6 vs P11. **None** of the four reported exploratory contrasts (P10 vs P0, P10 vs P0r, P9 vs P1, P9 vs P8) is on that list. They were fixed in the log before any inspection (experiment_log.md l.86), which is good, but they are not preregistered.
- **Resolution:** describe them as a new exploratory family, defined in the log before the analysis, and list this as a deviation.

### m4. Equivalence claims are not multiplicity-adjusted
- **The problem:** Holm is applied only to the superiority p values (analyze_results.py l.378–382). Equivalence uses unadjusted 90 % CIs for each member of the four-test family.
- **Here it makes no difference.** My TOST p values (normal approximation, cluster SE) are:

  | Contrast | TOST p | Holm-adjusted |
  |---|---|---|
  | H2 | 0.017 | 0.034 |
  | H3a | 0.003 | 0.011 |
  | H3b | 0.004 | 0.013 |
  | H4 | 0.13 | 0.13 |

  All three "equivalent" labels survive the adjustment.
- **Resolution:** report the TOST p values with Holm adjustment (one sentence and one table column).

### m5. The mechanism language goes beyond the design
- **Where:** results.tex l.85 ("In this setting, extra deliberation is not what limits accuracy"; "All three instructions are heard and acted on"); discussion.tex l.6 ("Spending more thinking tokens did not fix these errors").
- **The problem:** the experiment randomises the prompt, not the amount of thinking, and there is no mediation analysis. Within the discordant H1 pairs, correctness tracks thinking:
  - pairs that P1 fixed used **+800** more thinking tokens under P1 (mean; median +322);
  - pairs that P1 broke used **−1,459** (mean; median +46.5).
- **P9 in particular:** its thinking increase is a mean effect only. The medians are 1,302 (P9) vs 1,305 (P0r), Wilcoxon p = 0.015.
- **Labelling:** thinking tokens were preregistered as an exploratory outcome (protocol §2.4), but the abstract presents them as a headline finding.
- **Resolution:** rephrase to "the phrase raised thinking by about 11 % without a detectable change in accuracy". Label the token outcomes as exploratory.

### m6. The practical advice overstates cost and generality
- **Cost:** discussion.tex l.12 says users are "paying roughly a tenth more in tokens". The +11 % applies to output and thinking tokens only. Total tokens per invocation (about 83k including the cached context) changed by −0.3 % (P1 83,200 vs P0 83,455). The +11 % latency figure is correct.
- **Generality:** the advice is addressed to a user of a single model, but per-model equivalence is not established. Haiku's 90 % CI is [−1.7, +5.8] pp, which covers up to about half of Haiku's 11.7 % baseline errors.
- **Resolution:** say "output tokens", and state that "no measurable gain" refers to the result pooled over three models.

### m7. The A/A comparison in the abstract compares noisy point estimates
- **Where:** abstract.tex l.2 ("Re-running an identical baseline prompt moved accuracy by 1.1 points, more than the phrase did").
- **The problem:**
  - Both estimates have SE ≈ 1 pp.
  - The A/A contrast is cross-stage and not significant (p = 0.32).
  - "Moved" implies a real shift.
- **What does hold:** "about as often" is fair. Discordance is 6.8–8.5 % across all contrasts, and the P1/P0 vs P0r/P0 discordance difference has McNemar p = 0.18.
- **Resolution:** reword, for example: "an identical prompt re-run later differed by +1.1 pp (95 % CI −0.8 to +3.1), of the same order as the MNME".

### m8. Same-window and baseline-choice sensitivity is reported for H1 only
- **The gap:**
  - The same-window analysis (analyze_results.py l.352–362) covers H1 only.
  - M2 also spans three collection windows (70 / 1,984 / 106 responses).
  - limitations.tex l.10 implies the analysis addresses stage separation in general.
- **H4 under the same-window restriction:** −2.1 pp, 699 pairs, 20/35 discordant, McNemar p = **0.058**. The full-data result is −1.8 pp, p = 0.111.
- **H4 under different baselines.** Its classification depends on which of two byte-identical baselines is used:

  | Baseline | Δ | 90 % CI | Class |
  |---|---|---|---|
  | P0r | −1.8 | [−3.6, −0.1] | inconclusive |
  | P0 | −0.7 | [−2.5, +1.1] | equivalent |
  | mean of P0 and P0r | −1.25 | [−2.85, +0.35] | equivalent |

  results.tex l.42 reports the P0 point estimate but not its classification.
- **Resolution:** report same-window versions of H2–H4, and state that H4's classification depends on the choice of baseline.

### m9. "Tool-less" misdescribes the experimental unit
- **Where:** abstract.tex l.2 and introduction.tex l.6 call the subjects "tool-less".
- **The facts:** protocol l.76–77 and methods.tex l.10 say the subagents had the full Claude Code tool set and were only instructed not to use it. One response did call a tool.
- **Resolution:** write "instructed not to use tools".

## 4. Nits

- **n1. The tool-call sensitivity is vacuous for H1.** The only tool call was in P0r, so the 720 pairs are identical to the main analysis (results.tex l.31). The different CI (−1.5 vs −1.4) is Monte Carlo noise from the shared random-number stream. Say that no H1 pair contained a tool call.
- **n2. Bootstrap endpoints carry Monte Carlo and discreteness error of about 0.14 pp.** My H4 90 % upper bound was 0.00, against the paper's −0.14. The text's "−3.6 to −0.1" should not be read as excluding zero. Use a larger B or report the Monte Carlo error. This does not affect any decision.
- **n3. "Removing a quarter" understates the upper bound** (results.tex l.29). The relative error reduction CI is −27 % to +36 %, so what cannot be excluded is adding about a quarter or **removing about a third** of the errors.
- **n4. "Across 720 paired questions"** (discussion.tex l.4) should read "720 (model, question) pairs on 240 questions".
- **n5. The significance test and the equivalence interval answer different questions.** Significance comes from the pooled exact McNemar test (conditional on these 240 items, sharp null). Equivalence comes from the question-cluster bootstrap (a population of items). They agree here (design effect ≈ 1.07), but say which is the inferential target.
- **n6. Token-outcome details.** The Wilcoxon tests (analyze_results.py l.257–273) ignore question clustering; this is harmless at p < 10⁻²⁰. The pooled "+11 %" is a ratio of pooled means, dominated by Haiku (mean 4,048 tokens). The equal-weight mean of per-model relative changes is +14 %, and the geometric-mean ratio is +12.5 %. State which is reported.
- **n7. Visible response length is missing.** It is a preregistered secondary outcome (protocol §2.4) and is computed (+2.2 chars, p = 0.62) but not reported.
- **n8. Four Haiku jobs were replaced rather than graded.** One P0 and three P10 jobs had a model-reaching attempt that ended without an answer and were replaced by later attempts, instead of being graded incorrect under intention-to-treat (protocol l.139–140). No P1 job was affected, so H1 is unaffected. State this in the paper.
- **n9. H5 assumes independent per-model estimates**, although all three are computed on the same 240 questions (analyze_results.py l.284–295). Here the bootstrap correlations are small (0.13, −0.07, 0.00), and the alternatives agree: a Wald test with the joint bootstrap covariance gives p = 0.57, and a GEE with a treatment × model interaction gives p = 0.66. The test has very low power, so "does not differ detectably" must not be read as homogeneity.

## 5. Overall recommendation: minor revision

The primary analysis is correctly implemented, reproduces exactly from the released data (accuracies, discordant counts, exact McNemar p, bootstrap and GEE), and supports the preregistered claim: pooled practical equivalence within ±3 pp absolute, with the paper's own caveat that the relative effect is uncertain.

The one major item (M1) is a headline claim in the abstract and conclusion. It rests on a cross-stage contrast that becomes inconclusive once the study's own A/A calibration is applied. It, and the other items (regression to the mean in the strata narrative, the missing preregistered MDE, the post hoc exploratory family, and the mechanism and cost language), can be fixed by rewording and a few added sensitivity analyses. None needs new data.
