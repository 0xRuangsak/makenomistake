# Responses to the peer reviews

Four fresh-context subagents reviewed the compiled draft (commit `97347fe`). Their reviews are saved verbatim in this directory:

| Review | Perspective | Recommendation |
|---|---|---|
| `review_1_statistics.md` | Statistics | Minor revision |
| `review_2_ml.md` | Machine learning | Major revision |
| `review_3_reproducibility.md` | Reproducibility | Major revision |
| `review_4_skeptic.md` | Skeptic | Major revision |

This file answers every numbered point. Each answer says whether the point was **addressed**, **partly addressed** or **declined**, what changed, and where. Section and table names refer to the revised `paper/main.pdf`.

## Before the point-by-point answers

**We verified every factual claim before acting on it.** Every integrity finding was checked against the session log, the harness transcripts and the git history. All of them were confirmed:

- the interim grading run on 4 December;
- the relayed user-request turn and the harness-version change;
- the preregistration timestamps;
- the four retried jobs;
- the collector's content-block bug;
- the misdescribed parse failures.

**Two reviewer findings were real bugs in our pipeline.** We fixed them and re-ran collection, grading and analysis:

1. The collector kept only the last content block of each message (`eace03b`).
2. The delivery check compared only the task text, so it could not see the extra turn the harness placed before the task (`5df9fef`). The collector now records every turn before the task, the Claude Code version (`a7bafdc`), and whether the full context matches the plan.

No submitted answer changed, so no accuracy changed. Visible-text and non-thinking output measures did change, mostly for P9.

**No new data were collected for this revision.** Several reviewers asked for new runs. The suggestions were: a positive control, re-sampling the error-prone items, a replication without the harness frame or from a neutral directory, and a specific-instruction arm. Each would spend a large share of the subscription's weekly allowance. The study brief requires respecting usage limits, so we did not run them. The paper now states plainly what this leaves open (Discussion, "No positive control" and "What a follow-up should do"; Limitations, items 1–3).

**All new analyses are post hoc.** They are in `scripts/revision_analyses.py` (bootstrap seed 20261208, B = 10,000), with output in `results/processed/revision_analyses.json`. They are labelled post hoc wherever they appear, and listed in Section 3.7 ("Post hoc analyses") and Appendix B, item 17.

**The title is unchanged.** The repository owner specified it in the study brief. To keep the title from overgeneralising, the abstract names the three Claude models and the harness. The Introduction, Discussion ("Generality") and Limitations (item 12) disclaim any generalisation to other LLMs.

---

## Review 1: Statistics (minor revision)

**M1. "Equivalent to an explicit request to double-check" is a cross-stage claim. — Addressed.**
- We computed the drift-corrected contrast (P8 − P0r) − (P1 − P0): −1.0 pp, 90% CI −3.3 to +1.5. This is inconclusive (Table 5, "Cross-stage contrasts corrected for drift").
- The Results now say we do not treat H3b as established (Section 4.4).
- The abstract, Discussion and Conclusion now claim equivalence only for the within-stage H3a (double-check vs baseline). They describe H3b as inconclusive once corrected for drift.
- The drift-corrected P9 vs P1 contrast (−2.5 pp, −5.0 to −0.1) is reported in Section 4.7.

**m1. The MDE is not reported. — Addressed.**
- Section 4.3, "Power", now gives the MDE at 80% power: about ±3.1 pp pooled, and ±6.3 / ±5.0 / ±4.4 pp for Haiku / Sonnet / Opus.
- It also gives the probability of declaring equivalence when the true effect is zero (about 68%).
- "Adequately powered" was removed from the Related Work novelty paragraph. That paragraph now says the design is powered for the pooled absolute margin only.

**m2. The family and level strata are prone to regression to the mean. — Addressed.**
- Section 4.7 now explains the problem.
- It reports the strata against P10 and P0r, which do not agree: level 4 gives +1.7 and +1.1 pp; string manipulation −1.7 and +5.0 pp; instruction following +8.3 and +1.7 pp.
- The Figure 3 caption mentions regression to the mean.
- The analysis on independently selected error-prone pairs (Section 4.6) is the careful version of this question.

**m3. The exploratory family is a replacement, not a restriction. — Addressed.**
- Methods (Section 3.7) and Appendix B, item 9, describe it as a new, non-preregistered family.
- Appendix B, item 7, says that no preregistered exploratory contrast could be run.

