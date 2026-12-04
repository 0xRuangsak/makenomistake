# Novelty Assessment: "Make No Mistakes"

**Project:** Make No Mistakes: An Empirical Investigation of the Most Optimistic Prompt in Large Language Models
**Searches run on:** 2026-12-04
**Companion files:** `research/literature_review.md` (summaries, verification log), `paper/references.bib` (verified entries only)

All citation keys below refer to entries in `paper/references.bib`, each of which was checked on its primary source page on 2026-12-04. Grey-literature sources are labelled as such.

---

## 1. Short answer

- **No peer-reviewed paper or arXiv preprint we could find directly tests whether appending "Make no mistakes." changes LLM accuracy.** The closest peer-reviewed-track work, `ebrahimzadeh2026needles`, tests a different anti-hallucination instruction ("...Don't make it up.") in long-context retrieval. It reports a "Safety Tax": more refusals and lower accuracy for some models, and a negligible aggregate change for Claude-4.5-haiku.
- **The phrase has been tested before, but only informally.** We found three non-peer-reviewed experiments with a control condition: `spielerando2026makenomistakes`, `luu2026agentic` and `eahd2026folklore`. All three report no detectable effect. All are blog-style write-ups with small or single-run designs, no pre-specified equivalence margin, and at most one Claude model each.
- **The individual design elements are mostly not new.** Placebo or active controls, paired item-level analysis, repeated sampling, clustered standard errors and TOST equivalence tests all have direct precedents (Section 3). The plausible contribution lies in combining them and applying them to this specific, widely used folk phrase on current Claude models (Section 2).

---

## 2. What appears novel (to the best of our search)

These claims are conditional on the search coverage described in Sections 4 and 5. They should be worded cautiously in the paper, for example "to our knowledge, the first adequately powered, controlled test...".

1. **An adequately powered, controlled test of "Make no mistakes." as a suffix.**
   - The closest prior design is `spielerando2026makenomistakes`: Claude Opus 5.5 through Claude Code with no tools, plain request vs "+ Make no mistakes.". It had 14 runs per condition, a 95% range for the difference of −26 to +38 points, and could detect only differences of roughly 32 points or more.
   - `luu2026agentic` is larger (80 runs per condition per effort level) and records a pre-stated expectation that the phrase would not help, but it uses one non-Claude model family (Codex / GPT-5.6) on one agentic coding task.
   - `eahd2026folklore` uses one run per cell on a hallucination-style extraction outcome, not accuracy on gradable questions.
   - None of the three pre-specifies an equivalence margin or tests equivalence.
2. **A multi-model comparison within one model family (Haiku, Sonnet, Opus), run as tool-less Claude Code subagents.** No prior controlled test of the phrase compares several current Claude tiers. Spielerando uses only Opus 5.5; EAHD includes Haiku 4.5 among five vendors' models. This allows a model × condition interaction test. Prior work (`battle2024eccentric`, `dobariya2026tone`) and vendor documentation (`anthropic2026opus5`, `anthropic2026sonnet55`, `anthropic2026haiku55`) suggest such interactions are likely.
3. **A structured family of phrase variants tested against the same items.** The design tests the singular form, "Please", ALL CAPS with "!", repetition ×3, an emotional variant, "Be 100% accurate.", a verification instruction, a reasoning instruction, and a semantically empty placebo ("Proceed with the task."). Each piece has precedents: politeness (`yin2024respect`, `meincke2025psr1`), capitalisation (`dillitzer2026case`), emotion and career framing (`meincke2025psr3`, `dokme2026temper`), CoT (`kojima2022large`, `meincke2025psr2`) and self-verification (`huang2024cannot`). We found no study that tests all of these against the "make no mistakes" phrase and a placebo in one paired design.
4. **Equivalence testing (TOST) applied to a folk prompt phrase.** TOST itself is not new in LLM evaluation (`he2025hide`, `sneiderman2026topk`). We found no application to the question "does this folk prompt phrase do nothing?" The informal tests report only that confidence intervals include zero. Spielerando says "Both ranges include zero: this run cannot tell the two apart from chance." That statement is not an equivalence claim, as `lakens2017equivalence` and `sneiderman2026topk` explain.
5. **Procedurally generated, objectively gradable items for this question.** Synthetic or dynamic benchmarks are not new (`mirzadeh2025gsmsymbolic`, `zhu2024dyval`, `zhang2024gsm1k`). Their use for testing a folk prompt phrase, with fresh items to avoid contamination and many items for power, is new relative to the three informal tests. Those used 7 game blueprints, one Zstd implementation task, and 36 synthetic web pages per model.

---

## 3. What is NOT novel (with prior work to cite)

