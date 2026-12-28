# RadiNet-ASTE: A Leakage-Free Dataset, Auditable Annotation Protocol, and Cross-Paradigm Benchmark for Location-Anchored Urban Flood Impact Extraction in Vietnamese

> **Draft Status:** Internal Reviewer Draft (v0.9 — *RadiNet v2.0 Clean*)  
> **Target Venues:** CORE Rank B Resource / Evaluation / Applied NLP Conferences (e.g., LREC, AACL-IJCNLP, PACLIC, NLDB, PRICAI, WISE)  
> **Note for Reviewer:** All dataset statistics, 4-round IAA metrics, Expert QC rates, and main benchmark numbers (`seed=42`, including `mT5-base AllSyn`) are **finalized from frozen artifacts**. Pending Stage-2 experiments (multi-seed `mean ± std` with Paired Bootstrap, `E1–E6` error breakdown, `M0–M6` augmentation, `H1–H6` Human vs. LLM ablation, and English SemEval sanity check) are explicitly marked `[Pending]`.

---

## Abstract

Real-time urban flood monitoring in rapidly growing megacities such as Ho Chi Minh City (HCMC) relies heavily on citizen reports from social media and local news, where physical water-level sensors remain sparse. Extracting actionable flood intelligence from noisy Vietnamese text requires identifying **location-anchored aspect–opinion–sentiment triplets** `(Location, Flood-Impact Opinion, Polarity)` while rejecting off-topic or non-flood posts. Existing Aspect Sentiment Triplet Extraction (ASTE) resources focus predominantly on English product/restaurant reviews with short single-word opinions, leaving low-resource crisis domains underexplored.

