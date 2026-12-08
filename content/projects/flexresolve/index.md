+++
title = "FlexResolve — AI Support and Code Maintenance for FlexCity"
description = "Live in 84 municipalities, FlexResolve routes support tickets, drafts cited answers with a fine-tuned local model and hands bugs to a sandboxed coding agent; re-routing fell from 24% to 7%."
date = 2026-10-15
updated = 2026-12-08
weight = 1
aliases = ["/projects/mdsai/"]

[extra]
short_title = "FlexResolve"
card_description = "Ticket routing, cited answers from a local fine-tuned model, and a sandboxed coding agent, live in 84 municipalities."
status = "Deployed · Active R&D"
role = "Senior ML Engineer · R&D Lead"
showcase = true
stack = ["Python", "Polars", "EmbeddingGemma", "Sentence Transformers", "UMAP + HDBSCAN", "BERTopic", "LightGBM / XGBoost", "scikit-learn", "Gemma 3 12B (QLoRA)", "vLLM (FP8)", "Claude, GPT and Gemini coding agents", "Docker", "CI/CD", "Azure", "Microsoft Teams"]
metrics = [
  { value = "24% → 7%", label = "tickets re-routed after first assignment" },
  { value = "86.4%", label = "Recall@1 on 1,236 real questions" },
  { value = "76%", label = "expert preference over larger models" },
]
screenshot = "images/projects/flexresolve-card.png"
screenshot_alt = "FlexResolve cover: 24% → 7% tickets re-routed after their first assignment, over coloured ticket clusters and a cited draft card."
+++

