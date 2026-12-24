+++
title = "CV"
description = "My experience as a machine learning engineer and R&D lead, along with my skills and education."

[extra]
subtitle = "I'm an ML engineer and R&D lead. I architect AI products end to end, and lead the people who build them."
updated = "December 2026"
+++

## Profile

I'm a machine learning engineer and R&D lead. I build production ML and LLM systems: retrieval, fine-tuned local models and coding agents with human review, along with computer vision, forecasting and recommendations. My work runs from preparing data and comparing models to serving them, with attention to how people will review and rely on the results.

## Experience

### Universal Software (Universal Yazılım)

<p class="cv-meta">Istanbul-based · Remote · Software for local government</p>

#### Senior ML Engineer · R&D Lead <span class="when">Jan 2024 – Present</span>

- I architected [FlexResolve](/projects/flexresolve/), the AI support and code-maintenance platform for FlexCity, live across its 84 municipalities on Azure, Docker and on-premises GPUs. Its provider-agnostic coding agent (Claude, GPT, Gemini) diagnoses bug and UI tickets and opens pull requests from Docker sandboxes gated by CI lint and test checks.
- I built the agent's local PII masking (deterministic rules and zero-shot NER), which redacts Turkish national IDs, names and internal fields before any external model call. Proposed fixes go to the assigned engineer in Microsoft Teams to approve, send back for revisions, or reject.
- I built intent- and metadata-aware ticket routing (re-routing after the first assignment fell from 24% to 7%) and an on-premises hybrid retrieval engine (character n-grams and EmbeddingGemma) that keeps routine support local with no per-call API cost. Offline, it reached 86.4% Recall@1 on 1,236 real questions among 2,000 distractors, and its confidence gate held back on 91% of unanswerable questions while drafting 94% of answerable ones. On the live desk, verified matches resolve automatically and 73% of expert-reviewed drafts go out with light or no edits.
- I fine-tuned Gemma 3 12B with QLoRA on 12,000 masked ticket–solution pairs and serve it in FP8 with vLLM on one L40S (5 s median latency). In 1,200 blind three-way comparisons, experts preferred it 76% of the time over untuned Gemma 3 27B and Qwen3 32B, at under half their memory. A new model ships only if it beats the current one on the month's rejected drafts.
- I lead the AI side of [FloodGuard](/projects/floodguard/), Via-Su's flood early-warning platform (TÜBİTAK 1832): seq2seq river-discharge forecasts running in three warning systems, including the Ministry of Agriculture and Forestry's TATUS. On [MetaTwin](/projects/metatwin/), I lead the ReMap partner team; its street-imagery, LiDAR and OCR pipeline is live on the Samsun municipal pilot.
- I built and deployed an [electricity demand forecasting app](/projects/electricity-forecasting/) end to end, from an EPİAŞ Transparency Platform data pipeline to zero-shot TimesFM point forecasts; it runs on Universal's own machines. Over 1,824 backtest hours at 24 hours TimesFM beat naive baselines (3.47% vs 5.72% MAPE) but not the official day-ahead plan (3.13%).
- I lead Universal's 5-person R&D Division and mentor its engineers; two were promoted to senior. I wrote the technical work packages behind three funded national R&D grants (TÜBİTAK).

#### AI/ML Engineer → Senior AI/ML Engineer (Jan 2023) <span class="when">Apr 2021 – Dec 2023</span>

- I automated field-photo screening for Enerjisa, Türkiye's largest power distributor: YOLOv8 and OpenCV screened 1.2M photos at over 1,000 images a minute on one GPU, and manual annotation effort fell by an estimated 60%.
- I developed text classifiers to route citizen complaints to the right municipal teams.
- I built predictive-maintenance classifiers on Enerjisa telemetry, flagging 78% of failures at least 5 days ahead at 2 false alarms per asset per month.
- I built 7-day LSTM water-demand forecasting for İSKİ (Istanbul), with 4.1% MAPE against 6.3% for its prior method, and forecasting pipelines for industrial gas and electricity consumption.