**m4. The equivalence claims are not multiplicity-adjusted. — Addressed.**
- TOST p values are now reported: H1 0.020. For the secondary family, Holm-adjusted: H2 0.034, H3a 0.012, H3b 0.012, H4 0.133.
- They appear in the Section 4.4 bullets. The classifications are unchanged.

**m5. The mechanism language goes beyond the design. — Addressed.**
- Removed: "extra deliberation is not what limits accuracy" and "All three instructions are heard and acted on".
- The Discussion title no longer says "Heard, Not Obeyed".
- The token outcomes are labelled exploratory (Section 4.8, first paragraph).
- The P9 thinking effect is described by its median (+1%) as well as its mean (+16%).
- The discordant-pair comparison is reported as correlational, with no causal claim.

**m6. The practical advice overstates cost and generality. — Addressed.**
- The Discussion's "Practical advice" now says that thinking tokens rose by a median of 9% per pair. Other output did not change, and total tokens did not change measurably, because about 77k tokens of fixed context dominate them.
- It states that the result is pooled and not established for any single model.
- "Describe the mistakes" is now labelled a hypothesis for a future study.

**m7. The A/A comparison in the abstract compares noisy point estimates. — Addressed.**
- The A/A sentence was removed from the abstract.
- Section 4.5 relabels P0r as a re-run under a changed harness. The noise reference is now the within-stage discordance: P0 vs P10 disagree on 7.9% of pairs, P0 vs P1 on 8.5%.

**m8. Same-window and baseline-choice sensitivity is reported for H1 only. — Addressed.**
- Table 5 (new) gives same-window versions of H1–H4.
- It also gives H4 against P0r (as registered), against P0, and against their mean.
- Section 4.4 states that H4's classification depends on the baseline, and gives the same-window result (−2.1 pp, p = 0.058).

**m9. "Tool-less" misdescribes the subjects. — Addressed.**
- The abstract and Introduction now say "instructed not to use tools".
- Limitations item 4 explains that the tools, and the answer key, were within reach.

**Nits.**
- **n1. Addressed.** The robustness bullet now says that no H1 pair contained a tool call.
- **n2. Addressed.** Section 4.4 says the H4 90% interval only just excludes zero, that bootstrap endpoints carry about 0.1 pp of Monte Carlo error, and that significance follows the McNemar test.
- **n3. Addressed.** The text now reads "remove about a third … or add about a quarter".
- **n4. Addressed.** The Discussion opens with "720 (model, question) pairs on 240 questions".
- **n5. Addressed.** A new paragraph in Section 4.3 states the inferential target of the bootstrap intervals.
- **n6. Addressed.** Section 4.8 reports the median paired change, the ratio of pooled means and the equal-weight mean of per-model changes (14%). The clustering caveat is moot at these p values.
- **n7. Addressed.** Visible text is reported: 25% vs 26% of responses for P1 vs P0 (Section 4.8). Under the newer harness it changed for P0r and P9 (Sections 4.5 and 4.8).
- **n8. Addressed.** Methods ("Usage-limit interruptions") now gives the intention-to-treat sensitivity. Grading the four jobs as mistakes adds one discordant pair to H1 (34/28; +0.8 pp, 90% CI −1.0 to +2.6) and two to H2 (32/24; +1.1 pp, −0.6 to +2.8). No classification changes. We also corrected the earlier claim that H1 contained none of these jobs; one P0 job is in H1.
- **n9. Addressed.** The H5 sentence now says that the test assumes independent per-model estimates, has little power, and cannot be read as showing homogeneity. It also notes Haiku's one-line system-prompt difference (raised in Review 2, M4).

---

## Review 2: Machine learning (major revision)

**M1. The equivalence claim comes from the ceiling items. — Partly addressed.** No new data were collected.
- **New subset analysis.** Section 4.6 and Table 6 (new) analyse error-prone pairs selected using only stage-M2 data:
  - H1: +8.5 pp (95% CI −2.2 to +18.8; 20/12; p = 0.22);
  - H2: +8.5 pp (p = 0.17);
  - placebo vs baseline: +0.0 pp;
  - interaction with the easy pairs: p = 0.10.
  - The reviewer's own estimate (+8.0 pp) uses a different weighting. We also report an alternative selection rule (P10 or P0r wrong): +4.3 pp on 70 pairs.