FlexResolve (formerly MdsAI) is [Universal Software](https://www.uni-yaz.com)'s
AI support and code-maintenance platform for
[FlexCity](https://www.uni-yaz.com/flexcity), the city-management platform
used by 84 municipalities. It routes each ticket to its owner, answers usage
questions from verified past cases on Universal's own servers, and sends bugs
to a sandboxed coding agent. I architected it end to end and led the rollout
team.

## What I did

- Filtered 29,118 tickets to 15,404 training-grade cases by having experts
  judge 79 clusters instead of reading every ticket.
- Redesigned the routing labels with experts, 281 categories to 47 groups,
  lifting macro-F1 from 0.14 to 0.89.
- Benchmarked retrieval on 1,236 real questions: hybrid n-gram plus
  EmbeddingGemma search reached 86.4% Recall@1, against 52.4% for MiniLM.
- Fine-tuned Gemma 3 12B with QLoRA; in blind review, experts preferred its
  drafts 76% of the time over as-is 27B and 32B models.
- Put personal-data masking in the coding agent's harness, so no unmasked
  personal data reaches Claude, GPT or Gemini; engineers review every pull
  request.

{{ pipeline(src="pipeline.toml") }}

{{ fig(name="flexresolve-gate", caption="Measured at 0.50, 0.60 and 0.70 only, on 1,236 answerable and 400 unanswerable questions. The 0.85 auto-resolve rule was set, not swept.") }}

## Results and limits

- Live in all 84 municipalities since March 2026; tickets re-routed after
  first assignment fell from 24% to 7%.
- Experts send 73% of reviewed drafts with light or no edits; median first
  written reply fell from 15.5 h to 2.4 h.
- Before/after, not controlled: over the same period the desk moved off
  Redmine, the labels were redesigned and monthly volume tripled.
- Not yet measured: the coding agent's pull-request approval rates and how
  often an auto-resolved answer was wrong.

<details class="writeup">
<summary>Full write-up<small>Data, routing, retrieval, drafting, the coding agent and every number behind the results</small></summary>

## How it works and my role

FlexResolve routes each new ticket to the engineer who owns it and splits it
by intent:

- **Usage and configuration questions** are answered on Universal's own
  servers. A near-identical match to a verified solution closes the ticket;
  a weaker match becomes a cited draft for a support expert; a question with
  no precedent gets an expert briefing instead of a guess.
- **Bugs and small UI or report changes** go to a coding agent that works in
  a sandbox and opens a pull request. The assigned engineer approves it,
  asks for revisions, or takes the ticket over.

I led its rollout team of ML engineers, software engineers and support
experts, working with FlexCity's backend team. I built the corpus pipeline,
the retrieval benchmark, the fine-tuning setup, the evaluation gates and the
agent architecture myself.

## Eight decisions

| Decision                         | Instead of                      | Evidence                                    |
| :------------------------------- | :------------------------------ | :------------------------------------------ |
| Experts review 79 clusters       | Reading 29K tickets one by one  | 15,404 clean cases                          |
| Redesign the labels, 281 → 47    | Modelling 281 labels harder     | 0.14 → 0.89 macro-F1                        |
| Pick retrieval by benchmark      | A general dense model (MiniLM)  | 86.4% vs 52.4% Recall@1                     |
| Hold back below a 0.60 bar       | Always drafting                 | 91% held back, 94% still drafted            |
| Fine-tune a 12B model            | Gemma 3 27B or Qwen3 32B as-is  | 76% preferred, 12 GB                        |
| Downweight old releases          | Trusting every solved case      | Light edits recovered, 44% → 61%            |
| Mask personal data in the harness | Trusting each provider's policy | Masked before any external model call      |
| The agent proposes, people merge | Letting the agent ship fixes    | Every pull request reviewed in Teams        |

## The data

Four years of process logs (2022–2025) folded into one record per ticket with a
Polars pipeline that keeps error codes and module names intact.

| Corpus measure (2022–2025)         |   Value |
| :--------------------------------- | ------: |
| Raw process-log rows               | 132,497 |
| Unique tickets                     |  29,118 |
| Closed with a written solution     |  27,188 |
| Training-grade after expert review |  15,404 |

Of the 28,369 tickets closed with a known resolution time, the median took
about seven days.

Test records, thank-you replies and template answers would pollute retrieval,
so I clustered ticket text (EmbeddingGemma, UMAP, HDBSCAN) and support experts
and I judged 79 groups instead of 29,000 tickets. A separate BERTopic analysis
found 15 of 91 topics behind 21% of tickets.

## Routing

Each ticket is assigned from its intent, how similar tickets were resolved,
and which engineer owns the municipality and module, instead of someone
picking an assignee by hand. The same step decides which path it takes:
usage and configuration questions to retrieval, bugs and change requests to
the coding agent.

The embedding model was chosen on 4,500 labelled tickets, averaged over three
classifiers:

| Model                                                                                                   | Memory (FP32) | Encode time | Mean F1 |
| :------------------------------------------------------------------------------------------------------ | ------------: | ----------: | ------: |
| [Turkish BERT NLI-STSb](https://huggingface.co/emrecan/bert-base-turkish-cased-mean-nli-stsb-tr)        |      ~420 MB |         8 s |                 0.892 |
| [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)                                |   2,274 MB |        45 s |                 0.892 |
| **[EmbeddingGemma-300M](https://huggingface.co/google/embeddinggemma-300m)**                            | **1,156 MB** |    **16 s** |             **0.914** |
| [Multilingual E5-Large](https://huggingface.co/intfloat/multilingual-e5-large)                          |   2,136 MB |        24 s |                 0.937 |

EmbeddingGemma was within 2.3 points of E5-Large at about half the memory.
The bigger gain came from the labels: 281 categories, many near-duplicates,
gave 0.14 macro-F1; the 47 groups experts redesigned give 0.89 macro-F1 and
93% accuracy. Different tasks, so this argues for the taxonomy, not a better
model. A calibrated decision model, Laya, is being tested against the
classifier.

## Retrieval

The benchmark uses 1,236 questions as users wrote them, each hidden with its
solving ticket among 2,000 distractors, scoped to the user's product. The
question's own ticket and near-duplicates of its answer were kept out.

| Method (raw questions)                 | Recall@1 (scoped) | Recall@5 (scoped) |
| :------------------------------------- | ----------------: | ----------------: |
| **Hybrid (n-gram + EmbeddingGemma)**   |         **86.4%** |         **98.9%** |
| Dense (EmbeddingGemma)                 |             84.2% |             97.6% |
| Character n-gram                       |             73.5% |             86.2% |
| Dense ([MiniLM](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2)) |             52.4% |             79.8% |

Raw Turkish tickets are full of error codes, suffixes and misspellings.
N-grams catch those, EmbeddingGemma (the routing model) catches
paraphrases, and together they beat either alone. Most of the gap to MiniLM
is the embedding model, though: n-grams add 2.2 points on top of dense search.

### Three outcomes

How close the best match is decides what happens next:

- **Above 0.85 similarity to a verified solution:** the ticket is answered
  with that solution and closed.
- **Between 0.60 and 0.85:** the model drafts a cited answer and a support
  expert approves, edits or rejects it.
- **Below 0.60:** no draft. The expert gets a briefing from docs, code and
  past tickets instead.

Both bars are similarity rules, not calibrated probabilities. The lower one
was set on 400 more questions whose solving ticket and near-duplicates were
removed, so the closest cases looked related but were wrong. It sits where a
wrong draft happens on fewer than 1 in 10 of them. Measured at three bars
only, on the 1,236 answerable and 400 unanswerable questions: **0.50** drafts
98% and holds back 72%; **0.60** drafts 94% and holds back 91%; **0.70**
drafts 85% and holds back 97%. Nothing between them was measured, and the
0.85 rule was set, not swept.

In January–June 2026, 68% of new tickets got a cited draft; many live tickets
are new problems.

## Drafting

Names, Turkish ID numbers, phone numbers and IBANs were masked (rules plus a
NER model) before fine-tuning Gemma 3 12B with QLoRA on 12,000
ticket–solution pairs. In 1,000 records checked by hand, every ID number, IBAN
and phone number was masked, and about 95% of names. The whole question path
runs on Universal's servers; it passed KVKK review. Experts compared drafts
blind on 1,200 held-out tickets, same retrieved cases, all models in FP8:

|                              | Gemma 3 12B, fine-tuned | Gemma 3 27B, as-is | Qwen3 32B, as-is |
| :--------------------------- | ----------------------: | -----------------: | ---------------: |
| Preferred by experts         |                 **76%** |                14% |              10% |
| Fully supported by citations |                 **96%** |                81% |              72% |
| Latency (median)             |                 **5 s** |               27 s |             30 s |
| GPU memory (FP8)             |               **12 GB** |              27 GB |            32 GB |

Its drafts run 100–200 tokens; the as-is models wrote two to three times as
much, which, with their size, accounts for the latency gap. It runs with vLLM
on one L40S, up to 40 drafts in parallel, with no per-call API cost.

## Coding agent

Many tickets are not questions: a server error on a form, a dropdown missing
values, a municipality's branding colours, a parameter to add to a report.
These go to a coding agent that diagnoses the problem, works through the
FlexCity codebase and opens a pull request.

- **Provider-agnostic.** The agent runs on Claude, GPT or Gemini models.
- **Sandboxed.** It works in isolated Docker sandboxes, and CI lint and test
  checks run before every iteration.
- **Masked first.** A masking layer in the agent harness redacts names,
  Turkish ID numbers, IBANs, phone numbers and internal project details
  before any call to an external model: checksum-validated rules for
  structured identifiers, zero-shot NER for names. No unmasked personal data
  leaves Universal's servers.
- **Reviewed in Teams.** The routed engineer gets the ticket summary and the
  proposed pull request in Microsoft Teams and chooses: **Approve** merges it
  and closes the ticket with a summary, **Request revisions** sends the agent
  back with feedback, **Reject** hands the ticket to the engineer.

The agent never merges its own work; every change it proposes is reviewed
before it reaches a municipality.

{{ fig(name="flexresolve-masking", caption="An invented ticket: the ID is a test number, and the IBAN, phone and project code are dummies. Look at what survives masking: the neighbourhood, the form and the dropdown, which are what the agent needs to find the bug.") }}

## Keeping it current

Every expert decision is logged with the draft and its sources, and approved
answers join the index as new cases: it grew from 15,404 cases to 18,900 by
October 2026. Tickets answered with FlexResolve's help are marked and kept
out of fine-tuning and evaluation data, so no model is trained or graded on
its own drafts. Each month the rejected drafts become the next regression set,
and a new model ships only if it beats the current one. Cases carry their
product version, and those more than two releases old are downweighted; a
rejection for an outdated source retires the case (140 in the first half of
2026).

That rule came from a failure: early drafts cited menu paths a release had
moved. Experts caught every one, but trust dropped: for two weeks the
light-edit rate fell from 61% to 44%, until version tagging brought it back.

## After rollout

- **Rollout:** 14 municipalities in late September 2025, then 10–15 more each
  month once the monthly evaluation showed it was on track, until all 84 were
  live in March 2026. It runs on Azure, Docker and CI/CD, with model serving
  on Universal's own GPUs.
- **Routing:** tickets re-routed after their first assignment fell from 24%
  to 7%.
- **Drafts:** 73% of expert-reviewed drafts are sent with light or no edits
  (under 15% of characters changed).
- **First reply:** median 15.5 h (23,132 tickets with a written reply, January
  2022 – July 2025) → 2.4 h (9,800 such tickets, January–June 2026), while
  monthly volume tripled.
- **Caveat:** before/after, not controlled. Over the same period the desk
  moved off Redmine, the routing labels were redesigned, and volume changed;
  some municipalities were not yet live in January–March 2026.

| State                 | Capability                                                                                                       |
| :-------------------- | :--------------------------------------------------------------------------------------------------------------- |
| **Deployed**          | Intent and ownership routing, hybrid retrieval, auto-resolution of verified matches, cited drafts from the fine-tuned 12B, expert briefings, the sandboxed coding agent with harness-level masking and Teams review |
| **Measured research** | Corpus filtering, embedding benchmark, taxonomy redesign, retrieval and abstention benchmark, blind draft comparison |
| **In development**    | Calibrated decision models (Laya, in testing)                                                                    |
| **Not yet measured**  | Pull-request approval, revision and rejection rates; how often an auto-resolved answer was wrong                 |

## What I took from it

- **The knowledge base is the product.** Most of the work was deciding which
  solved cases deserve retrieval, and keeping them current.
- **Benchmark before you choose.** A general dense model finished 34 points
  behind the hybrid on real tickets; the embedding model, not the n-grams,
  made 32 of them.
- **A smaller model you fine-tune can beat bigger ones used as-is.** On our
  tickets, a fine-tuned 12B beat 27B and 32B models with no tuning.
- **Put the privacy boundary where the model can't move it.** Masking in the
  harness covers every provider and every prompt the agent writes.

</details>
