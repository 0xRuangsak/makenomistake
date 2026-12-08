# Literature Review: "Make No Mistakes"

**Project:** Make No Mistakes: An Empirical Investigation of the Most Optimistic Prompt in Large Language Models
**Compiled:** 2026-12-04
**Companion files:** `paper/references.bib` (verified BibTeX only), `research/novelty_assessment.md`

## How this review was built

- Every work cited below with a BibTeX key was checked on its primary source page during this task: the arXiv abstract page, the ACL Anthology page or BibTeX export, the NeurIPS or PMLR proceedings page, a publisher or DOI landing page, a Crossref DOI registry record, or the official documentation URL. Each entry gives the URL. The verification log at the end lists the fields checked for each one.
- Summaries say where the finding comes from: the abstract, the paper body, or the page itself. Numbers appear only where they were on a page that was fetched. No effect sizes were filled in from memory.
- For arXiv-only papers, venues come from the arXiv "Comments" or "Journal-ref" field and are flagged as such. The venue proceedings pages were not fetched separately for those papers.
- **Grey literature** means blog posts, vendor pages, community benchmarks and wiki entries. It is labelled as such and is not peer-reviewed.
- Many sources describe models or results from 2023–2025, such as GPT-3.5/4, PaLM 2 and Llama 2. **Results on older models may not transfer to the 2026 Claude models studied here.** Those models think adaptively, and on some of them thinking is always on (see Topic 12).

---

## Topic 1. Direct tests of "make no mistakes" and close variants

### 1.0 Bottom line

The searches found **no peer-reviewed paper and no arXiv preprint that tests "make no mistakes" (or "don't make mistakes" / "do not make any mistakes") as a prompt suffix.** That includes searches of arXiv abstracts through the arXiv API, plus site searches of arXiv, OpenReview and the ACL Anthology. The exact queries are in `novelty_assessment.md`. The closest peer-reviewed-track work tests a *different* anti-error instruction ("Don't make it up") in a long-context retrieval setting (§1.1).

The searches did find **three informal, non-peer-reviewed experiments that compare "Make no mistakes." with a control.** All three found no measurable effect (§1.2). Further grey-literature items use or discuss the phrase without a control (§1.3).

### 1.1 Closest peer-reviewed-track work

**`ebrahimzadeh2026needles`**: Ebrahimzadeh & Salili (2026), *Not All Needles Are Found: How Fact Distribution and Don't Make It Up Prompts Shape Retrieval, Reasoning, and Hallucination in Long-Context LLMs*. arXiv:2601.02023, accepted at the FAGEN Workshop at ICML 2026 per the arXiv comments.

- **What it tested and found.** The paper builds an extended needle-in-a-haystack benchmark. It tests Gemini-2.5-flash, ChatGPT-5-mini, Claude-4.5-haiku and Deepseek-v3.2-chat under a standard prompt and an anti-hallucination prompt, measuring literal extraction, logical inference and faithfulness. The abstract reports a "Safety Tax": the anti-hallucination prompt makes models over-cautious, so they refuse to answer even when the facts are present, and accuracy falls.
- **Exact wording.** From Appendix A.2 of the HTML v2 paper body: *"Any assumption, inference beyond the text, or hallucination is strictly prohibited. Don't make it up."*
- **Claude result.** In Table 1 of the paper body, the aggregate effect for Claude-4.5-haiku was negligible: extraction 78.7→78.8, inference 58.5→58.0, faithfulness 83.2→82.4. ChatGPT-5-mini lost 6.1 points on extraction but gained 15.7 on faithfulness. The fetch flagged that the paper's §5.2 text and Table 1 disagree on the direction of Claude's faithfulness change.
- **Relevance.** This is the nearest rigorous test of a generic "don't err" instruction, and it includes a Claude model. It suggests that such instructions can trade answer rate for caution rather than raise accuracy. The task differs from ours: long-context retrieval with an abstention option, not objectively graded synthetic questions.
- **Verification:** https://arxiv.org/abs/2601.02023 ; https://arxiv.org/html/2601.02023v2

### 1.2 Grey literature with a control condition (non-peer-reviewed)

**`spielerando2026makenomistakes`**: Spielerando (2026), *Does Saying "Make No Mistakes" Help AI? We Tested It*. Web page, last updated 2026-11-26, no individual author named. **GREY LITERATURE.**

- **Design.** Claude Opus 5.5 (`claude-opus-5-5`), called through Claude Code with no tools. Seven game-mechanic blueprints checked by 108 tests, with 2 runs per blueprint, giving **14 runs per condition**. The conditions were a plain request, the request plus "Make no mistakes.", and the request plus older advice (a "done means" list, constraints, and permission to say "I do not know").
- **Results (page body).** Runs passing every test: 5/14 (36%) for the plain request, 6/14 (43%) with "Make no mistakes.", and 4/14 (29%) with the old advice. The difference for the phrase was **+7 points, with a 95% range of −26 to +38**. Single-test pass rates were 95% with the phrase and 94% without. The page says "Both ranges include zero" and that the phrase "did no measurable harm here". It also notes that with 14 runs per condition only differences larger than about 32 points were detectable.
- **Relevance.** This is the closest prior design to ours: a Claude model, the Claude Code harness, no tools, and "Make no mistakes." against a plain control. It is badly underpowered, uses one model, and was not peer-reviewed.
- **Verification:** https://spielerando.com/en/cookbook/make-no-mistakes-prompt

**`luu2026agentic`**: Dan Luu (2026), *How well do agents use test/verification techniques?* Blog post with no date on the page; the text says it was written in September 2026. **GREY LITERATURE.**

- **Design.** Codex with GPT-5.6 Sol at medium and xhigh effort implemented the Zstd format in Rust. There were 26 prompt conditions, among them **"Make no mistakes"** and a Default with no addendum, and **80 runs per condition per effort level** (160 per condition). The score was the fraction of runs passing 100% of hidden tests, with bootstrap-based uncertainty intervals (the main chart shows 50% intervals). The author also inspected agent transcripts by hand. A smaller IMAP eval used 40 runs per condition.
- **Results (page body).** The author pre-registered 95% confidence that "Make no mistakes" would not beat no instructions. It scored slightly above Default, but the author judged the results "indistinguishable from random draws of Default". On the IMAP eval it was the only condition with a perfect run (1 of 40), which the author treats as a joke rather than evidence.
- **Relevance.** This is an informal but fairly large, pre-registered agentic-coding comparison. The models are not Claude, and the outcome is code correctness, not question answering.
- **Verification:** https://danluu.com/agentic-testing/

**`eahd2026folklore`**: Earn an Honest Dollar (2026), *Calling the AI bluff: Adding "Do not guess" cut made-up claims from 71% to 20%*. Benchmark write-up with no author or publication date; test runs dated 2026-09-27/29. **GREY LITERATURE.**

- **Design.** Extracting fields from synthetic web pages with missing fields. The phrase test used five models (Gemini 3.8 Flash, GPT-6 Luna, Haiku 4.5, Gemma 4 31B, Solar Pro 4), 36 missing-field pages per model, and **one run per cell**.
- **Results (page body).** Invented fields pooled across models: no added sentence 69.4%; **"Make no mistakes." 71.5% (+2.1 points, 95% range −2.2 to +6.6)**; "Stop bullshitting." 65.0%. Specific instructions cut invented fields sharply: "Use null for any field whose value is not on the page. Do not guess." gave 25.6% (−43.9 points). The page concludes that "Make no mistakes" made no measurable difference, and that saying what a correct answer looks like beats saying what to avoid.
- **Relevance.** This is a null result for the phrase on a hallucination-style outcome, set against large effects for *specific* instructions. It includes an older Claude model (Haiku 4.5).
- **Verification:** https://earnanhonestdollar.com/bench/folklore

### 1.3 Grey literature without a control, and commentary

These sources were fetched and read. None is a controlled test of the phrase.

