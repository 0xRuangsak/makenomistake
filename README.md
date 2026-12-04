# makenomistake

**Make No Mistakes: An Empirical Investigation of the Most Optimistic Prompt in Large Language Models**

A preregistered, paired, placebo-controlled experiment. It tests whether appending
"Make no mistakes." to a prompt changes how accurately three Claude models answer
objectively gradable questions. The models (Haiku, Sonnet and Opus) run as fresh-context
Claude Code subagents without tools.

<!-- RESULTS-SUMMARY -->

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
| `results/raw/` | Collected responses and metadata, one record per job, extracted from harness transcripts |
| `results/processed/` | Graded responses, analysis JSON, summary tables |
| `figures/` | All figures as PDF, SVG and PNG |
| `paper/` | LaTeX source and compiled PDF |
| `workflows/` | Generated Claude Code Workflow scripts that ran the subjects |
| `scripts/` | Generators, verifier, plan builder, collector, grader, analysis, figures |
| `tests/` | Unit tests (grading, generators and verifier, analysis on simulated data) |

## Reproducing the analysis from the released data

```bash
pip install -r requirements.txt
```

```bash
python scripts/generate_benchmarks.py
```

This regenerates all five dataset files byte for byte and prints their hashes.

```bash
python scripts/verify_benchmarks.py
```

This independently re-derives every gold answer.

```bash
python -m pytest -q
```

```bash
python scripts/grade_responses.py m1
```

Grade each stage (m1, m2 and m3) the same way, then combine them:

```bash
python scripts/grade_responses.py main
```

```bash
python scripts/analyze_results.py main
```

```bash
python scripts/generate_figures.py main
```

```bash
python scripts/make_paper_tables.py
```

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

   Collection reads the served model, effort, token usage, timing and delivered prompt
   from `~/.claude/projects/<project>/<session>/subagents/workflows/*`.

4. Repeat steps 1–3 for m2, m3 (and optionally m4), then grade and analyse as above.

New runs give new samples from the same models, which may since have been updated. They
are not expected to reproduce the exact responses.

## Integrity rules followed

- No simulated, imputed or orchestrator-generated answers appear in any result. Fields the
  harness does not expose (such as temperature) are left empty.
- Gold answers are computed algorithmically and re-derived by independent code.
- Every deviation from the protocol is documented in Amendment A1 and the experiment log.
- Zero additional cost: subjects ran on the existing subscription through native subagents.
  The `isUsingOverage` flag was checked for every invocation, and collection would have
  halted had it been true.

## License

MIT (see `LICENSE`).