### OxyAI

<p class="cv-meta">Remote, Türkiye</p>

#### AI/ML Engineer (Part-time Contract) <span class="when">May 2021 – Jan 2023</span>

I built recommendation systems for Collectors, an online art gallery (click-through 14% above the prior popularity list), and Dinlebi, an audiobook app with 120K users. The work combined text and image features, matrix factorization and onboarding for new users. Both systems remained in production for more than three years.

## Consulting

### Independent ML Consultant

<p class="cv-meta">2020 – Present · Part-time, project-based · Remote, Türkiye</p>

I start with the decision a model needs to support: what the target means, what data will be available when a prediction is made, and whether that data is useful. I then compare approaches and deliver the results as reports, apps or APIs.

- **Inveon (2022 – Sep 2026):** I built semantic product search across 12 stores (zero-result searches fell 35% after rollout), a production classifier that categorizes 20K products a month, and APIs for predicting order cancellations and returns.
- **Moka (part-time advisory, since 2023):** I build and deploy services for merchant-churn scoring, price quoting and revenue forecasting, using FastAPI, Docker and Azure. They handle 40K calls a month, and quotes take minutes instead of 2 days.
- **MLStudio (my own tool):** I built a desktop forecasting workbench used across 30+ organizations, cutting the time to a first validated model from 10 working days to 2. I later rewrote it in Streamlit and PyTorch with time-aware validation and versioned model bundles.

{{ engagements() }}

## Skills

- **Language models and agents:** coding and tool-calling agents, Model Context Protocol, retrieval-augmented generation, hybrid retrieval, embeddings, retrieval evaluation, LoRA/QLoRA fine-tuning, vLLM serving (FP8), PII redaction, LLM evaluation and human review workflows
- **Machine learning:** PyTorch, scikit-learn, XGBoost/LightGBM, sentence-transformers, UMAP/HDBSCAN, computer vision (YOLO, SAM, DINOv2, OpenCV, OCR, LiDAR), recommendation systems and time-series forecasting
- **Engineering:** Python, Rust, SQL, PostgreSQL/pgvector, Polars, FastAPI, Docker (including agent sandboxes), Azure, on-premises GPU serving, CI/CD, MLflow, Weights & Biases, Git and Nix
- **Languages:** Turkish (native), English (C1; IELTS 7.5)

## Education

### Çukurova University

<p class="cv-meta">Adana, Türkiye</p>

#### MSc in Computer Engineering <span class="when">Aug 2023 – Nov 2026</span>

My thesis, [Fishometry](/projects/fishometry/), estimates fish length from a single photo and the recorded species, without measured depth or camera calibration. On 348 held-out angler photos, the best pipeline reaches 5.53 cm MAE, 36.9% below a species-mean baseline.

#### BSc in Computer Engineering (English-medium) <span class="when">Sep 2016 – Aug 2021</span>

## Publications

Eight peer-reviewed papers (IEEE SIU, ISAS, ISMSIT; IJMCE journal), three as first author. The full list is on [ORCID](https://orcid.org/0000-0002-6866-1644).

- *Road Marking and Road Damage Detection from Panoramic Images: A Case Study of Samsun.* IEEE ISAS 2026, corresponding author ([MetaTwin](/projects/metatwin/)).
- *Prediction of Climate Change-Induced Floods Using Machine Learning Techniques.* IEEE SIU 2026, first author. [doi:10.1109/SIU71813.2026.11636545](https://doi.org/10.1109/SIU71813.2026.11636545)
- *Staff Churn and Lifetime Prediction Using Machine Learning.* IJMCE 2025, first author. [doi:10.2478/ijmce-2025-0024](https://doi.org/10.2478/ijmce-2025-0024)
- *Fault Prediction in Energy Systems: Telemetric Data and Machine Learning Approaches.* IEEE ISAS 2025, first author. [doi:10.1109/ISAS66241.2025.11101925](https://doi.org/10.1109/ISAS66241.2025.11101925)
