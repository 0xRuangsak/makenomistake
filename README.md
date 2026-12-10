# makenomistake

**Does "Make No Mistakes" Really Work? A Preregistered, Placebo-Controlled Test on Three Claude Models**

Ruangsak Patomwong (contact@ruangsak.dev). The experiment, code and draft were produced with Claude Code; see the paper's "Use of AI" section.

A preregistered, paired, placebo-controlled experiment. It tests whether appending
"Make no mistakes." to a prompt changes how accurately three Claude models answer
objectively gradable questions. The models (Haiku, Sonnet and Opus) run as fresh-context
Claude Code subagents without tools.

## Results in brief

All 4,320 planned main-experiment invocations were answered: 240 questions × 3 models × 6 conditions, in two stages, 4–8 December 2026.

- **Primary result: practical equivalence.** Appending "Make no mistakes." changed pooled accuracy from 93.2% to 93.9%, an MNME of **+0.7 pp** (95% CI −1.4 to +2.9; exact McNemar p = 0.61). The 90% CI lies inside the preregistered ±3 pp margin.
- **This holds for absolute, pooled accuracy only.** No single model is established as equivalent. Relative to the few errors that remained, the interval is wide: the phrase could remove about a third of them or add about a quarter (−27% to +36%).
- **On the questions where errors occur, we cannot tell.** On 94 error-prone (model, question) pairs, selected post hoc using only stage-M2 data, the phrase gained +8.5 pp (p = 0.22) and the placebo +0.0 pp. This is not significant.
- **Placebo and instructions.** The phrase was equivalent to a length-matched placebo ("Proceed with the task."). "Double-check your answer before responding." was equivalent to the baseline. Its comparison with the phrase spans a harness change and is inconclusive once corrected for drift. "Think step by step." was inconclusive (−1.8 pp against the time-matched baseline, −0.7 pp against the other baseline).
- **The phrase does change behaviour.** It raised thinking tokens in 69% of pairs, by a median of 9% per pair. Other output and total tokens did not change. The placebo did not have this effect.
- **Scope.** The benchmark proved easier than intended (baseline error rate 6.8%). The Claude Code harness changed between collection days, which confounds the cross-stage contrasts. The results apply only to these three Claude models, run as Claude Code subagents at medium effort.

| Model | P0 baseline | P1 "Make no mistakes." | MNME (95% CI) |
|---|---|---|---|
| Haiku | 88.3% | 90.4% | +2.1 pp (−2.1, +6.3) |
| Sonnet | 94.6% | 95.4% | +0.8 pp (−2.5, +4.2) |
| Opus | 96.7% | 95.8% | −0.8 pp (−3.7, +2.1) |
| **Pooled** | **93.2%** | **93.9%** | **+0.7 pp (−1.4, +2.9)** |

The full paper is [`paper/main.pdf`](paper/main.pdf). Four fresh-subagent AI reviews and our point-by-point responses are in [`research/peer_review/`](research/peer_review/). Every number in the paper is regenerated from `results/raw/` by the scripts listed below.

## Repository layout

| Path | Contents |
|---|---|
| `research/protocol.md` | Preregistered protocol (v1.0, committed before any data) and Amendment A1 |
| `research/experiment_log.md` | Chronological log of every run, decision and deviation |
| `research/literature_review.md`, `research/novelty_assessment.md` | Literature review, with a verification URL for every citation |
| `research/peer_review/` | Independent reviews by four fresh subagents, and our responses |
| `datasets/` | Generated question sets (`main.jsonl` is the analysed v3 main set; `*_unused` were superseded before use) |
| `prompts/conditions.json` | Exact prompt template, condition suffixes, answer schema, effort |
| `results/plans/` | Randomised invocation plans: one job per subject invocation, with the exact prompt |
| `results/raw/` | Per-invocation records extracted from the harness transcripts (one per job), the verbatim subagent system prompts, and a SHA-256 manifest of every transcript file. The transcripts themselves are not released, because they contain account metadata. The pilot files were extracted with an earlier collector and lack the version, retry and pre-task-turn fields. |
| `results/processed/` | Graded responses, analysis JSON, summary tables |
| `figures/` | All figures as PDF, SVG and PNG. Figures 1, 8 and 9 are supplementary and not used in the paper; Figure 9 compares conditions from different stages and shares their confound. |
| `paper/` | LaTeX source and compiled PDF |
| `workflows/` | Generated Claude Code Workflow scripts that ran the subjects |
| `scripts/` | Generators, verifier, plan builder, collector, grader, analysis, figures |
| `tests/` | Unit tests (grading, generators and verifier, analysis on simulated data) |

## Reproducing the analysis from the released data

```bash
pip install -r requirements.txt
```

The exact versions used are listed in `requirements-lock.txt` (Python 3.13).

```bash
python scripts/generate_benchmarks.py
```

This regenerates all five dataset files byte for byte and prints their hashes.

```bash
python scripts/verify_benchmarks.py
```

This re-derives every gold answer with a separate verifier, using a different method where practical (see the paper, Section 3.4).

```bash
python scripts/mutation_test.py
```

This checks that the verifier detects single-parameter and answer changes (239/240 detected; output in `results/processed/mutation_test.txt`).

```bash
python -m pytest -q
```

```bash
python scripts/grade_responses.py m1
```

Grade stage m2 the same way (m3 and m4 were not collected), then combine the stages:

```bash
python scripts/grade_responses.py main
```

```bash
python scripts/analyze_results.py main
```

```bash
python scripts/revision_analyses.py
```

This runs the post hoc analyses requested in the AI reviews (labelled post hoc in the paper).

```bash
python scripts/generate_figures.py main
```

```bash
python scripts/make_paper_tables.py
```

The paper uses the standard `article` class in a single-column arXiv preprint layout (Times, natbib author-year citations).

```bash
cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

## Re-running the experiment

Subjects are run through Claude Code's Workflow tool, which makes no external API calls
and uses no API keys.

1. Build the randomised plan and Workflow scripts:

   ```bash
   python scripts/build_plan.py m1
   ```

2. In a Claude Code session opened at the repository root, run each script in
   `workflows/m1/` with the Workflow tool, using its `scriptPath`.

3. Collect the results from the session's transcripts:

   ```bash
   python scripts/collect_results.py m1
   ```

   Collection reads the served model, effort, token usage, timing, delivered prompt, Claude Code
   version and any turns before the task from
   `~/.claude/projects/<project>/<session>/subagents/workflows/*`. Pass `--transcripts DIR` (or set
   `MNM_TRANSCRIPTS`) to read from another directory. To check records during collection without
   computing correctness, use `python scripts/grade_responses.py m1 --parse-only`.

4. Repeat steps 1–3 for m2, m3 (and optionally m4), then grade and analyse as above.

New runs give new samples from the same models, which may since have been updated. They
are not expected to reproduce the exact responses.

## Integrity rules followed

- No simulated, imputed or orchestrator-generated answers appear in any result. Fields the
  harness does not expose (such as temperature) are left empty.
- Gold answers are computed algorithmically and checked by a separate verifier.
- Deviations from the protocol are documented in Amendment A1, the experiment log and Appendix B of
  the paper. Some were identified only during the AI reviews; the experiment log's correction entry
  (8 December) lists them.
- Zero additional cost: subjects ran on the existing subscription through native subagents.
  The harness records the `isUsingOverage` flag only in occasional diagnostic snapshots (638 of
  4,320 responses); it was `false` in all of them, and every response reported the `standard`
  service tier. Collection would have halted had the flag been `true`.

## License

MIT (see `LICENSE`).