In this paper, we present **RadiNet v2.0 Clean**, the first large-scale, leakage-free Vietnamese ASTE dataset for urban flood monitoring, comprising **6,880 real sentences** (from news and social media, retaining ~9.6% empty `[]` sentences) and **5,869 train-isolated synthetic sentences** (`12,749` total). Unlike prior crisis datasets, RadiNet v2.0 Clean is constructed under an **auditable 12-stage protocol** featuring near-duplicate and hashtag-leakage removal, an **Anti-Greedy Core Opinion** guideline, **4 rounds of strictly blind Inter-Annotator Agreement (IAA)** (`4 × 100 = 400` sentences, converging to **85.80% Triplet Strict F1**, **92.61% IoU@50 F1**, and **Polarity Cohen's $\kappa = 0.9578$**), and an independent Expert QC audit (**2.50% confirmed correction rate**). We benchmark **five model paradigms**—rule-based heuristics, classical `BiLSTM-CRF`, extractive Transformers (`PhoBERT-base-v2`, `XLM-R-base`), generative Seq2Seq models (`ViT5-base`, `BARTpho-syllable`, `mT5-base`), a hybrid `PhoBERT + BARTpho` ensemble, and zero/few-shot LLMs (`Gemma-4-26B`). Results show that Vietnamese-native fine-tuned models (`PhoBERT-base-v2`: **49.67% Strict F1**, `ViT5-base`: **48.79%**) outperform 26B LLMs by **more than 2×** (`21.16%–23.43%`), while our dataset standardization alone yields a **+5.40 Strict F1** gain over the unstandardized `v1` corpus (`44.27% → 49.67%`).

---

## 1. Introduction

Urban flooding in Ho Chi Minh City frequently disrupts transportation, damages vehicles, and threatens public safety. While meteorological stations and IoT water gauges provide sparse point measurements, real-time street-level reports appear within minutes on social media and online news. However, converting free-form Vietnamese text into structured map alerts is non-trivial: a single post often mentions multiple streets with contrasting statuses—for example, *"Đường Nguyễn Hữu Cảnh ngập nửa bánh xe, còn Thảo Điền nước đã rút"* requires extracting both an active flood alert `(Nguyễn Hữu Cảnh, ngập nửa bánh xe, NEG)` and a recovery signal `(Thảo Điền, nước đã rút, POS)`, while ignoring advertisements or non-HCMC posts (`[]`).

Formulating this problem as **Location-Anchored Aspect Sentiment Triplet Extraction (ASTE)** introduces three challenges not captured by standard English review benchmarks (e.g., SemEval-14/16):
1. **Multi-word Vietnamese flood opinions:** Flood impact descriptions average **4–5 tokens** (e.g., *"ngập sâu nửa bánh xe"*, *"nước rút gần hết"*), compared to `1.20` words in English SemEval and `2.62` words in *Polish-ASTE* (Lango et al., 2025). This creates severe span-boundary ambiguity under strict exact-match evaluation.
2. **Real-world noise and empty-sentence rejection:** Production streams contain off-topic posts and forecasts (`NEU`), requiring models to output empty sets (`[]`) without hallucinating triplets.
3. **Label drift and evaluation gaming:** Without strict blind calibration, annotators drift toward greedy multi-clause spans; conversely, overly permissive metrics such as *Relaxed Overlap* can be gamed (a degenerate whole-sentence predictor achieves `62.76%` Relaxed F1 on our data).

To address these gaps, we make the following **main contributions**:
- **C1 — Resource (`RadiNet v2.0 Clean`):** We release a leakage-free Vietnamese urban flood ASTE dataset of **6,880 real sentences** (`5,504` train / `688` dev / `688` test) plus **5,869 train-isolated synthetic sentences** (`12,749` total)—**6.2× larger** than *Polish-ASTE* (`1,101`) and **2.6× larger** than *EmoGRACE* (`2,621`, 2-tuple only)—with `0` train–test near-duplicates and `5,457` source hashtags removed.
- **C2 — Auditable Annotation & Evaluation Protocol:** We introduce an **Anti-Greedy Core Opinion** guideline validated through **4 blind calibration rounds** (`N=400`, R4 Strict F1 = `85.80%`, $\kappa = 0.9578$) and independent Expert QC (`2.50%` confirmed error `< 5%`). We also establish **`Triplet Strict F1` + `Triplet IoU ≥ 0.50`** as a robust dual evaluation metric.
- **C3 — Cross-Paradigm Benchmark:** We evaluate **5 model families** (Heuristic, `BiLSTM-CRF`, Extractive Transformers, Surface-Text Seq2Seq, Hybrid Ensemble, and 26B LLMs), showing that compact fine-tuned Vietnamese models (`135M–220M`) beat 26B LLMs by `>2×` and benefit consistently (`+0.91` to `+3.80` Strict F1) from clean train-only synthetic data.
- **C4 — Analytical Studies *(Stage 2 — In Progress)*:** We provide an automated 6-category error taxonomy (`E1–E6`), a 6-way span-preserving augmentation ablation (`M0–M6`), a matched-size **Human vs. LLM annotation ablation** (`H1–H6` on `2,027` human-labeled sentences), and an English `SemEval 14res/16res` sanity check.

---

## 2. Related Work

| Benchmark | Language & Domain | Tuple Structure | Real Size | Mean Opinion Len | IAA & Hygiene | Reported Best F1 |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **UIT-ViSD4SA** (PACLIC 2021) | Vietnamese (Smartphone) | `(A, Cat, POL)` | ~11k | Short | 4-round pilot Pairwise F1 (`>80%`) | — |
| **Vi-AbSQA** (ACM TALLIP 2024) | Vietnamese (Restaurant) | 4-tuple (ViT5) | ~7k | Short | 5-round pilot ($\kappa=0.81$) | `69.44%` (ViT5) |
| **Polish-ASTE** (2025) | Polish (Hotels) | `(A, O, POL)` | `1,101` | `2.62` words | 50-sample re-annotation (`78%` sent) | `45.4%` Strict (`EPISA`) |
| **EmoGRACE** (Springer SNAM 2026) | English (Wildfire/Flood) | `(A, Emotion)` *(no O)* | `2,621` | N/A | Discussion-based (`89%` char) | `46.9%` Joint / `70.1%` Aspect |
| **RadiNet v2.0 Clean (Ours)** | **Vietnamese (Urban Flood)** | **`(A, O, POL)` + `9.6% []`** | **`6,880`** | **`~4.0–4.8` tok** | **4-round blind IAA (`85.80%` Strict, $\kappa=0.958$), QC `2.50%`, 0 leakage** | **`49.67%` Strict / `66.88%` IoU@50** |

---

## 3. Dataset Construction & Auditable Annotation Protocol

### 3.1 Data Collection, De-duplication & Leakage Prevention (Stage-0)
We collected Vietnamese flood-related posts from Ho Chi Minh City local news portals and public social media traffic/weather communities. To prevent shortcuts and train–test contamination (Lee et al., 2022), we enforced:
1. **Hashtag stripping:** Removed `5,457` source/platform hashtags (e.g., `#tintuc`, `#VnExpress`) that leaked domain metadata.
2. **Near-duplicate isolation:** Clustered exact hashes, `parent_id`, and `TF-IDF/Jaccard ≥ 0.90` pairs (`91` clusters) strictly inside `train`, guaranteeing **`0` near-duplicate leakage** across `train (5,504) / dev (688) / test (688)`.
3. **Strict synthetic isolation:** All `5,869` synthetic examples (`2,483` Expert Gazetteer, `886` Controlled CDA, `2,500` Phase-4 LLM) are restricted strictly to `train`; `dev` and `test` consist **100% of real sentences** frozen by SHA-256 `split_ids.json`.

### 3.2 Anti-Greedy Guideline & 4-Round Blind Calibration IAA
To eliminate greedy multi-clause opinion spans without imposing arbitrary hard token caps, we designed **Guideline v2.3-final (Anti-Greedy Core Opinion)**: annotators extract the minimal continuous core predicate preserving flood severity/recovery meaning, exclude trailing clauses after commas/semicolons unless grammatically inseparable, and split multi-triplet sentences via a 4-check rule.

Following Artstein & Poesio (2008) and Hripcsak & Rothschild (2005), we report **Pairwise Span-F1** for span extraction and **Cohen's $\kappa$** strictly for discrete classification (**Polarity** on matched pairs and **Empty vs. Non-Empty**). Two annotators completed **4 strictly blind stratified rounds (`4 × 100 = 400` sentences)** with zero communication prior to metric locking:

| Round | $N$ | Empty $\kappa$ | Polarity $\kappa$ | Aspect F1 | Opinion Strict F1 | Opinion IoU@50 | **Triplet Strict F1** | **Triplet IoU@50** | Mean Op Len (A1/A2) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R1` | 100 | 0.9357 | 0.9668 | 93.10% | 89.36% | 92.91% | 84.29% | 90.58% | 4.36 / 4.29 |
| `R2` | 100 | 0.9572 | 1.0000 | 99.12% | 86.19% | 93.72% | 85.71% | 91.69% | 4.03 / 4.17 |
| `R3` | 100 | 1.0000 | 0.9851 | 95.02% | 87.59% | 92.70% | 83.04% | 91.81% | 3.75 / 3.67 |
| `R4` *(Frozen)* | 100 | 0.9280 | 0.9578 | 96.27% | 88.11% | 94.41% | **85.80%** | **92.61%** | 3.84 / 3.89 |
| **4-Round Mean** | **400** | **0.9552** | **0.9774** | **95.88%** | **87.81%** | **93.44%** | **84.71%** | **91.67%** | **4.00 / 4.01** |

### 3.3 Targeted Corpus Standardization & Expert QC
Using the frozen `v2.3-final` guideline, we flagged all `1,432` real sentences containing comma-spanning or long (`≥ 10`-token) opinions: `test` (`118` flagged, double-annotated at `87.03%` agreement), `dev` (`146` flagged, double-annotated at `85.28%`), and `train` (`1,168` flagged). Non-decimal comma artifacts in opinions dropped from **13.09% → 0.28%**, and all `12,749` records passed 7-layer index-integrity verification (`ERROR = 0`). Finally, an independent **Expert QC audit (`N = 200`)** measured a **3.00% raw / 2.50% confirmed correction rate**, passing the international `< 5.0%` quality gate.

---

## 4. Experimental Setup & Models

### 4.1 Evaluation Metrics
- **Primary:** **Triplet Strict Exact-Match F1** and **Triplet IoU@50 F1** (requiring both Aspect and Opinion token-level $\text{IoU} \ge 0.50$ and exact Polarity match).
- **Why IoU@50 over Relaxed Overlap?** On our test set, a degenerate baseline predicting the entire sentence as `NEG` achieves `62.76%` Relaxed F1, whereas `IoU@50` penalizes it to `0.26%`.
- **Secondary:** Aspect Span F1, Opinion Span F1, and **Macro Polarity F1** across `NEG / NEU / POS` to expose minority-class (`POS`, `NEU`) performance.

### 4.2 Evaluated Model Families
All models are trained and evaluated on the identical frozen `dev (688)` and `test (688)` splits under two training regimes: **`real_only` (`5,504` real)** and **`allsyn` (`11,373` = real + train-only synthetic)**:
1. **Rule-Based (`Heuristic`):** Train-derived lexicon with longest non-overlapping matching and nearest-distance aspect–opinion pairing.
2. **Classical Sequence Tagging (`BiLSTM-CRF`):** Word embeddings + Character CNN + 5 orthographic shape features → 2-layer BiLSTM + Linear-Chain CRF (`O/B-ASP/I-ASP/B-OPN/I-OPN`) + distance-aware 4-class span-pair classifier (`NONE/NEG/POS/NEU`).
3. **Extractive Pretrained Encoders:** `PhoBERT-base-v2` (135M, Vietnamese) and `XLM-R-base` (278M, multilingual) with joint span/grid triplet extraction.
4. **Generative Seq2Seq (Surface-Text Linearization):** `ViT5-base` (`VietAI/vit5-base`, 220M), `BARTpho-syllable` (139M), and `mT5-base` (580M) trained with `--target_mode surface` and beam search (`num_beams=4`), mapping generated surface spans back to 0-based token indices.
5. **Hybrid Ensemble (`PhoBERT + BARTpho`):** CPU post-processing combining extractive `PhoBERT` and generative `BARTpho` predictions via two dev-tuned strategies: (S1) 1-to-1 Hungarian *IoU Voting Intersection* and (S2) *Union-Confidence Reranking* using dev-calibrated per-polarity precision priors and IoU-NMS deduplication (zero test leakage).
6. **Zero/Few-Shot LLMs:** `Gemma-4-26B` evaluated in 0-shot (`zs0`) and 5-shot (`fs5`) settings.

---

## 5. Main Benchmark Results (`RadiNet v2.0 Clean`, Test = 688)

| Paradigm | Model | Regime | Strict P | Strict R | **Strict F1** | **IoU@50 F1** | Relaxed F1 | Aspect F1 | Opinion F1 | Macro Pol F1 |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Rule-based | `Heuristic` | `real_only` | 14.54 | 25.65 | 18.56 | 30.48 | 41.80 | 53.33 | 33.53 | 18.40 |
| Rule-based | `Heuristic` | `allsyn` | 14.71 | 25.96 | 18.78 | 30.62 | 41.78 | 53.47 | 33.62 | 18.49 |
| LLM | `Gemma-4-26B` | `0-shot` | 21.05 | 21.27 | 21.16 | 38.49 | 66.29 | 62.71 | 32.98 | 11.59 |
| LLM | `Gemma-4-26B` | `5-shot` | 23.19 | 23.67 | 23.43 | 38.91 | 64.50 | 69.22 | 32.95 | 15.10 |
| Classical | `BiLSTM-CRF` | `real_only` | 42.58 | 42.75 | 42.66 | 60.77 | 69.09 | 74.73 | 52.24 | 34.11 |
| Classical | `BiLSTM-CRF` | `allsyn` | 43.07 | 45.05 | 44.04 | 60.14 | 67.89 | 74.01 | 53.23 | 33.67 |
| Seq2Seq | `BARTpho-syllable` | `real_only` | 39.98 | 39.31 | 39.64 | 56.05 | 65.40 | 73.54 | 51.91 | 31.03 |
| Seq2Seq | `BARTpho-syllable` | `allsyn` | 44.67 | 41.08 | 42.80 | 58.99 | 67.46 | 78.34 | 52.58 | 31.62 |
| Seq2Seq | `mT5-base` | `real_only` | 47.88 | 42.44 | 45.00 | 60.92 | 70.98 | 79.16 | 52.19 | 37.74 |
| Seq2Seq | `mT5-base` | `allsyn` | 49.61 | 46.92 | 48.23 | 62.92 | 70.31 | 80.10 | 56.74 | 40.15 |
| Seq2Seq | `ViT5-base` | `real_only` | 46.97 | 43.59 | 45.21 | 62.95 | 71.61 | 76.81 | 56.10 | 36.73 |
| Seq2Seq | **`ViT5-base`** | **`allsyn`** | 49.20 | 48.38 | **48.79** | 63.30 | 72.45 | **80.60** | **57.48** | 40.26 |
| Extractive | `XLM-R-base` | `real_only` | 46.19 | 46.82 | 46.50 | 63.08 | 71.47 | 78.45 | 52.48 | 35.88 |
| Extractive | `XLM-R-base` | `allsyn` | 46.67 | 48.18 | 47.41 | 63.42 | 72.24 | 78.33 | 56.32 | 38.11 |
| Extractive | `PhoBERT-base-v2` | `real_only` | 43.36 | 48.70 | 45.87 | 63.56 | 72.30 | 79.97 | 51.98 | 38.72 |
| Extractive | **`PhoBERT-base-v2`** | **`allsyn`** | 47.87 | **51.62** | **49.67** | 66.73 | **75.56** | 79.98 | 57.06 | **42.21** |
| Hybrid | `Ensemble (Pho+BART)` | `real_only` | 44.57 | 47.97 | 46.21 | 63.99 | 72.73 | 79.77 | 52.20 | 38.54 |
| Hybrid | **`Ensemble (Pho+BART)`** | **`allsyn`** | **50.38** | 48.59 | **49.47** | **66.88** | 75.48 | 77.12 | 56.65 | 38.41 |

### Key Empirical Findings
1. **Compact Vietnamese fine-tuned models dominate 26B LLMs:** `PhoBERT-base-v2` (`49.67%`) and `ViT5-base` (`48.79%`) outperform `Gemma-4-26B` (`21.16%–23.43%`) by **>2×** on Strict F1 and **~28 points** on IoU@50, confirming that strict Vietnamese span alignment requires domain-specific fine-tuning rather than raw parameter scale.
2. **Impact of `v2.0 Clean` standardization:** Cleaning opinion boundaries lifts `PhoBERT-base-v2` Strict F1 from **44.27%** (`v1-frozen`) to **49.67%** (`+5.40` pts), directly validating our Anti-Greedy annotation protocol.
3. **Consistent gains from train-isolated synthetic data (`allsyn`):** Every fine-tuned architecture improves with `allsyn`: `PhoBERT` (`+3.80`), `ViT5` (`+3.58`), `mT5` (`+3.23`), `BARTpho` (`+3.16`), `BiLSTM-CRF` (`+1.38`), and `XLM-R` (`+0.91` Strict F1).
4. **Extractive vs. Generative vs. Hybrid trade-offs:** `PhoBERT-base-v2` leads overall Strict F1 (`49.67%`) and Macro Polarity F1 (`42.21%`); `ViT5-base` leads individual Aspect (`80.60%`) and Opinion (`57.48%`) span extraction; and `Ensemble (PhoBERT + BARTpho)` achieves the highest **Strict Precision (`50.38%`)** and **IoU@50 F1 (`66.88%`)**, demonstrating complementary precision gains when combining extractive and generative paradigms.

---

## 6. Planned Analytical Studies (Stage 2 — For Camera-Ready / Submission)

The following controlled analyses are scheduled next to complete the paper:
1. **Multi-Seed Stability & Significance `[Pending]`:** 3–5 random seeds (`mean ± std`) for top models + Paired Bootstrap significance tests (`B = 10,000`, Koehn 2004).
2. **6-Way Synthetic Ablation & Per-Class Polarity Breakdown `[Pending]`:** Evaluating all 6 frozen directories (`real_only`, `ablation_cda`, `ablation_expert`, `ablation_phase4`, `real_plus_v3syn`, `real_plus_allsyn`) with per-class `POS / NEU / NEG` F1.
3. **Automated 6-Category Error Analysis (`E1–E6`) `[Pending]`:** Quantifying Aspect boundary errors (`E1`), Opinion near-miss drift (`E2`), multi-clause truncation (`E3`), pairing mismatches (`E4`), polarity confusion (`E5`), and empty-sentence hallucination (`E6`), plus `News` vs. `Social` slices.
4. **Span-Preserving Augmentation Benchmark (`M0–M6`) `[Pending]`:** Comparing 6 KS-gated (`KS < 0.25`) augmentation methods (Expert Gazetteer, Minimal-Edit CDA v2, Entity Swap + PhoBERT-MLM, Label-to-Text, LLM + Self-Reflection Verifier, KS-Gated Mixture).
5. **Human vs. LLM Annotation Ablation (`H1–H6`) `[Pending]`:** Matched-size comparison on the `2,027` human-labeled training sentences (`Full Real 5,504` vs. `Drop 2k Human 3,477` vs. `Replace 2k by LLM 5,504`, plus `2,027 Human` vs. `2,027 LLM-Raw` vs. `2,027 LLM+Verifier`) with logged runtime, token counts, and API cost.
6. **English Sanity Check (`SemEval 14res/16res`) `[Pending]`:** Running our exact `XLM-R` / `mT5` training pipeline on English SemEval to confirm implementation parity with published international baselines.

---

## 7. Ethics, Privacy, and Reproducibility Statement

- **Privacy:** All social media posts are anonymized prior to public release (user handles, profile IDs, phone numbers, and direct URLs removed).
- **Reproducibility:** Frozen SHA-256 `split_ids.json`, annotation guidelines (`v2.3-final`), 4-round IAA logs, Datasheet for Datasets, and training/evaluation scripts will be released under CC BY-SA 4.0 / MIT upon publication.

---

## References (Key Citations)
- Artstein, R., & Poesio, M. (2008). Inter-coder agreement for computational linguistics. *Computational Linguistics*, 34(4), 555–596.
- Hripcsak, G., & Rothschild, A. S. (2005). Agreement, the F-measure, and reliability in information retrieval. *JAMIA*, 12(3), 296–298.
- Kaushik, D., Hovy, E., & Lipton, Z. C. (2020). Learning the difference that makes a difference with counterfactually-augmented data. *ICLR*.
- Koehn, P. (2004). Statistical significance tests for machine translation evaluation. *EMNLP*.
- Lango, M., et al. (2025). Polish-ASTE: Aspect-Sentiment Triplet Extraction Datasets for Polish. *arXiv:2502.20046*.
- Lee, K., et al. (2022). Deduplicating training data makes language models better. *ACL*.
- Zorenböhmer, C., Schmidt, S., & Resch, B. (2026). EmoGRACE: Aspect-based emotion analysis for social media data. *Springer SNAM*.