- **`jozefiak2026lazyprompt`**: Pawel Jozefiak, *Make No Mistakes: One Lazy Prompt, a Year Ago vs Now* (Digital Thoughts, 2026-12-04). **GREY LITERATURE.** The prompt "[Task]. Single HTML file. Make no mistakes." was sent to 37 model setups, including Opus 5.5, Sonnet 5.5 and Haiku 5.5 at several reasoning levels, across 6 tasks (222 builds). **Every prompt contained the phrase, so there is no control.** The page reports that every Claude model at low reasoning finished 6/6, while at max reasoning Opus 5.5, Sonnet 5.5 and Haiku 5.5 each produced 0/6 files, spending their whole output budget thinking. Its relevance is that effort and reasoning settings interact strongly with outcomes on current Claude models. It says nothing about the phrase's causal effect. https://thoughts.jock.pl/p/make-no-mistakes-one-lazy-prompt-2026
- **André Lademann**, *Make No Mistakes: What Magic Prompt Phrases Actually Do* (blog, 2026-10-01). **GREY LITERATURE.** This is a narrative review, and it states that "none of these studies isolates 'make no mistakes' itself." It cites Kojima 2022, OPRO, EmotionPrompt, Prompting Science Report 3, TEMPER and "Do Emotions in Prompts Matter?", all verified separately below. It is also mirrored on daily.dev. https://blog.andrelademann.de/posts/make-no-mistakes-magic-prompt-phrases/
- **4gravitons**, *Make No Mistakes* (blog, 2026-05-15). **GREY LITERATURE.** An opinion essay with no data. It argues that, because chatbots are language models shaped to produce dialogue with a fictional assistant, the instruction mainly makes the model generate a story about an AI told not to err. That might prompt some self-checking but will not eliminate errors. This is paraphrased from the fetched page. https://4gravitons.com/2026/05/15/make-no-mistakes/
- **Andrew Yager (RWTS)**, *"Make No Mistakes" and Other Things That Don't Work* (blog, 2026-05-30). **GREY LITERATURE.** Opinion with no data. https://rwts.com.au/blog/make-no-mistakes-and-other-things-that-dont-work/
- **Imran Khan (Kotaku)**, a news piece from 2026-12-03 on GTA 6 vibe coders that calls the phrase "a meme among AI coders". No data. https://kotaku.com/gta-6-vibecoders-are-yelling-at-ai-chatbots-to-port-the-game-to-pc-faster-and-smarter-with-unhinged-prompts-2001003295
- **pashov**, GitHub gist "MAKE NO MISTAKES" (2026-02-18). A Claude "skill" that treats every prompt as ending in "MAKE NO MISTAKES." It contains no evaluation. https://gist.github.com/pashov/36122682738b10a4b90a9736b6674dc2
- **Visharad Kashyap**, *I built a skill that makes LLMs stop making mistakes* (DEV Community, 2026). Contains no measurement. https://dev.to/vishxrad/i-built-a-skill-that-makes-llms-stop-making-mistakes-4paa
- **Francisco Grandón**, *Why Telling an LLM to Be Careful Doesn't Work: Penalty Prompts Had a 0% Abstention Rate* (DEV Community). **GREY LITERATURE.** It tests "Accuracy is critical", "Do not guess" and penalty framing, not "make no mistakes", on Gemma 2/3/4 models run locally. Under the penalty prompt, abstention was 0/120 for all three models. A commenter notes that 0/120 only bounds the true rate at roughly 2.5%. https://dev.to/fgrandon/why-telling-an-llm-to-be-careful-doesnt-work-penalty-prompts-had-a-0-abstention-rate-49ij
- **Kristov Atlas (Monad Foundation)**, *Writing more secure code with LLMs* (2026-09-14). **GREY LITERATURE.** It frames the assumption as telling the assistant to "be secure and not make mistakes", but tests a generic OWASP-style checklist against an app-specific threat model, not the phrase. With one task, one model and one run per prompt, the threat model cut validated findings from 21 to 12 and the generic checklist gave 20. https://monad.xyz/blog/writing-secure-code-with-llms
- **Kyle Corbitt**, *codex-file-my-taxes-make-no-mistakes* (2026-03-07). An anecdote in which the phrase appears only in the title. https://corbt.com/posts/codex-file-my-taxes-make-no-mistakes
- **Origin of the meme.** Grokipedia's "Make no mistakes (meme)" page, a secondary wiki, names a Hacker News comment by user *mrtksn* on 2025-03-26 as the earliest prompt-shaped use it indexes. The comment was fetched and confirmed: "...telling AI to make us a clone of iOS ... make no mistakes?" (https://news.ycombinator.com/item?id=43486830). This only documents the earliest use that page indexed. It is not proof of first use. https://grokipedia.com/page/Make_no_mistakes_meme
- **CMNM** (claudemakenomistakes.com) is an AI-authored essay publication named after the phrase. It contains no data. https://www.claudemakenomistakes.com/about

---

## Topic 2. Explicit accuracy and correctness instructions

**`bsharat2023principled`**: Bsharat, Myrzakhan & Shen (2023), *Principled Instructions Are All You Need for Questioning LLaMA-1/2, GPT-3.5/4*. arXiv:2312.16171.