- **Framing.** The abstract and Conclusion now say that equivalence holds only for absolute, pooled accuracy. They say that the relative effect is unresolved, and that on hard questions "we cannot yet tell".
- **Calibration.** The failed calibration target is stated in Methods (3.4) and Results (4.2).
- **Declined: re-sampling the non-ceiling pairs.** This requires new data. It is the first item under "What a follow-up should do".

**M2. There is no positive control. — Addressed in the text; the new arm was declined.** A new Discussion paragraph, "No positive control", states plainly that the study cannot show assay sensitivity. Limitations item 3 says the same. We did not add an arm (no new data).

**M3. Construct validity. — Partly addressed.**
- **(a) Memorised tables.** Limitations item 8 is new. The Related Work contamination claim now excepts the partition and dice tables.
- **(b) Error taxonomy.** Appendix Table 11 (new) gives wrong answers by family and condition: off by one, other wrong answer, or unparseable. Off-by-one errors are 54 of the 85 string-family errors. We did not hand-classify every error into the five categories the reviewer proposed.
- **(c) Abstentions.** Limitations item 7 says the task had no abstention option and that partition estimates were graded as wrong. `lin2022truthfulqa` is now cited in Related Work.
- **(d) Level is a template index.** This is now stated in Methods (3.4), Results (4.2), the Figure 4 caption and Appendix A.
- **Title.** Not changed (see above). The abstract describes the questions as "procedurally generated questions with algorithmically verified answers".

**M4. External validity of the harness. — Partly addressed.**
- The task frame is quoted verbatim in Methods (3.2), as is the relayed user-request frame.
- The sentence "this is how many users actually meet the phrase" was deleted.
- The subagent system prompt is characterised in Methods: about 2,500 characters, with no instruction about accuracy or checking. It is released verbatim in `results/raw/subagent_system_prompts.json`.
- Haiku's extra line (its token budget) explains its different hash, and the H5 caveat now mentions it.
- Tool counts and hashes per collection window are in Appendix Table 10.
- The Discussion paragraph "The phrase reached the model as script output" and Limitations item 1 state the scope.
- **Declined: replication with the phrase as an ordinary user turn.** This requires new data.

**M5. The mechanism outcomes. — Addressed.**
- (a) Non-thinking output (output minus thinking) is now reported. It is unchanged: 160 vs 162 tokens.
- (b) P9 is now described correctly: median per-pair change +1%, mean +16%. P9 moved reasoning into visible text (24% vs 13% of responses; 218 vs 76 characters). The "accounting gap" the reviewer found was our collector bug, which dropped part of this visible text (Appendix B, item 16).
- (c) The per-model ranking was corrected. Per-model medians are reported, and the means against the placebo reverse the ranking (Section 4.8).
- (d) The deliberation claim was removed.
- (e) Cost is now stated in terms of total tokens (−0.3%).

**M6. Drift between stages. — Addressed.**
- Methods has a new paragraph, "The harness changed between collection days".
- Appendix Table 10 gives the CLI version, relayed turn, tool count and hash, resubmission rate and visible-text share per collection window.
- Section 4.5 relabels the A/A check and uses within-stage discordance as the noise reference.
- The A/A claim was removed from the abstract.

**M7. Recommendation and vendor guidance. — Addressed.**
- The advice is labelled untested (Discussion, "Practical advice").
- A new Related Work paragraph, "Vendor guidance", and a new Discussion paragraph, "The vendor's predictions", engage the predictions. In particular, Sonnet produced thinking tokens in 99.6% of responses, against the guide's premise that it often answers without thinking.
- The tokens-without-accuracy pattern is credited to `meincke2025psr2` in the Related Work novelty paragraph and in the Discussion.
- Methods now explains that P9 uses the preregistered 2022 wording, not the vendor-recommended one, and notes its tension with "submit only your final answer".

**Minor issues.**
1. **Addressed.** Each informal test is now described separately (Introduction; Related Work).
2. **Addressed.** The eahd result is described as a slight increase in fabrication.
3. **Addressed.** `dokme2026temper`, `meincke2025psr1` and `meincke2025psr3` are each described separately, including the models tested.
4. **Addressed.** `huang2024cannot` and `tyen2024cannot` are described as multi-turn self-correction on 2023 models.
5. **Addressed.** The citations are now precise, and Sprague's prediction is discussed in Related Work.
6. **Addressed.** Limitations item 6 now says "vendor guidance".
7. **Addressed.** "Adequately powered" was removed.
8. **Declined.** The title was specified by the repository owner; see the note above.
9. **Addressed.** P10 is described as "a mild procedural imperative with no content about accuracy". Its null effect on thinking is reported (48% of pairs up; Table 8).
10. **Addressed.** This was the collector bug (Appendix B, item 16). The figures are now corrected.
11. **Addressed.** Methods defines latency and notes the concurrency. Section 4.8 says to read it with caution.
12. **Addressed.** All four reviews and this file are now in `research/peer_review/`.
13. **Addressed.** Methods (3.4) states that v3 would have failed the acceptance rule.