| Design element | Prior work that already does it | Implication for the paper |
|---|---|---|
| Testing "Make no mistakes." against a no-suffix control | `spielerando2026makenomistakes`, `luu2026agentic`, `eahd2026folklore` (all grey literature) | Cite them. Do not claim to be the "first test" of the phrase. Claim at most the first adequately powered, pre-registered or peer-review-track one. |
| A placebo or active-control prompt condition | `mukherjee2024placebo` (uses the term "placebo effect" for arbitrary-token shifts); `jehuappiah2026vocab` (active controls, all of which beat the bare control); `luu2026agentic` compares many prompt addenda against a no-addendum Default (26 conditions in all) | A placebo arm is good practice, not a contribution. Cite these as motivation. |
| Arbitrary or irrelevant text changing outputs | `sclar2024quantifying`, `salinas2024butterfly`, `batorski2026spurious`, `shi2023distracted` | This motivates the placebo contrast. |
| Emotional, career, tip or threat suffixes | `li2023emotionprompt`, `wang2024negativeprompt`, `meincke2025psr3` (including "This is very important to my career!"), `dokme2026temper`, `zhao2026emotions` | Our emotional variant replicates a known manipulation on new models. |
| Politeness ("Please") effects | `yin2024respect`, `meincke2025psr1`, `dobariya2025mindyourtone`, `dobariya2026tone`, `cai2026tone` | Replication. |
| ALL CAPS or casing effects | `dillitzer2026case` | Replication and extension to an exhortation. |
| CoT or "think step by step" on reasoning models | `kojima2022large`, `meincke2025psr2`, `sprague2025cot`, `liu2024mindyourstep`, `gema2025inverse`, `openai2026reasoning`, Anthropic model pages | Replication. |
| Self-verification instructions | `huang2024cannot`, `tyen2024cannot`, `kamoi2024survey`, `madaan2023selfrefine`, `weng2023selfverification`, `dhuliawala2024cove`, `anthropic2026opus5` | Replication, as a single-call instruction. |
| Repetition | `leviathan2025repetition`, `xu2024reread`; Bsharat principle #18 (`bsharat2023principled`) | Our ×3 suffix repetition is a variant. We found no direct test of repeating an exhortation. |
| Many trials per item; paired, per-question analysis | `meincke2025psr1` (100 trials per question), `meincke2025psr3` (25 trials per question, paired bootstrap-permutation tests), `wang2025noises` | Methodological precedent, not a contribution. |
| Paired standard errors, clustered standard errors, power analysis | `miller2024errorbars`, `card2020little`, `dror2018hitchhiker`, `bowyer2025clt`, `cameron2015cluster`, `liang1986gee` | Standard methods. |
| McNemar (mid-p), FDR or Holm corrections | `mcnemar1947note`, `fagerland2013mcnemar`, `benjamini1995fdr`; Holm 1979 is unverified (see the literature review) | Standard methods. |
| TOST equivalence testing in LLM evaluation | `schuirmann1987tost`, `lakens2017equivalence`, `he2025hide`, `sneiderman2026topk` | Methodological precedent. Our use for a prompt phrase is the application, not the method. |
| Synthetic or procedurally generated benchmarks against contamination | `mirzadeh2025gsmsymbolic`, `zhu2024dyval`, `zhang2024gsm1k`, `sainz2023trouble` | Standard practice. |

---

## 4. Honest caveats

1. **Absence of evidence is not evidence of absence.** We did not find a rigorous direct test, but one may exist in places our tools could not reach:
   - X/Twitter, Reddit, Discord or Slack communities
   - paywalled venues
   - non-English literature
   - workshop papers not on arXiv
   - internal company evaluations
   - full-text-only mentions inside papers whose abstracts do not contain the phrase. The arXiv API queries search abstracts, not full text.
2. **Search coverage was partial.**
   - The arXiv API query `abs:"make no mistakes"` reported 150 results. We inspected only the first 50, and none contained the exact phrase as a tested prompt. The closest was "the one that makes no mistakes" in 2110.14243, an unrelated selective-classification paper.
   - The `abs:"no mistakes" AND abs:prompt` feed was cut off after 44 complete entries, none relevant.
   - Web search results are ranked by the engine and are not exhaustive.
3. **Informal prior experiments are likely more numerous than we found.** The phrase is a widely discussed meme (`jozefiak2026lazyprompt`; the Kotaku and 4gravitons pieces in the literature review). Many people have probably tried it informally. The paper should describe the contribution as rigour and coverage, not as asking the question first.
4. **Grey literature cannot be fully verified.** The three controlled informal tests were read in full on their pages. Their data and code were not audited. `eahd2026folklore` has no named author or publication date, and `luu2026agentic` has no page date. We report their numbers as the pages state them.
5. **The literature is fast-moving.** Several relevant works appeared in 2026 (`dokme2026temper`, `zhao2026emotions`, `batorski2026spurious`, `jehuappiah2026vocab`, `dillitzer2026case`, `sneiderman2026topk`, and others). A preprint testing the phrase could appear before or during review, so the search should be rerun before submission.
6. **Transfer across models.** Most peer-reviewed findings come from 2022–2025 models and non-Claude families. Novelty relative to those papers does not mean their conclusions are wrong for older models, or right for ours.
7. **Venue claims for several arXiv papers** come from the arXiv Comments or Journal-ref field and were not confirmed on proceedings pages (see the literature review).

---

## 5. Exact search queries (all run 2026-12-04)

### 5.1 Web search (WebSearch tool)