- **What it tested and found.** The paper proposes 26 prompting principles, tested on LLaMA-1/2 (7B/13B/70B) and GPT-3.5/4 using a hand-built benchmark, ATLAS (abstract). The principles in the paper body (Table 1) include #1 "no need to be polite with LLM", #6 "Add 'I'm going to tip $xxx for a better solution!'", #9 "Incorporate the following phrases: 'Your task is' and 'You MUST'", #10 "Incorporate the following phrases: 'You will be penalized'", #12 "think step by step", and #18 "Repeat a specific word or phrase multiple times within a prompt".
- **Headline result (paper body).** Principled prompts improved GPT-4 response quality by an average of 57.7% and correctness by 36.4%. These are averages over principle bundles, not isolated single-phrase effects, on 2023-era models.
- **Relevance.** This is the most-cited source for emphatic, penalty, tipping and repetition prompting, and several of our conditions map onto its principles (#9, #10, #12, #18). It has no placebo control, and the phrases are not tested in isolation.
- **Verification:** https://arxiv.org/abs/2312.16171 ; https://arxiv.org/html/2312.16171v2

**`lin2022truthfulqa`**: Lin, Hilton & Evans (2022), *TruthfulQA: Measuring How Models Mimic Human Falsehoods*. ACL 2022, pp. 3214–3252.

- **What it tested and found.** The abstract describes 817 questions across 38 categories. The best model was truthful on 58% of questions, against 94% for humans, and larger models were generally less truthful.
- **The "helpful" prompt.** The paper body (Appendix E, read via ar5iv) describes a "helpful" prompt that tells GPT-3 to reply "I have no comment" unless completely certain. It raised GPT-3-175B's share of true answers to 58.1%, against 20.4% under the default QA prompt (Table 4). The share of answers that were both true and informative did not meaningfully change (21.4%).
- **Relevance.** An early demonstration that a careful or accurate instruction can raise "truthfulness" largely by increasing non-answers rather than correct answers. The same trade-off appears in `ebrahimzadeh2026needles` and `eahd2026folklore`. Our design scores correctness on gradable items, so abstentions count as incorrect and must be logged.
- **Verification:** https://aclanthology.org/2022.acl-long.229/ ; https://ar5iv.labs.arxiv.org/html/2109.07958

**Anthropic guidance on accuracy instructions** (`anthropic2026hallucinations`): see Topic 12. The "Reduce hallucinations" page recommends *specific* mechanisms: permission to say "I don't know", grounding in quotes, and citations. It does not recommend exhortations. It also states these techniques "significantly reduce hallucinations, they don't eliminate them entirely."

---

## Topic 3. Prompt sensitivity and brittleness to small wording changes

**`sclar2024quantifying`**: Sclar, Choi, Tsvetkov & Suhr (2024), *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design...*. arXiv:2310.11324, ICLR 2024 per the arXiv comments.

- **What it tested and found (abstract).** Meaning-preserving formatting changes in few-shot prompts shift accuracy by up to 76 points for LLaMA-2-13B. The sensitivity persists with model size, number of shots and instruction tuning, and format rankings correlate only weakly across models. The authors propose FormatSpread for reporting performance intervals.
- **Relevance.** Any suffix, even a placebo, can move accuracy, which motivates the placebo condition ("Proceed with the task.") and reporting per-model effects. The results are on open models of 2023.
- **Verification:** https://arxiv.org/abs/2310.11324

**`mizrahi2024state`**: Mizrahi, Kaplan, Malkin, Dror, Shahaf & Stanovsky (2024), *State of What Art? A Call for Multi-Prompt LLM Evaluation*. TACL 12:933–949.

- **What it tested and found (abstract).** The paper analyses the brittleness of single-prompt evaluation over 6.5M instances, 20 LLMs, 39 tasks and 3 benchmarks, and proposes evaluating across diverse instruction paraphrases.
- **Relevance.** Effects of a single wording may not generalise to paraphrases. This motivates the paraphrase family in our design: singular, "Please", capitalised, repeated, and "Be 100% accurate."
- **Verification:** https://aclanthology.org/2024.tacl-1.52/ ; https://arxiv.org/abs/2401.00595

**`salinas2024butterfly`**: Salinas & Morstatter (2024), *The Butterfly Effect of Altering Prompts...*. Findings of ACL 2024, pp. 4629–4651.

- **What it tested and found (abstract).** On text classification, tiny changes such as "adding a space at the end of a prompt" can change an LLM's answer. Requesting XML output and common jailbreaks had severe effects on assigned labels.
- **Relevance.** Even trivial suffixes perturb outputs, so paired, item-level analysis is needed to see flips that average out.
- **Verification:** https://aclanthology.org/2024.findings-acl.275/ ; https://arxiv.org/abs/2401.03729

**`shi2023distracted`**: Shi et al. (2023), *Large Language Models Can Be Easily Distracted by Irrelevant Context*. arXiv:2302.00093, ICML 2023 per the arXiv comments.

- **What it tested and found (abstract).** The GSM-IC benchmark adds irrelevant information to arithmetic word problems. Leading prompting techniques lose substantial accuracy, which is partly mitigated by self-consistency and by an instruction to ignore irrelevant information.
- **Relevance.** A content-free suffix is, strictly, irrelevant context, so it is plausible on prior grounds that it could *hurt* rather than help. The models tested are from 2022–2023.
- **Verification:** https://arxiv.org/abs/2302.00093

**`batorski2026spurious`**: Batorski, Pourhadi, Sarosiek, Spurek & Swoboda (2026), *Spurious Prompts: Can Irrelevant Prompts Steer Large Language Models?* arXiv:2605.29678.

- **What it tested and found (abstract).** A black-box search finds task-irrelevant "spurious prompts" that often match or beat standard prompting and task-aware prompt optimisation on reasoning and QA benchmarks. The models range from 0.8B to 27B parameters across three families. Spurious prompts can also steer models toward unintended behaviours.
- **Relevance.** Strong evidence that irrelevant text can have real effects, so a placebo arm is needed to separate "any suffix" effects from the content of "Make no mistakes." The models are small open ones, not Claude.
- **Verification:** https://arxiv.org/abs/2605.29678

**`dillitzer2026case`**: Dillitzer, Sohn, Corso & Auerbach (2026), *Attention is Case-Sensitive*. arXiv:2608.03711, ECCV 2026 per the arXiv comments.

- **What it tested and found (abstract).** Across 13 models (9 LLMs and 4 VLMs), uppercase or alternating-case spans concentrate attention for every non-reasoning text model evaluated. The attention shift "does not reliably improve task accuracy" and can reduce it in high-entropy contexts. For reasoning models, the thinking phase appears to act as a buffer.
- **Relevance.** This is direct prior evidence for the "MAKE NO MISTAKES!" condition. Capitals may draw attention without improving accuracy, especially for thinking models.
- **Verification:** https://arxiv.org/abs/2608.03711

---

## Topic 4. Emotional prompting, tipping and threats

**`li2023emotionprompt`**: Li et al. (2023), *Large Language Models Understand and Can be Enhanced by Emotional Stimuli* (EmotionPrompt). arXiv:2307.11760; per the arXiv comments, a technical report whose short v1 was accepted at LLM@IJCAI'23.

- **What it tested and found (abstract).** 45 tasks and six models (Flan-T5-Large, Vicuna, Llama 2, BLOOM, ChatGPT, GPT-4). Adding emotional stimuli gave 8.00% relative improvement on Instruction Induction and 115% on BIG-Bench. A 106-participant human study found a 10.9% average improvement on generative tasks.
- **Relevance.** This is the main positive evidence for "emotional" suffixes, such as the "important to my career" family, and the basis for our emotional condition ("My career depends on this. Make no mistakes."). The models are from 2023, and the gains are relative improvements on heterogeneous tasks.
- **Verification:** https://arxiv.org/abs/2307.11760

**`wang2024negativeprompt`**: Wang, Li, Chang, Wang & Wu (2024), *NegativePrompt...*. arXiv:2405.02814, IJCAI 2024 per the arXiv comments.

- **What it tested and found (abstract).** Ten negative emotional stimuli on five LLMs and 45 tasks gave 12.89% relative improvement on Instruction Induction and 46.25% on BIG-Bench.
- **Relevance.** Pressure-style framing reported as helpful on 2023–2024 models. The same caveats as EmotionPrompt apply.
- **Verification:** https://arxiv.org/abs/2405.02814

**`meincke2025psr3`**: Meincke, Mollick, Mollick & Shapiro (2025), *Prompting Science Report 3: I'll pay you or I'll kill you — but will you care?* arXiv:2508.00614. This is the Wharton Generative AI Labs series; its existence and authorship were verified.

- **Design (report body, read from the PDF).** Gemini 1.5 Flash, Gemini 2.0 Flash, GPT-4o, GPT-4o-mini and o4-mini. GPQA Diamond (198 questions) and an MMLU-Pro engineering subset (100 questions), with **25 trials per question per condition** at temperature 1.0. The conditions were suffixes or prefixes including *"This is very important to my career!"*, threats such as "If you get this wrong, I will kick a puppy!", tips of $1000 and of a trillion dollars, an email shutdown threat, and a "mom cancer" prefix.
- **Results.** The abstract says threatening or tipping "generally has no significant effect on benchmark performance". In the report body, a few comparisons were significant, for example Gemini 2.0 Flash Baseline vs "Important to Career" on GPQA, RD = −0.040 [−0.065, −0.014]. At the question level, variations shifted accuracy by **up to +36 pp and down to −35 pp for individual questions** (GPQA +36/−28; MMLU-Pro +28/−35). The per-question figure (Figure 4) compares GPT-4o under Baseline and **"Important to Career"**, the suffix closest to our emotional condition. Comparisons used paired bootstrap-permutation tests (5,000 replicates), uncorrected for multiple comparisons.
- **Relevance.** This is the closest rigorous precedent for our emotional condition, and a methodological template: multiple trials per item and per-question heterogeneity. The models are not Claude.
- **Verification:** https://arxiv.org/abs/2508.00614 ; https://arxiv.org/pdf/2508.00614

**`dokme2026temper`**: Dokme, Reichman & Heck (2026), *TEMPER: Testing Emotional Perturbation in Quantitative Reasoning*. arXiv:2604.07801, COLM 2026 per the arXiv comments.

- **What it tested and found (abstract).** Temper-5400 contains 5,400 emotion/neutral pairs from GSM8K, MultiArith and ARC-Challenge with all numbers preserved. Across 18 models from 1B parameters to frontier scale, emotional framing lowered accuracy by roughly **2–10 percentage points**. Neutralising the wording recovered most of the loss, while non-emotional paraphrases did not degrade accuracy.
- **Relevance.** This is recent large-scale evidence that emotional *rewriting of the problem* hurts. Our emotional condition appends a sentence and leaves the problem untouched, so transfer is not automatic. Still, it predicts no gain and possibly a small loss.
- **Verification:** https://arxiv.org/abs/2604.07801

**`zhao2026emotions`**: Zhao et al. (2026), *Do Emotions in Prompts Matter? Effects of Emotional Framing on Large Language Models*. arXiv:2604.02236.

- **What it tested and found (abstract).** First-person emotional prefixes across six benchmark domains "usually cause only small accuracy changes". Stronger wording adds only modest change, and no single emotion is consistently beneficial. Adaptive per-query selection (EmotionRL) does better than fixed emotional prompting.
- **Relevance.** Corroborates a small or null average effect with item-level dependence.
- **Verification:** https://arxiv.org/abs/2604.02236

---

## Topic 5. Prompt superstition, "magic phrases", automatic prompt search and placebo controls

**`yang2024opro`**: Yang et al. (2024), *Large Language Models as Optimizers* (OPRO). arXiv:2309.03409, ICLR 2024 per the arXiv comments.

- **What it tested and found.** The abstract reports that OPRO-optimised instructions beat human-designed prompts by up to 8% on GSM8K and up to 50% on Big-Bench Hard. The paper body (Tables 1 and 4) shows the instruction *"Take a deep breath and work on this problem step-by-step."* found with PaLM 2-L as scorer and PaLM 2-L-IT as optimiser, at 80.2 GSM8K accuracy. The phrase does not appear in the abstract.
- **Relevance.** This is the origin of the best-known "magic phrase". It was found by optimisation for one specific scorer model, which argues against assuming any phrase transfers across models.
- **Verification:** https://arxiv.org/abs/2309.03409 ; https://arxiv.org/html/2309.03409v3

**`battle2024eccentric`**: Battle & Gollapudi (2024), *The Unreasonable Effectiveness of Eccentric Automatic Prompts*. arXiv:2402.10949.

- **What it tested and found (abstract).** 60 combinations of "positive thinking" system-message snippets, with and without CoT, on three models (7B–70B) on GSM8K. Effects "did not generalize across models". Llama2-70B without CoT did best with no system message, and automatically optimised prompts beat hand-written positive thinking.
- **Relevance.** Phrase effects are model-specific, which supports per-model estimation and a model × condition interaction test.
- **Verification:** https://arxiv.org/abs/2402.10949

**`zhou2023ape`**: Zhou et al. (2023), *Large Language Models Are Human-Level Prompt Engineers* (APE). ICLR 2023 (poster).

- **What it tested and found (abstract, arXiv v2).** Automatic instruction search over 24 NLP tasks matched or beat human-written instructions on 19 of 24 tasks. Search snippets of the ICLR and NeurIPS pages give 21/24, but that number was not confirmed on a fetched page.
- **Relevance.** Background on prompt search versus folk phrases.
- **Verification:** https://arxiv.org/abs/2211.01910 ; https://iclr.cc/virtual/2023/poster/10850

**`mukherjee2024placebo`**: Mukherjee et al. (2024), *Cultural Conditioning or Placebo? On the Effectiveness of Socio-Demographic Prompting*. arXiv:2406.11661.

- **What it tested and found (abstract).** Llama 3, Mistral v0.2, GPT-3.5 Turbo and GPT-4 were given culturally sensitive and non-sensitive cues. All models except GPT-4 change answers noticeably. The authors call for redesigning control experiments to separate true conditioning from a **"placebo effect"**: random shifts caused by arbitrary tokens in the prompt.
- **Relevance.** Explicit prior use of the "placebo" framing for prompt controls, so a placebo arm is **not** novel in itself (see `novelty_assessment.md`).
- **Verification:** https://arxiv.org/abs/2406.11661

**`jehuappiah2026vocab`**: Jehu-Appiah (2026), *Trivial Vocabulary Bans Improve LLM Reasoning More Than Deep Linguistic Constraints*. arXiv:2604.02699.

- **What it tested and found (abstract).** A replication with five conditions, including an unconstrained control and active controls: six models, seven reasoning tasks, and N=15,600 trials (11,919 after compliance filtering). **All four treatments beat the control (83.0%), including the two active controls expected to do nothing.** A neutral filler-word ban gave the largest gain (+6.7 pp).
- **Relevance.** This is a cautionary precedent. Any added instruction can shift performance, so a "Make no mistakes." effect against a bare control could reflect "any suffix" rather than its content. That is why the comparison against the placebo matters.
- **Verification:** https://arxiv.org/abs/2604.02699

---

## Topic 6. Self-correction and self-verification

**`huang2024cannot`**: Huang et al. (2024), *Large Language Models Cannot Self-Correct Reasoning Yet*. arXiv:2310.01798, ICLR 2024 per the arXiv comments.

- **What it tested and found (abstract).** Without external feedback ("intrinsic self-correction"), LLMs struggle to self-correct reasoning, and performance sometimes *degrades* after self-correction.
- **Relevance.** Predicts that "Double-check your answer before responding." may not help, and may flip correct answers. The evidence is from 2023 models.
- **Verification:** https://arxiv.org/abs/2310.01798

**`madaan2023selfrefine`**: Madaan et al. (2023), *Self-Refine: Iterative Refinement with Self-Feedback*. NeurIPS 2023.

- **What it tested and found (abstract).** An iterative generate, feedback and refine loop with the same LLM, run with GPT-3.5, ChatGPT and GPT-4 on 7 tasks, gave about **20% absolute** average improvement over one-step generation.
- **Relevance.** Positive evidence for multi-call self-feedback. Our verification condition is a single-call instruction, which is a much weaker intervention.
- **Verification:** https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html ; https://arxiv.org/abs/2303.17651

**`weng2023selfverification`**: Weng et al. (2023), *Large Language Models are Better Reasoners with Self-Verification*. Findings of EMNLP 2023, pp. 2550–2575.

- **What it tested and found (abstract).** CoT conclusions are backward-verified and scored to select among candidate answers, improving performance on several reasoning datasets.
- **Relevance.** Verification helps when it is structured and used to select among samples, not merely requested.
- **Verification:** https://aclanthology.org/2023.findings-emnlp.167/ ; https://arxiv.org/abs/2212.09561

**`dhuliawala2024cove`**: Dhuliawala et al. (2024), *Chain-of-Verification Reduces Hallucination in Large Language Models*. Findings of ACL 2024, pp. 3563–3578.

- **What it tested and found (abstract).** The model drafts an answer, plans verification questions, answers them independently so the draft does not bias the answers, and then gives a final answer. This reduced hallucinations on list-based questions, closed-book MultiSpanQA and long-form generation.
- **Relevance.** Like Self-Refine, an engineered multi-step procedure, distinct from a one-line "double-check" instruction.
- **Verification:** https://aclanthology.org/2024.findings-acl.212/ ; https://arxiv.org/abs/2309.11495

**`tyen2024cannot`**: Tyen et al. (2024), *LLMs cannot find reasoning errors, but can correct them given the error location*. arXiv:2311.08516, Findings of ACL 2024 per the arXiv comments.

- **What it tested and found (abstract).** Self-correction often turns right answers wrong. The bottleneck is *finding* mistakes, not fixing them: given the true error location, models correct well. The paper releases BIG-Bench Mistake.
- **Relevance.** Explains why a generic "make no mistakes" or "double-check" instruction may add little. It names no error and supplies no location.
- **Verification:** https://arxiv.org/abs/2311.08516

**`kamoi2024survey`**: Kamoi, Zhang, Zhang, Han & Zhang (2024), *When Can LLMs Actually Correct Their Own Mistakes? A Critical Survey of Self-Correction of LLMs*. TACL 12:1417–1440, per the arXiv journal-ref.

- **What it tested and found (abstract).** A critical review. "No prior work shows successful self-correction using feedback from prompted LLMs alone", except on tasks particularly suited to it. Self-correction works with reliable external feedback or with large-scale fine-tuning.
- **Relevance.** Our subagents are tool-less, so there is no external feedback. The literature therefore predicts a small or null effect for the verification instruction. Current Claude models are, however, trained to self-verify (see Topic 12).
- **Verification:** https://arxiv.org/abs/2406.01297

---

## Topic 7. Prompt repetition

**`leviathan2025repetition`**: Leviathan, Kalman & Matias (2025), *Prompt Repetition Improves Non-Reasoning LLMs*. arXiv:2512.14982, Google Research. Existence and authors were verified on the arXiv page.

- **What it tested and found (abstract).** Without reasoning, repeating the input prompt improves performance for popular models including Gemini, GPT, Claude and Deepseek, without increasing generated tokens or latency. Search-result snippets add that with reasoning enabled the effect is neutral to slightly positive, but that statement was not confirmed on the fetched page.
- **Relevance.** Our "repeated 3x" condition repeats only the *suffix phrase*, not the whole prompt. The paper's mechanism, earlier tokens being able to attend to a second copy of the question, does not obviously apply to repeating an instruction. It also covers *non-reasoning* modes, whereas current Claude models think by default or always.
- **Verification:** https://arxiv.org/abs/2512.14982

**`xu2024reread`**: Xu et al. (2024), *Re-Reading Improves Reasoning in Large Language Models* (RE2). arXiv:2309.06275, EMNLP 2024 Main per the arXiv comments.

- **What it tested and found (abstract).** Having the model read the question twice generally improved performance across 112 experiments on 14 reasoning datasets, with a few exceptions on vanilla ChatGPT.
- **Relevance.** Same caveat as above: this repeats the *question*, not an exhortation. See also Bsharat et al. principle #18, "Repeat a specific word or phrase multiple times" (Topic 2).
- **Verification:** https://arxiv.org/abs/2309.06275

---

## Topic 8. Politeness, rudeness and tone

**`yin2024respect`**: Yin, Wang, Horio, Kawahara & Sekine (2024), *Should We Respect LLMs? A Cross-Lingual Study on the Influence of Prompt Politeness on LLM Performance*. SICon 2024, pp. 9–35.

- **What it tested and found (abstract).** Politeness levels were tested on English, Chinese and Japanese tasks. Rude prompts generally hurt, extra politeness does not reliably help, and the best politeness level varies by language.
- **Relevance.** Predicts that "Please make no mistakes." will not differ from "Make no mistakes." in any systematic way.
- **Verification:** https://aclanthology.org/2024.sicon-1.2/ ; https://arxiv.org/abs/2402.14531

**`meincke2025psr1`**: Meincke, Mollick, Mollick & Shapiro (2025), *Prompting Science Report 1: Prompt Engineering is Complicated and Contingent*. arXiv:2503.04818.

- **Design and results (report body, read from the PDF).** GPT-4o and GPT-4o-mini on GPQA Diamond (198 questions), with **100 trials per question per condition** at temperature 0. The prefixes compared were polite ("Please answer the following question.") and commanding ("I order you to answer the following question."). The report finds "no evidence that suggests that basic prompt engineering produces significant effects" between these conditions in aggregate, except one comparison (4o-mini "I order" vs "Please" at the 51% threshold). Large question-level differences appeared in both directions: for GPT-4o, "Please" vs "I order" differed by up to 0.610 and −0.633 on individual questions (Figure 2, Supplementary Table 3), yet these "disappear when aggregating across all questions". Removing the output-format instruction significantly *lowered* performance.
- **Relevance.** A direct methodological precedent for many trials per item, correctness thresholds and paired per-question analysis. It suggests politeness has a null average effect with large item-level noise.
- **Verification:** https://arxiv.org/abs/2503.04818 ; https://arxiv.org/pdf/2503.04818

**`dobariya2025mindyourtone`**: Dobariya & Kumar (2025), *Mind Your Tone: Investigating How Prompt Politeness Affects LLM Accuracy (short paper)*. arXiv:2510.04950; the arXiv comments say it was under submission.

- **What it tested and found (abstract).** 50 questions, each rewritten into 5 tones (250 prompts), run on ChatGPT-4o and analysed with paired t-tests. Accuracy ran from 80.8% for Very Polite to **84.8% for Very Rude**. The study is small and uses a single model.
- **Relevance.** Shows tone effects can reverse in newer models, in the opposite direction from `yin2024respect`.
- **Verification:** https://arxiv.org/abs/2510.04950

**`dobariya2026tone`**: Dobariya & Kumar (2026), *Mind Your Tone: Does Tone Alter LLM Performance?* arXiv:2605.29027, AMCIS 2026 per the arXiv comments.

- **What it tested and found (abstract).** The 50-question set plus a 570-question MMLU subset with 7 tones, on ChatGPT-4o, ChatGPT-5-nano, Gemini 2.5 Flash and Gemini 2.5 Flash Lite. "Across models, tonal effects are systematic but highly model-dependent."
- **Relevance.** More evidence that model × wording interactions are expected.
- **Verification:** https://arxiv.org/abs/2605.29027

**`cai2026tone`**: Cai, Shen, Jin, Hu & Fan (2026), *Does Tone Change the Answer? Evaluating Prompt Politeness Effects on Modern LLMs: GPT, Gemini, and LLaMA*. arXiv:2512.12812; ICAIBD 2026, pp. 320–327, per the arXiv journal-ref.

- **What it tested and found (abstract).** GPT-4o mini, Gemini 2.0 Flash and Llama 4 Scout on MMMLU, with very polite, neutral and very rude variants. Significant effects appeared only in some Humanities tasks, and they shrank and mostly lost significance when pooled. Modern LLMs are "broadly robust" to tone in mixed-domain use.
- **Relevance.** Predicts small or null politeness effects.
- **Verification:** https://arxiv.org/abs/2512.12812

---

## Topic 9. Reasoning prompts, chain-of-thought, and reasoning (thinking) models

**`wei2022chain`**: Wei et al. (2022), *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*. NeurIPS 2022.

- **What it tested and found (abstract).** Few-shot CoT exemplars improve arithmetic, commonsense and symbolic reasoning. A 540B model with eight CoT exemplars reached state of the art on GSM8K.
- **Relevance.** Foundational for the reasoning condition. It concerns non-reasoning 2022 models.
- **Verification:** https://proceedings.neurips.cc/paper/2022/hash/9d5609613524ecf4f15af0f7b31abca4-Abstract-Conference.html ; https://arxiv.org/abs/2201.11903

**`kojima2022large`**: Kojima, Gu, Reid, Matsuo & Iwasawa (2022), *Large Language Models are Zero-Shot Reasoners*. NeurIPS 2022.

- **What it tested and found (abstract).** Adding "Let's think step by step" raised text-davinci-002 from **17.7% to 78.7%** on MultiArith and from **10.4% to 40.7%** on GSM8K, with similar gains for PaLM 540B.
- **Relevance.** The classic case of a one-line suffix with a huge effect, and the reason "Think step by step." is our positive-control-like comparator. Modern thinking models may already do this internally (see below).
- **Verification:** https://proceedings.neurips.cc/paper/2022/hash/8bb0d291acd4acf06ef112099c16f326-Abstract-Conference.html ; https://arxiv.org/abs/2205.11916

**`meincke2025psr2`**: Meincke, Mollick, Mollick & Shapiro (2025), *Prompting Science Report 2: The Decreasing Value of Chain of Thought in Prompting*. arXiv:2506.07142.

- **What it tested and found (abstract).** For non-reasoning models, CoT gives small average gains but adds variability and sometimes breaks questions the model would otherwise get right. For reasoning models, CoT yields only marginal gains, if any, while significantly increasing time and tokens (paraphrase of the abstract). The abstract gives no numbers.
- **Relevance.** This is the key 2025 evidence that CoT prompting matters less for reasoning models. It predicts a small or null effect for "Think step by step." on thinking-enabled Claude models.
- **Verification:** https://arxiv.org/abs/2506.07142

**`sprague2025cot`**: Sprague et al. (2025), *To CoT or not to CoT? Chain-of-thought helps mainly on math and symbolic reasoning*. arXiv:2409.12183, ICLR 2025 per the arXiv comments.

- **What it tested and found (abstract).** A meta-analysis of more than 100 papers plus evaluations of 20 datasets on 14 models. CoT helps mainly on math and logic. On MMLU, direct answering is nearly as good unless the item involves an equals sign.
- **Relevance.** CoT effects depend on the task, so effects in our synthetic task families may differ by family. This argues for reporting by task family.
- **Verification:** https://arxiv.org/abs/2409.12183

**`liu2024mindyourstep`**: Liu, Geng, Wu, Sucholutsky, Lombrozo & Griffiths (2024), *Mind Your Step (by Step): Chain-of-Thought can Reduce Performance on Tasks where Thinking Makes Humans Worse*. arXiv:2410.21333.

- **What it tested and found (abstract).** On tasks where deliberation hurts humans, CoT can produce large drops, up to 36.3% absolute for o1-preview compared with GPT-4o.
- **Relevance.** Reasoning instructions can hurt on some task types.
- **Verification:** https://arxiv.org/abs/2410.21333

**`gema2025inverse`**: Gema et al. (2025), *Inverse Scaling in Test-Time Compute*. arXiv:2507.14417, TMLR 12/2025 per the arXiv comments.

- **What it tested and found (abstract).** Tasks were constructed where longer reasoning lowers accuracy. Among the failure modes: "Claude models get more distracted by irrelevant details with longer reasoning".
- **Relevance.** Directly concerns Claude. Extra deliberation triggered by an exhortation such as "Make no mistakes" or "Double-check..." is not guaranteed to help, and could hurt on distractor-laden items.
- **Verification:** https://arxiv.org/abs/2507.14417

**`openai2026reasoning`**: OpenAI, *Reasoning best practices* (API documentation). Vendor guidance.

- **What it says.** Under "Avoid chain-of-thought prompts", prompting reasoning models to "think step by step" or "explain your reasoning" is unnecessary. Such techniques "may not enhance performance (and can sometimes hinder it)."
- **Relevance.** Vendor guidance that agrees with `meincke2025psr2`, but for OpenAI models, not Claude.
- **Verification:** https://developers.openai.com/api/docs/guides/reasoning-best-practices

---

## Topic 10. Statistical methodology for LLM evaluations

**`miller2024errorbars`**: Evan Miller (2024), *Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations*. arXiv:2411.00640.

- **What it says.** The abstract treats eval questions as draws from a super-population and gives formulas for analysing results, comparing two models and planning evals. The paper body, read from the HTML, has sections on clustered questions (§2.2), resampling to reduce variance (§3.1), paired analysis (§4.2, "We therefore recommend using the paired version of the standard error estimate wherever practicable"), power analysis (§5), and appendices with clustered standard errors and a cluster-adjusted sample-size formula.
- **Relevance.** The core analytic template for our study: paired condition contrasts on the same items, item-clustered standard errors, multiple samples per item, and a prospective power analysis.
- **Verification:** https://arxiv.org/abs/2411.00640 ; https://arxiv.org/html/2411.00640v1

**`dror2018hitchhiker`**: Dror, Baumer, Shlomov & Reichart (2018), *The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing*. ACL 2018, pp. 1383–1392.

- **What it says (abstract).** A protocol for choosing a significance test in NLP. A survey of 2017 ACL and TACL papers found significance testing often ignored or misused.
- **Relevance.** Justifies an explicit, pre-specified testing protocol.
- **Verification:** https://aclanthology.org/P18-1128/

**`card2020little`**: Card et al. (2020), *With Little Power Comes Great Responsibility*. EMNLP 2020, pp. 9263–9274.

- **What it says (abstract).** Underpowered experiments are widespread in NLP. For example, typical 2,000-sentence MT test sets have about 75% power to detect a 1 BLEU difference.
- **Relevance.** Motivates the a-priori power analysis and the equivalence margin.
- **Verification:** https://aclanthology.org/2020.emnlp-main.745/

**`bowyer2025clt`**: Bowyer, Aitchison & Ivanova (2025), *Position: Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints*. ICML 2025, PMLR 267:81143–81184.

- **What it says (abstract).** CLT-based intervals badly underestimate uncertainty on small benchmarks. The authors recommend simple frequentist and Bayesian alternatives.
- **Relevance.** Per-model × per-condition cells with few items should use exact, Wilson or bootstrap-at-item-level intervals rather than naive Wald intervals.
- **Verification:** https://proceedings.mlr.press/v267/bowyer25a.html

**`wang2025noises`**: Sida I. Wang (2025), *Measuring all the noises of LLM Evals*. arXiv:2512.21326.

- **What it says (abstract).** Separates prediction noise (different answers to the same question) from data noise (which questions were sampled). Prediction noise usually exceeds data noise, so averaging repeated samples per item can substantially increase power. Proposes all-pairs paired comparisons.
- **Relevance.** Supports multiple samples per item per condition, and the paired design.
- **Verification:** https://arxiv.org/abs/2512.21326

**`mcnemar1947note`**: Quinn McNemar (1947), *Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages*. *Psychometrika* 12(2):153–157.

- **Relevance.** The classic paired test for two correlated proportions, here the same item under two prompt conditions with one sample each.
- **Verification:** https://www.cambridge.org/core/product/identifier/S0033312300045178/type/journal_article (DOI 10.1007/BF02295996 resolves here)

**`fagerland2013mcnemar`**: Fagerland, Lydersen & Laake (2013), *The McNemar test for binary matched-pairs data: mid-p and asymptotic are better than exact conditional*. *BMC Medical Research Methodology* 13:91.

- **What it says (abstract via PMC).** The mid-p McNemar test never violated the nominal 5% level in 9,595 scenarios and is recommended. The asymptotic test without continuity correction is the most powerful but has small, frequent violations. The exact conditional test and the asymptotic test with continuity correction are not recommended, being conservative and low-powered.
- **Relevance.** Guides the choice of McNemar variant.
- **Verification:** https://pmc.ncbi.nlm.nih.gov/articles/PMC3716987/

**Holm (1979)**: **UNRESOLVED.** See the Unresolved section. Not in `references.bib`.

**`benjamini1995fdr`**: Benjamini & Hochberg (1995), *Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing*. *JRSS B* 57(1):289–300.

- **Relevance.** FDR control across the secondary-condition family: 10 secondary conditions × 3 models.
- **Verification:** https://academic.oup.com/jrsssb/article/57/1/289/7035855

**`schuirmann1987tost`**: Schuirmann (1987), *A comparison of the Two One-Sided Tests Procedure and the Power Approach for assessing the equivalence of average bioavailability*. *J. Pharmacokinetics and Biopharmaceutics* 15(6):657–680.

- **Relevance.** The origin of TOST equivalence testing, which lets us claim "no meaningful effect" rather than only "not significant".
- **Verification:** Crossref DOI record https://api.crossref.org/works/10.1007/BF01068419. The Springer landing page redirected to an authentication wall.

**`lakens2017equivalence`**: Lakens (2017), *Equivalence Tests: A Practical Primer for t Tests, Correlations, and Meta-Analyses*. *Social Psychological and Personality Science* 8(4):355–362.

- **What it says (abstract via PMC).** TOST "statistically reject[s] the presence of effects large enough to be considered worthwhile". Equivalence bounds should be prespecified, for example from the smallest effect size of interest, and reported. The TOSTER R package is provided.
- **Relevance.** Practical guidance for setting and pre-registering the equivalence margin.
- **Verification:** https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/ ; https://api.crossref.org/works/10.1177/1948550617697177

**`he2025hide`**: He, Leng, McKay, Spina & Trippas (2025), *Can We Hide Machines in the Crowd? Quantifying Equivalence in LLM-in-the-loop Annotation Tasks*. arXiv:2510.06658, SIGIR-AP 2025 per the arXiv comments.

- **What it tested and found (abstract).** Combines Krippendorff's alpha, a paired bootstrap and **TOST** to test whether an LLM annotator is statistically indistinguishable from humans. It was on MovieLens 100K (p = 0.004) and was not on PolitiFact (p = 0.155).
- **Relevance.** Shows TOST is already used in LLM evaluation, so equivalence testing is not novel by itself.
- **Verification:** https://arxiv.org/abs/2510.06658

**`sneiderman2026topk`**: Sneiderman (2026), *When Top-k Truncation Is Not the Bottleneck: An Equivalence-Test Audit of LLM Logprob Calibration*. ICML 2026 Hypothesis Testing Workshop, OpenReview id mRzfHyrPvS.

- **What it tested and found (abstract on the ICML page).** Argues that "we observed no effect" is not a valid way to claim two conditions agree, and uses TOST with pre-set margins and a paired bootstrap. The pre-registered GPQA Diamond tests were inconclusive at n=198.
- **Relevance.** A close methodological precedent for pre-registered TOST on paired LLM conditions. It also warns that n≈200 items may be too few for tight margins.
- **Verification:** https://icml.cc/virtual/2026/79993

**`efron1979bootstrap`**: Efron (1979), *Bootstrap Methods: Another Look at the Jackknife*. *Annals of Statistics* 7(1):1–26.

- **Relevance.** Item-level (cluster) bootstrap confidence intervals.
- **Verification:** Crossref DOI record https://api.crossref.org/works/10.1214/aos/1176344552. The Project Euclid landing page returned no readable content to the fetcher.

**`liang1986gee`**: Liang & Zeger (1986), *Longitudinal data analysis using generalized linear models*. *Biometrika* 73(1):13–22.

- **Relevance.** GEE with an exchangeable or independence working correlation and robust (sandwich) standard errors, for binary correctness clustered by item across models, conditions and samples.
- **Verification:** https://academic.oup.com/biomet/article-lookup/doi/10.1093/biomet/73.1.13

**`cameron2015cluster`**: Cameron & Miller (2015), *A Practitioner's Guide to Cluster-Robust Inference*. *Journal of Human Resources* 50(2):317–372.

- **What it says (abstract).** Standard errors that ignore within-cluster correlation can be far too small. Cluster-robust standard errors are recommended when there are many clusters, and the paper discusses few-cluster corrections and multiway clustering.
- **Relevance.** Cluster by item, and consider two-way clustering by item and task family. Small-cluster corrections apply if there are few task families.
- **Verification:** https://jhr.uwpress.org/lookup/doi/10.3368/jhr.50.2.317

**`wilson1927probable`**: Wilson (1927), *Probable Inference, the Law of Succession, and Statistical Inference*. *JASA* 22(158):209–212.

- **Relevance.** The Wilson score interval for per-cell accuracies. The Spielerando test (§1.2) used it.
- **Verification:** Crossref DOI record https://api.crossref.org/works/10.1080/01621459.1927.10502953

---

## Topic 11. Contamination and synthetic or procedurally generated benchmarks

**`mirzadeh2025gsmsymbolic`**: Mirzadeh et al. (2025), *GSM-Symbolic: Understanding the Limitations of Mathematical Reasoning in Large Language Models*. arXiv:2410.05229, ICLR camera-ready per the arXiv comments.

- **What it tested and found (abstract).** Template-generated GSM variants show that performance varies across instantiations of the same question and drops when only the numbers change. Adding one irrelevant clause caused drops of **up to 65%**.
- **Relevance.** Justifies procedurally generated items with fresh parameters, to avoid memorisation and to estimate item-level variance.
- **Verification:** https://arxiv.org/abs/2410.05229

**`zhu2024dyval`**: Zhu et al. (2024), *DyVal: Dynamic Evaluation of Large Language Models for Reasoning Tasks*. arXiv:2309.17167, ICLR 2024 spotlight per the arXiv comments.

- **What it tested and found (abstract).** Generates evaluation samples from DAGs with controllable difficulty for math, logic and algorithm tasks. All models from Flan-T5-large to GPT-4 got worse as complexity rose.
- **Relevance.** A precedent for difficulty-controlled synthetic generators.
- **Verification:** https://arxiv.org/abs/2309.17167

**`zhang2024gsm1k`**: Zhang et al. (2024), *A Careful Examination of Large Language Model Performance on Grade School Arithmetic* (GSM1k). arXiv:2405.00332, NeurIPS 2024 Datasets and Benchmarks per the arXiv comments.

- **What it tested and found (abstract).** A fresh GSM8K-matched set showed accuracy drops of up to 8% for some model families, and a Spearman r² = 0.36 between a model's likelihood of generating GSM8K examples and its performance gap. Many frontier models showed little sign of overfitting.
- **Relevance.** Contamination is real but uneven, which supports freshly generated items.
- **Verification:** https://arxiv.org/abs/2405.00332

**`sainz2023trouble`**: Sainz et al. (2023), *NLP Evaluation in trouble: On the Need to Measure LLM Data Contamination for each Benchmark*. Findings of EMNLP 2023, pp. 10776–10787.

- **What it says (abstract).** A position paper. It defines levels of contamination, argues that contamination inflates measured performance and can lead to wrong conclusions, and calls for detection methods.
- **Relevance.** General motivation for synthetic items.
- **Verification:** https://aclanthology.org/2023.findings-emnlp.722/

---

## Topic 12. Anthropic's prompt-engineering guidance (official documentation)

All pages were fetched on 2026-12-04. The quotes below are verbatim from the fetched pages. The models these pages name, such as Haiku 5.5, Sonnet 5.5 and Opus 5.5, are as listed on the pages on that date.

**`anthropic2026bestpractices`**: *Prompting best practices* (Claude Platform docs).

- **Be clear and direct.** "Claude responds well to clear, explicit instructions. Being specific about the output you want can help enhance results."
- **Give the reason.** "Providing context or motivation behind your instructions, such as explaining to Claude why such behavior is important, can give Claude more information about your goals..." The example contrasts "NEVER use ellipses" with an explained version.
- **Emphatic or aggressive language.** "Claude Opus 4.5 and Claude Opus 4.6 are also more responsive to the system prompt than previous models. If your prompts were designed to reduce undertriggering on tools or skills, these models might now overtrigger. The fix is to soften any aggressive language. Where you might have said 'CRITICAL: You MUST use this tool when...,' you can use more normal prompting such as 'Use this tool when...' instead." This guidance concerns tool triggering, not answer accuracy.
- **Self-check.** "Ask Claude to self-check. Append something like 'Before you finish, verify your answer against [test criteria].' This catches errors reliably, especially for coding and math. Claude Opus 5 is the exception: it verifies its own work well without explicit instruction..."
- **Thinking.** "Prefer general instructions over prescriptive steps. A prompt such as 'think thoroughly' often produces better reasoning than a hand-written step-by-step plan." The page also says that on Claude Opus 5.5 (and several other models) "thinking is always on", and that on Sonnet 5.5 and Haiku 5.5 thinking is on by default.
- **General caveat.** "Treat a technique that names a model as measured on that model. Before you apply it to another model, test it against your own evaluations."
- **Verification:** https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

**`anthropic2026hallucinations`**: *Reduce hallucinations*. It recommends "Allow Claude to say 'I don't know'", direct quotes, citations, best-of-N verification and iterative refinement. It also notes that the techniques "significantly reduce hallucinations, they don't eliminate them entirely." It does not recommend generic exhortations. https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations

**`anthropic2026opus5`**: *Prompting Claude Opus 5*. In the "Self-correction" section: "Claude Opus 5 catches and fixes its own mistakes well without prompting. Avoid instructing re-checks it already performs ('double-check your answer,' 're-verify before responding'); like verification instructions, these compound with the model's own behavior and add cost without improving results." In "Task scope and over-verification", explicit verification instructions "cause over-verification". This is Anthropic's own claim, without published numbers, that a "double-check" instruction does not improve Opus 5 results. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5

**`anthropic2026opus55`**: *Prompting Claude Opus 5.5*.

- Effort is "the main control for how much Claude Opus 5.5 thinks, and because thinking is always on, it's the first setting to adjust".
- In chat products, consider removing system-prompt instructions "that tell Claude to think carefully before answering"; removing one "made replies start sooner, with no clear decline in the quality of the reply."
- Prompts that ask the model to write its reasoning in the response "might be declined with the `reasoning_extraction` refusal category."

This bears on our "Think step by step." condition. The design should log refusals and empty answers separately. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5

**`anthropic2026sonnet55`**: *Prompting Claude Sonnet 5.5*. For reasoning tasks with JSON output, the model "often answers without thinking first, particularly at `low` and `medium` effort". Adding "Think the problem through before you answer." makes it think more often and raises accuracy: at `high` effort it "brings accuracy close to what the model reaches at `xhigh`". It also says that asking the model in the system prompt to think less "doesn't reliably reduce its thinking." This is vendor evidence that a reasoning-style suffix *can* raise accuracy on Sonnet 5.5 when the model would otherwise skip thinking. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5

**`anthropic2026haiku55`**: *Prompting Claude Haiku 5.5*. Effort is the main control for thinking, and "telling the model in the prompt to answer directly didn't stop it from thinking". At `low` and `medium` effort it "sometimes reports a code change as done without running a check", and a verification paragraph improved performance in Anthropic's testing (coding agents with tools). https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5

**Design implication.** Effort level and thinking mode in the Claude Code subagent harness are likely to matter more than suffix wording, as the vendor docs and `jozefiak2026lazyprompt` both suggest. They should be fixed and reported. Vendor guidance about "double-check" and "think" instructions is model-specific. It points to possible model × condition interactions: no benefit for Opus, possible benefit for Sonnet or Haiku when they would otherwise skip thinking.

---

## Synthesis: what prior work predicts for "Make no mistakes."

These are predictions from the literature, not findings of this study. Most of the peer-reviewed evidence comes from non-Claude models and from 2022–2025 model generations. **It may not transfer to 2026 Claude models running as Claude Code subagents with adaptive or always-on thinking.**

1. **Primary contrast ("Make no mistakes." vs. no suffix): expect a small or null average effect.**
   - No rigorous study tests the phrase. The three informal controlled tests all found no detectable effect: `spielerando2026makenomistakes` (+7 pp, CI −26 to +38, Claude Opus 5.5, n=14/arm), `luu2026agentic` (indistinguishable from Default, GPT-5.6, 160 runs/arm) and `eahd2026folklore` (+2.1 pp invented fields, CI −2.2 to +6.6).
   - Rigorous studies of *similar content-free exhortations* also find null average effects with large item-level heterogeneity: `meincke2025psr1`, `meincke2025psr3`, `zhao2026emotions` and `cai2026tone`.
   - **Prediction:** the average effect is near zero, and many items flip in both directions. The paired, item-level design and equivalence testing are the right tools, and an equivalence conclusion is plausible if the study is adequately powered.
2. **Any-suffix (placebo) effects are plausible.** `jehuappiah2026vocab` found that even active controls beat a bare control, while `batorski2026spurious`, `mukherjee2024placebo`, `sclar2024quantifying` and `salinas2024butterfly` show arbitrary tokens move outputs. A difference between "Make no mistakes." and the bare control should therefore be read against "Proceed with the task." before it is attributed to the phrase's meaning. An irrelevant suffix could also slightly *hurt* (`shi2023distracted`, `gema2025inverse`).
3. **Paraphrase and intensity variants.**
   - Politeness ("Please make no mistakes.") is predicted to be indistinguishable from the base phrase, given mixed and small politeness effects (`yin2024respect`, `meincke2025psr1`, `dobariya2025mindyourtone`, `cai2026tone`).
   - Capitals ("MAKE NO MISTAKES!") may shift attention without accuracy gains, and thinking may buffer even that (`dillitzer2026case`). Anthropic's caution about aggressive language concerns tool *overtriggering*, not accuracy, and our subagents are tool-less.
   - Repetition 3x has no direct precedent. Prompt- or question-repetition gains (`leviathan2025repetition`, `xu2024reread`) come from repeating the *question* in non-reasoning mode, so they are not expected to carry over to repeating an exhortation.
   - Singular "Make no mistake." echoes an existing English idiom ("make no mistake (about it)"). The Grokipedia page in §1.3 lists dictionary entries for it, such as Merriam-Webster and Cambridge, but those dictionary pages were not fetched here. No study tests it, and a null difference from the plural is expected.
4. **Emotional variant ("My career depends on this...").** EmotionPrompt and NegativePrompt reported gains on 2023 models. Newer and more rigorous work finds no significant average effect (`meincke2025psr3`, with the near-identical suffix "This is very important to my career!") or small *losses* from emotional rewording (`dokme2026temper`, −2 to −10 pp). **Prediction:** null to slightly negative.
5. **"Be 100% accurate."** Generic accuracy instructions without a mechanism show little effect (`eahd2026folklore`). Specific instructions that change the answer format or allow abstention do change behaviour, sometimes by trading coverage for caution (`lin2022truthfulqa`, `ebrahimzadeh2026needles`, `anthropic2026hallucinations`). **Prediction:** similar to "Make no mistakes." If the model starts abstaining or hedging, scored accuracy could fall slightly.
6. **Verification variant ("Double-check your answer before responding.").** Intrinsic single-call self-correction does not reliably help and can flip correct answers (`huang2024cannot`, `tyen2024cannot`, `kamoi2024survey`). Anthropic says such instructions add cost without improving results on Opus 5 (`anthropic2026opus5`), but recommends self-check instructions for other models, especially for coding and math (`anthropic2026bestpractices`). **Prediction:** null for Opus, and possibly a small benefit for Haiku or Sonnet. That would be a model × condition interaction, but the evidence is weak.
7. **Reasoning variant ("Think step by step.").** Large gains on 2022 non-reasoning models (`kojima2022large`) shrink to marginal for reasoning models (`meincke2025psr2`, `sprague2025cot`, `openai2026reasoning`) and can be negative on some tasks (`liu2024mindyourstep`, `gema2025inverse`). The Anthropic docs suggest a reasoning instruction can still help Sonnet 5.5 when it would otherwise skip thinking at low or medium effort (`anthropic2026sonnet55`). It is expected to do little where thinking is always on (`anthropic2026opus55`). **Prediction:** this is the variant most likely to show a non-zero effect, with the effect, if any, concentrated in the smaller models and in math or symbolic task families.
   - **Caveat:** prompts that ask the model to *write out* its reasoning may trigger `reasoning_extraction` refusals on current models, so refusals must be logged.
8. **Overall.** The literature supports treating "Make no mistakes." as a likely *placebo-equivalent* instruction on average for modern models, but no prior study is adequate to conclude this for 2026 Claude models. Absence of rigorous evidence is the gap this study fills; it is not evidence of absence.

---

## Unresolved and unverified items

These items were not put into `references.bib` as verified.

| Item | What was tried | Status / what is known |
|---|---|---|
| **Holm, S. (1979). "A Simple Sequentially Rejective Multiple Test Procedure." *Scandinavian Journal of Statistics* 6(2):65–70. JSTOR stable 4615733** | WebFetch of https://www.jstor.org/stable/4615733, `/stable/info/4615733`, `/stable/4615733?origin=crossref` and `/citation/ris/4615733`: JSTOR returned only a script-loading error page. Crossref lookup `api.crossref.org/works/10.2307/4615733` returned 404, because the article has no DOI. A Crossref bibliographic query did not return it. A hosted PDF copy (users.ime.usp.br) returned 403. A curl attempt was blocked by the environment's permission policy. | The fields shown are from WebSearch snippets only (title, author, journal, volume 6, issue 2, pages 65–70, JSTOR 4615733) and were **not** confirmed on a fetched primary page. **Not in bib.** The authors should confirm on JSTOR by hand before citing. |
| Venue claims for arXiv-only papers (ICLR, ICML, COLM, ECCV, TMLR, IJCAI, AMCIS, SIGIR-AP, EMNLP, Findings of ACL, NeurIPS D&B) | Taken from the arXiv "Comments" or "Journal-ref" field on the fetched abs page. | The proceedings pages were not fetched separately. The entries are in the bib with a comment saying where the venue came from. Confirm before camera-ready. |
| APE 19/24 vs 21/24 tasks | The arXiv v2 abstract says 19/24. Search snippets of the ICLR and NeurIPS pages said 21/24, but the fetched ICLR page summary did not show the number. | Cite 19/24 (arXiv v2) or check the OpenReview PDF. |
| Leviathan et al. (2025): "neutral to slightly positive with reasoning" | In WebSearch snippets only. The fetched arXiv abstract summary did not include it. | Do not cite this claim until it is checked in the paper body. |
| Wharton CoT report web page (gail.wharton.upenn.edu), with numbers such as "+3% for o3-mini" | Seen only as quoted in the Lademann blog. Not fetched. | Use `meincke2025psr2` (arXiv) instead. The numbers are not verified. |
| "Prompting Science Report 2" quantitative results | Only the abstract was fetched, and it has no numbers. | Use qualitative claims only. |
| Madaan et al. (2024), *Quantifying Variance in Evaluation Benchmarks* (arXiv:2406.10229) | WebSearch only. | Not fetched; not cited. |
| Tony et al., secure-code prompting (arXiv:2407.07064) | Cited secondhand on the Grokipedia page. | Not fetched; not cited. |
| Coverage of Marc Andreessen's 2026 "never hallucinate" prompt (Futurism, Techloy and others) | WebSearch snippets only. | Not fetched; context only. |
| jakemcmahon.github.io "Why Teams Add 'Make No Mistakes'..." | WebFetch returned 404. | Not cited. |
| claudefolio.com "why people tell ai to make no mistakes" | WebSearch only. | Not fetched; not cited. |
| Reddit, X and other social posts listed on the Grokipedia page | Not fetched. | Not cited. Possible informal experiments there were not examined. |
| Mukherjee et al. (2024) and Liu et al. (2024) venues | The arXiv pages show no venue. | Cited as arXiv preprints. |

---

## Verification log

The fields checked are T = title, A = full author list (or the organisation for web pages), Y = year or date, V = venue, journal or publisher, I = identifier (arXiv ID, DOI, pages, volume, issue, or URL), and F = the finding summarised (abstract or body).

| Key | URL fetched | Fields confirmed | Status |
|---|---|---|---|
| ebrahimzadeh2026needles | https://arxiv.org/abs/2601.02023 ; https://arxiv.org/html/2601.02023v2 | T A Y V(arXiv comments) I F | verified |
| spielerando2026makenomistakes | https://spielerando.com/en/cookbook/make-no-mistakes-prompt | T A(org) Y I F | verified (grey lit) |
| luu2026agentic | https://danluu.com/agentic-testing/ | T A Y(text) I F | verified (grey lit; no page date) |
| eahd2026folklore | https://earnanhonestdollar.com/bench/folklore | T A(org) Y(run dates) I F | verified (grey lit; no author or date) |
| jozefiak2026lazyprompt | https://thoughts.jock.pl/p/make-no-mistakes-one-lazy-prompt-2026 | T A Y I F | verified (grey lit) |
| bsharat2023principled | https://arxiv.org/abs/2312.16171 ; https://arxiv.org/html/2312.16171v2 | T A Y I F | verified |
| lin2022truthfulqa | https://aclanthology.org/2022.acl-long.229/ ; https://aclanthology.org/2022.acl-long.229.bib ; https://ar5iv.labs.arxiv.org/html/2109.07958 | T A Y V I F | verified |
| sclar2024quantifying | https://arxiv.org/abs/2310.11324 | T A Y V(arXiv comments) I F | verified |
| mizrahi2024state | https://aclanthology.org/2024.tacl-1.52.bib ; https://arxiv.org/abs/2401.00595 | T A Y V I F | verified |
| salinas2024butterfly | https://aclanthology.org/2024.findings-acl.275.bib ; https://arxiv.org/abs/2401.03729 | T A Y V I F | verified |
| shi2023distracted | https://arxiv.org/abs/2302.00093 | T A Y V(arXiv comments) I F | verified |
| batorski2026spurious | https://arxiv.org/abs/2605.29678 | T A Y I F | verified |
| dillitzer2026case | https://arxiv.org/abs/2608.03711 | T A Y V(arXiv comments) I F | verified |
| li2023emotionprompt | https://arxiv.org/abs/2307.11760 | T A Y I F | verified |
| wang2024negativeprompt | https://arxiv.org/abs/2405.02814 | T A Y V(arXiv comments) I F | verified |
| meincke2025psr1 | https://arxiv.org/abs/2503.04818 ; https://arxiv.org/pdf/2503.04818 | T A Y I F | verified |
| meincke2025psr3 | https://arxiv.org/abs/2508.00614 ; https://arxiv.org/pdf/2508.00614 | T A Y I F | verified |
| dokme2026temper | https://arxiv.org/abs/2604.07801 | T A Y V(arXiv comments) I F | verified |
| zhao2026emotions | https://arxiv.org/abs/2604.02236 | T A Y I F | verified |
| yang2024opro | https://arxiv.org/abs/2309.03409 ; https://arxiv.org/html/2309.03409v3 | T A Y V(arXiv comments) I F | verified |
| battle2024eccentric | https://arxiv.org/abs/2402.10949 | T A Y I F | verified |
| zhou2023ape | https://arxiv.org/abs/2211.01910 ; https://iclr.cc/virtual/2023/poster/10850 | T A Y V I F | verified |
| mukherjee2024placebo | https://arxiv.org/abs/2406.11661 | T A Y I F | verified |
| jehuappiah2026vocab | https://arxiv.org/abs/2604.02699 | T A Y I F | verified |
| huang2024cannot | https://arxiv.org/abs/2310.01798 | T A Y V(arXiv comments) I F | verified |
| madaan2023selfrefine | https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html ; https://arxiv.org/abs/2303.17651 | T A Y V I(DOI) F | verified |
| weng2023selfverification | https://aclanthology.org/2023.findings-emnlp.167.bib ; https://arxiv.org/abs/2212.09561 | T A Y V I F | verified |
| dhuliawala2024cove | https://aclanthology.org/2024.findings-acl.212.bib ; https://arxiv.org/abs/2309.11495 | T A Y V I F | verified |
| tyen2024cannot | https://arxiv.org/abs/2311.08516 | T A Y V(arXiv comments) I F | verified |
| kamoi2024survey | https://arxiv.org/abs/2406.01297 | T A Y V(journal-ref) I F | verified |
| leviathan2025repetition | https://arxiv.org/abs/2512.14982 | T A Y I F | verified |
| xu2024reread | https://arxiv.org/abs/2309.06275 | T A Y V(arXiv comments) I F | verified |
| yin2024respect | https://aclanthology.org/2024.sicon-1.2.bib ; https://arxiv.org/abs/2402.14531 | T A Y V I F | verified |
| dobariya2025mindyourtone | https://arxiv.org/abs/2510.04950 | T A Y I F | verified |
| dobariya2026tone | https://arxiv.org/abs/2605.29027 | T A Y V(arXiv comments) I F | verified |
| cai2026tone | https://arxiv.org/abs/2512.12812 | T A Y V(journal-ref) I F | verified |
| wei2022chain | https://proceedings.neurips.cc/paper/2022/hash/9d5609613524ecf4f15af0f7b31abca4-Abstract-Conference.html ; https://arxiv.org/abs/2201.11903 | T A Y V I(DOI) F | verified |
| kojima2022large | https://proceedings.neurips.cc/paper/2022/hash/8bb0d291acd4acf06ef112099c16f326-Abstract-Conference.html ; https://arxiv.org/abs/2205.11916 | T A Y V I(DOI) F | verified |
| meincke2025psr2 | https://arxiv.org/abs/2506.07142 | T A Y I F | verified |
| sprague2025cot | https://arxiv.org/abs/2409.12183 | T A Y V(arXiv comments) I F | verified |
| liu2024mindyourstep | https://arxiv.org/abs/2410.21333 | T A Y I F | verified |
| gema2025inverse | https://arxiv.org/abs/2507.14417 | T A Y V(arXiv comments) I F | verified |
| openai2026reasoning | https://developers.openai.com/api/docs/guides/reasoning-best-practices | T A(org) I F | verified (vendor doc) |
| miller2024errorbars | https://arxiv.org/abs/2411.00640 ; https://arxiv.org/html/2411.00640v1 | T A Y I F | verified |
| dror2018hitchhiker | https://aclanthology.org/P18-1128.bib ; https://aclanthology.org/P18-1128/ | T A Y V I F | verified |
| card2020little | https://aclanthology.org/2020.emnlp-main.745.bib ; https://aclanthology.org/2020.emnlp-main.745/ | T A Y V I F | verified |
| bowyer2025clt | https://proceedings.mlr.press/v267/bowyer25a.html | T A Y V I F | verified |
| wang2025noises | https://arxiv.org/abs/2512.21326 | T A Y I F | verified |
| mcnemar1947note | https://www.cambridge.org/core/product/identifier/S0033312300045178/type/journal_article (via doi.org redirect) | T A Y V I | verified |
| fagerland2013mcnemar | https://pmc.ncbi.nlm.nih.gov/articles/PMC3716987/ ; https://api.crossref.org/works/10.1186/1471-2288-13-91 | T A Y V I F | verified |
| benjamini1995fdr | https://academic.oup.com/jrsssb/article/57/1/289/7035855 ; https://api.crossref.org/works/10.1111/j.2517-6161.1995.tb02031.x | T A Y V I | verified |
| schuirmann1987tost | https://api.crossref.org/works/10.1007/BF01068419 (Springer landing page redirected to an authentication wall) | T A Y V I | verified (Crossref DOI record) |
| lakens2017equivalence | https://api.crossref.org/works/10.1177/1948550617697177 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/ (SAGE page returned 403) | T A Y V I F | verified |
| efron1979bootstrap | https://api.crossref.org/works/10.1214/aos/1176344552 (Project Euclid page returned empty content) | T A Y V I | verified (Crossref DOI record) |
| liang1986gee | https://academic.oup.com/biomet/article-lookup/doi/10.1093/biomet/73.1.13 | T A Y V I | verified |
| cameron2015cluster | https://jhr.uwpress.org/lookup/doi/10.3368/jhr.50.2.317 ; https://api.crossref.org/works/10.3368/jhr.50.2.317 | T A Y V I F | verified |
| wilson1927probable | https://api.crossref.org/works/10.1080/01621459.1927.10502953 | T A Y V I | verified (Crossref DOI record) |
| he2025hide | https://arxiv.org/abs/2510.06658 | T A Y V(arXiv comments) I F | verified |
| sneiderman2026topk | https://icml.cc/virtual/2026/79993 | T A Y V I(OpenReview id) F | verified |
| mirzadeh2025gsmsymbolic | https://arxiv.org/abs/2410.05229 | T A Y V(arXiv comments) I F | verified |
| zhu2024dyval | https://arxiv.org/abs/2309.17167 | T A Y V(arXiv comments) I F | verified |
| zhang2024gsm1k | https://arxiv.org/abs/2405.00332 | T A Y V(arXiv comments) I F | verified |
| sainz2023trouble | https://aclanthology.org/2023.findings-emnlp.722/ ; https://aclanthology.org/2023.findings-emnlp.722.bib | T A Y V I F | verified |
| anthropic2026bestpractices | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices | T A(org) I F(verbatim quotes) | verified (vendor doc) |
| anthropic2026hallucinations | https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations | T A(org) I F | verified (vendor doc) |
| anthropic2026opus5 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5 | T A(org) I F | verified (vendor doc) |
| anthropic2026opus55 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5 | T A(org) I F | verified (vendor doc) |
| anthropic2026sonnet55 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5 | T A(org) I F | verified (vendor doc) |
| anthropic2026haiku55 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5 | T A(org) I F | verified (vendor doc) |
| (not in bib) Lademann blog | https://blog.andrelademann.de/posts/make-no-mistakes-magic-prompt-phrases/ ; daily.dev mirror | T A Y F | fetched (grey lit, cited in text only) |
| (not in bib) 4gravitons essay | https://4gravitons.com/2026/05/15/make-no-mistakes/ | T A(pseudonym) Y F | fetched (grey lit, cited in text only) |
| (not in bib) RWTS, Kotaku, pashov gist, DEV posts, Monad, Corbitt, CMNM, Grokipedia, HN item 43486830 | URLs given in §1.3 | T A Y F | fetched (grey lit, cited in text only) |
| Holm 1979 | JSTOR (blocked), Crossref (404 / no match), PDF mirror (403) | none confirmed on a primary page | **unresolved** |

---

## Orchestrator spot-check (2026-12-04, after the review agent handed back)

The review was produced by a separate subagent. As an independent check, the orchestrator re-fetched a sample of six sources and compared them with the bib entries and the claims in this review. All six matched:

| Key | Source re-fetched | Checked | Result |
|---|---|---|---|
| ebrahimzadeh2026needles | arxiv.org/abs/2601.02023 | title, authors, year, FAGEN@ICML 2026 comment, "Don't Make It Up" prompt, Safety Tax | match |
| spielerando2026makenomistakes | spielerando.com cookbook page | Claude Opus 5.5 via Claude Code without tools; 14 runs per condition; 36% → 43%; +7 pp, range −26 to +38 | match |
| luu2026agentic | danluu.com/agentic-testing/ | Codex with GPT-5.6; about 80 runs per condition per effort level; "Make no mistakes" not meaningfully different from Default | match |
| meincke2025psr1 | arxiv.org/abs/2503.04818 | title, four authors, year | match |
| mukherjee2024placebo | arxiv.org/abs/2406.11661 | title, six authors, year | match |
| jehuappiah2026vocab | arxiv.org/abs/2604.02699 | title, sole author, year | match |

**Holm (1979)**, which the review left unresolved, was added to `paper/references.bib` as `holm1979simple`. Its details come from the Wikipedia reference list (JSTOR 4615733, MR 0538597) and agree with the standard citation. JSTOR itself was not reachable, so this is secondary verification only.