**Nits.**
- **Addressed.** Methods now says "launched in an independently shuffled order under a concurrency cap", with a median start-time spread of 12 s.
- **Addressed.** The Figure 5 caption no longer repeats itself.
- **Addressed.** The `references.bib` header now says that Holm was added later, with secondary verification.
- **Addressed.** `jozefiak2026lazyprompt` and `lin2022truthfulqa` are now cited.
- **Addressed.** The cost-effectiveness quip was removed.

---

## Review 3: Reproducibility (major revision)

**1. Undisclosed harness and context change between collection windows. — Addressed.**
- (a) The change is disclosed, with both frames quoted, in Methods, Limitations item 2 and Appendix B, item 10.
- (b) Appendix Table 10 gives the version, relayed turn and tool hash per window. We did not add a skill-listing hash.
- (c) The A/A check is relabelled. H3b and the cross-stage exploratory contrasts are treated as confounded. The same-version subsets and their size (60 and 66 pairs) are reported (Sections 4.4 and 4.5).
- (d) Methods now says that P0r's context was not identical. The integrity statement is qualified: the byte-identical check covers the task turn only.
- (e) The collector now records every turn before the task, and a `context_matches_plan` field.

**2. "Transcripts are released" is false. — Addressed by correcting the claims.**
- The transcripts contain account metadata, such as organisation identifiers and the session address, so we do not release them.
- Released instead: the verbatim subagent system prompts and a SHA-256 manifest of all 18,273 transcript files (`results/raw/transcript_manifest.csv`).
- `collect_results.py` now takes `--transcripts DIR` (or `MNM_TRANSCRIPTS`).
- The abstract, Conclusion, Limitations item 13 and the AI disclosure ("What is released") now state what is and is not released, and why.

**3. Preregistration time misreported and not externally verifiable. — Addressed, except for releasing the session transcript.**
- Methods gives the commit times: 11:14:52Z (`a131729`) and 11:37:56Z (`3cc9742`).
- Methods states that registration was a local commit, first pushed on 5 December at 09:37:56Z.
- The Introduction now refers to Methods for what this establishes.
- The experiment log's correction entry records the discrepancy. `research/protocol.md` is left as registered.
- The orchestrator's session log is not released, for the same reason as the transcripts.

**4. Responses graded during collection. — Addressed.**
- The run, what it printed, and the deletion are disclosed in Methods ("Grading during collection (correction)"), Appendix B, item 12, Limitations item 13, and the experiment log.
- `grade_responses.py` has a new `--parse-only` mode.

**Minor issues.**
- **5. Addressed.** The visible-text outcome is reported. Both re-collections are logged, with their commits (Appendix B, item 16; experiment log).
- **6. Addressed.** See Review 1, m3.
- **7. Addressed.** Methods, Appendix B, item 13, and the README now describe the overage evidence accurately: 638 of 4,320 snapshots, plus the service tier.
- **8. Partly addressed.** The MDE is reported for H1, pooled and per model, but not for every contrast. The secondary contrasts use the same number of pairs and have similar discordance.
- **9. Addressed.** Section 4.1 now describes the probability parse failures correctly. Three contain the correct fraction, one only after a self-correction. The fourth is truncated.
- **10. Addressed.** `scripts/mutation_test.py` is committed, and its output is in `results/processed/mutation_test.txt`: 239/240 detected, with 99/100 parameter changes and 140/140 answer changes.
- **11. Partly addressed.** Methods (3.4) now describes the verifier accurately: four families read the question text, and eight recompute from parameters. It reports the reviewer's 175/175 text re-derivation. We did not add a text-to-parameters check to the code.
- **12. Addressed.** Methods and Limitations item 4 say that the answer key was within reach and that only the instruction kept the subjects from it.
- **13. Addressed.** The stage overlap is in Methods and Appendix B, item 11.
- **14. Addressed by disclosure.** The commits are listed in Appendix B, item 15. We did not rewrite the mislabelled commit message, because that would rewrite history.
- **15. Addressed.** The experiment log has a correction entry. It fixes the times, the retry counts, the pilot statements and the interim grading, and it marks the entries that were written after the fact.
- **16. Addressed.** See Review 1, m6.
- **17. Addressed.** `requirements-lock.txt` records the exact versions used.