1. `"make no mistakes" prompt LLM experiment`
2. `arXiv "make no mistakes" prompt suffix accuracy language model`
3. `"make no mistakes" vibe coding meme Claude`
4. `"don't make mistakes" OR "do not make any mistakes" prompt instruction LLM accuracy study`
5. `"make no mistakes" site:news.ycombinator.com`
6. `"make no mistakes" github benchmark prompt eval results`
7. `"make no mistakes" Andreessen tweet AI prompt`
8. `"make no mistakes" instruction effect on LLM accuracy controlled experiment placebo prompt 2026`
9. `I tested "make no mistakes" prompt A/B results accuracy reddit OR substack OR medium`
10. `"make no mistakes" "large language model" paper scholar 2026 prompt phrase effect`
11. `"make no mistakes" site:arxiv.org`
12. `"make no mistakes" site:openreview.net OR site:aclanthology.org`
13. `"Prompt Repetition Improves Non-Reasoning LLMs" arXiv`
14. `"Mind Your Tone" prompt politeness LLM accuracy arXiv 2025`
15. `aclanthology "State of What Art? A Call for Multi-Prompt LLM Evaluation" TACL 2024`
16. `aclanthology "The Butterfly Effect of Altering Prompts" Findings ACL 2024`
17. `openreview "Large Language Models Are Human-Level Prompt Engineers" ICLR 2023`
18. `aclanthology "Chain-of-Verification Reduces Hallucination in Large Language Models" findings`
19. `proceedings.neurips.cc "Self-Refine: Iterative Refinement with Self-Feedback" 2023`
20. `aclanthology "Large Language Models are Better Reasoners with Self-Verification" findings emnlp 2023`
21. `proceedings.neurips.cc "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models" 2022`
22. `proceedings.neurips.cc "Large Language Models are Zero-Shot Reasoners" 2022`
23. `Holm 1979 "A Simple Sequentially Rejective Multiple Test Procedure" Scandinavian Journal of Statistics 6(2) 65-70 jstor 4615733`
24. `Anthropic Claude prompt engineering best practices docs "aggressive language" CRITICAL MUST tool overtriggering`
25. `Anthropic docs reduce hallucinations "allow Claude to say I don't know" prompt engineering guide`
26. `arXiv "Don't Use the CLT in LLM Evals" fewer than a few hundred datapoints Bowyer`
27. `arXiv "Quantifying Variance in Evaluation Benchmarks" Madaan 2024`
28. `equivalence testing TOST language model evaluation "equivalence test" prompt comparison NLP`
29. `aclanthology Sainz 2023 "NLP Evaluation in trouble" data contamination findings EMNLP`
30. `LLM prompt "all caps" OR capitalization emphasis instruction effect accuracy study arXiv`
31. `"placebo" prompt control condition LLM prompting experiment neutral instruction arXiv`
32. `LLM benchmark evaluation paired design clustered standard errors multiple samples per question repeated sampling statistical analysis prompt effects 2025`
33. `aclanthology sicon 2024 "Should We Respect LLMs" politeness Yin`
34. `"prompt superstition" OR "folk prompting" OR "magic words" LLM prompts empirical study arXiv`

### 5.2 arXiv API (abstract search, export.arxiv.org)

1. `https://export.arxiv.org/api/query?search_query=abs:%22make%20no%20mistakes%22&max_results=50`. 150 reported; first 50 inspected; none tests the phrase as a prompt.
2. `https://export.arxiv.org/api/query?search_query=abs:%22no%20mistakes%22%20AND%20abs:prompt&max_results=50`. 44 complete entries inspected before truncation; none contains "no mistakes" in the abstract.
3. `https://export.arxiv.org/api/query?search_query=abs:%22make%20mistakes%22%20AND%20abs:prompt%20AND%20abs:instruction&max_results=50`. 5 entries; none tests an instruction telling the model not to make mistakes.

### 5.3 Crossref API

1. `https://api.crossref.org/works?query.bibliographic=Holm+1979+A+Simple+Sequentially+Rejective+Multiple+Test+Procedure&rows=5`. This did not return Holm (1979).

### 5.4 Direct page fetches

Direct fetches of individual pages (arXiv abstract and HTML pages, ACL Anthology pages and BibTeX, proceedings pages, Crossref DOI records, PMC, Anthropic and OpenAI documentation, and the grey-literature pages) are listed per source in the verification log of `research/literature_review.md`.

---

## 6. Suggested wording for the paper's related-work and contribution statements

- "To our knowledge, no peer-reviewed study has tested whether appending 'Make no mistakes.' affects LLM accuracy. Informal tests on Claude Opus 5.5 [`spielerando2026makenomistakes`], Codex/GPT-5.6 [`luu2026agentic`], and five models on an extraction task [`eahd2026folklore`] found no detectable effect but were underpowered or single-run."
- "We contribute a pre-registered, paired, placebo-controlled, multi-model (Haiku/Sonnet/Opus) evaluation on procedurally generated, objectively gradable items, with equivalence tests against a pre-specified margin."
- Avoid: "first study of 'make no mistakes'", "no one has tested this", "placebo-controlled prompting is new", and "equivalence testing is new to LLM evaluation".