**Nits.**
- **Addressed.** "720 (model, question) pairs on 240 questions".
- **Addressed.** The `analyze_results.py` docstring and the `/ math.sqrt(1)` were fixed. Re-running the main analysis gives identical results.
- **Addressed.** README: the results summary was filled in, the m3 grading instruction removed, and the reviews and responses are present.
- **Addressed.** All four reviews and this file are present.
- **Addressed.** The README notes that figures 1, 8 and 9 are supplementary.
- **Addressed.** Section 4.1 states that no advisor-model calls occurred.
- **Addressed.** Log L38 (91.7%) and log L62 (6/144) are corrected in the experiment log's correction entry.
- **Addressed.** Methods now says "while the second pilot was running, and before its accuracy was computed".
- **Addressed.** The retry scripts committed after launch are noted in the experiment log.
- **Addressed.** The README notes the older schema of the pilot raw files.

---

## Review 4: Skeptic (major revision)

**1. "Practical equivalence" mostly reflects the ceiling. — Addressed with analysis; new data declined.**
- The abstract now leads with "absolute effects of three points or more are ruled out. The relative effect is not".
- It reports the error-prone subset and ends: "on easy questions they make about as many mistakes, and on hard ones we cannot yet tell".
- The MDE, the subset analysis on independent data and the failed calibration rule are reported (Sections 4.2, 4.3 and 4.6).
- "Spending more thinking tokens did not fix these errors" now reads "More thinking did not fix these errors". It describes the observed pattern, not a causal test.

**2. The harness tells the subject that the phrase carries no user authority. — Addressed in the text; replication declined.**
- The abstract, Methods, Discussion and Limitations items 1 and 5 state the scope.
- The working-directory priming stays as Limitations item 5.

**3. The integrity claims cannot be verified from the release. — Partly addressed.**
- The collector bug was fixed and the data re-extracted.
- Registration is described as a local commit.
- The peer-review directory is complete.
- The transcripts and the orchestrator log are not released (account metadata). A hash manifest and the system prompts are released instead.

**4. The blinding statement is inaccurate. — Addressed.** See Review 3, issue 4.

**5. The stages are not exchangeable. — Addressed.**
- Appendix Table 10 gives the per-window versions and tool hashes.
- The abstract's verification claim now rests on H3a.
- The cross-stage contrasts are labelled confounded and corrected for drift where possible (Table 5).

**Minor issues.**
1. **Addressed.** The A/A check is relabelled, and the noise reference is now within-stage (Section 4.5).
2. **Addressed.** The mechanism is now reported per model against the placebo, and the corrected ranking is stated. The per-model H4 splits are given without interpretation, as exploratory.
3. **Addressed.** See Review 1, m2.
4. **Addressed.** The untested advice is labelled. The causal claim was removed. The section title now reads "nothing else detectably worked either", and the Discussion title was changed.
5. **Addressed.** See Review 3, item 9.
6. **Addressed.** Disclosed in Methods, including the 128,000-token case, with the intention-to-treat sensitivity analysis (Review 1, n8).
7. **Addressed.** See Review 3, item 3.
8. **Addressed in the text.** The Conclusion now says that asking these models to make no mistakes "did not detectably reduce the number they made". Limitations item 11 says that the wording variants were not run. The title is unchanged, as above.
9. **Addressed.** The Results title is now "Mistakes Were Made, at About the Usual Rate". The Discussion title is "A Little More Thinking, About as Many Mistakes". The closing line of the abstract gives both halves of the result.

**Nits.**
- **Addressed.** The H4 90% CI is discussed.
- **Addressed.** README fixed.
- **Addressed.** The unused figures are noted.
- **Addressed.** Advisor-model calls are covered in Section 4.1.

**"What would change my mind."**
1. **Done:** the subset analysis, the MDE and the per-window versions. The subset effect is +8.5 pp, not near zero, and not significant. The paper presents it as unresolved.
2. **Declined for now:** the targeted follow-up. It is the first item under "What a follow-up should do".
3. **Declined for now:** the context check.
4. **Partly done:** see issue 3.
