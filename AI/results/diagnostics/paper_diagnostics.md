# Paper-Readiness Diagnostics Report

## 1. Human IAA Summary & Held-Out Ceiling Check (Model vs A1 vs A2)

| Comparison | N | Strict F1 | IoU>=0.50 F1 | Relaxed F1 | Opinion Strict | Aspect Strict | Exact Sent Identity |
|---|---:|---:|---:|---:|---:|---:|---:|
| Human A1 vs A2 (All IAA) | 200 | 31.16 | 49.32 | 71.92 | 39.91 | 70.52 | 26.50% (53/200) |
| Human A1 vs A2 (Held-out dev+test) | 88 | 32.97 | 50.90 | 69.53 | 39.59 | 72.44 | 28.41% (25/88) |
| Human A1 vs A2 (Held-out frozen test) | 50 | 35.58 | 46.63 | 67.48 | 39.29 | 75.50 | 34.00% (17/50) |

### Held-Out Frozen-Test IAA Subset (N = 50, excluding all train-overlapping IAA items)

| System | Strict vs A1 | Strict vs A2 | IoU>=0.5 vs A1 | IoU>=0.5 vs A2 | Relaxed vs A1 | Relaxed vs A2 |
|---|---:|---:|---:|---:|---:|---:|
| *Human A1 vs A2* | *35.58* | *—* | *46.63* | *—* | *67.48* | *—* |
| P0.4_PhoBERT_AllSyn | 45.45 | 27.43 | 58.44 | 49.14 | 75.32 | 64.00 |
| P0.5_PhoBERT_v3Syn | 56.95 | 27.91 | 64.90 | 41.86 | 74.17 | 65.12 |
| P0.1_PhoBERT_RealOnly | 57.50 | 27.62 | 67.50 | 43.09 | 72.50 | 61.88 |
| P0.6_XLMR_v3Syn | 52.05 | 26.35 | 61.64 | 35.93 | 71.23 | 56.29 |
| P0.3_XLMR_AllSyn | 60.26 | 28.25 | 71.79 | 39.55 | 79.49 | 58.76 |
| P0.2_XLMR_RealOnly | 54.19 | 28.41 | 69.68 | 36.36 | 80.00 | 59.09 |
| Gemma-4-26B_5shot | 26.21 | 27.71 | 46.90 | 48.19 | 70.34 | 65.06 |
| Gemma-4-26B_0shot | 23.29 | 34.73 | 42.47 | 53.89 | 64.38 | 68.26 |
| P0.7_Heuristic | 20.83 | 21.60 | 29.17 | 30.99 | 46.87 | 50.70 |

### Held-Out Dev+Test IAA Subset (N = 88, zero train overlap)

| System | Strict vs A1 | Strict vs A2 | IoU>=0.5 vs A1 | IoU>=0.5 vs A2 | Relaxed vs A1 | Relaxed vs A2 |
|---|---:|---:|---:|---:|---:|---:|
| *Human A1 vs A2* | *32.97* | *—* | *50.90* | *—* | *69.53* | *—* |
| P0.7_Heuristic | 18.88 | 15.51 | 30.68 | 28.34 | 46.02 | 52.41 |
| P0.4_PhoBERT_AllSyn | 46.03 | 26.48 | 57.14 | 47.39 | 75.40 | 66.20 |
| P0.5_PhoBERT_v3Syn | 50.79 | 26.48 | 63.49 | 43.90 | 74.60 | 66.90 |
| P0.1_PhoBERT_RealOnly | 56.70 | 30.41 | 64.37 | 47.30 | 75.10 | 65.54 |
| P0.6_XLMR_v3Syn | 50.20 | 26.24 | 59.92 | 39.72 | 73.68 | 63.83 |
| P0.3_XLMR_AllSyn | 53.64 | 27.03 | 66.67 | 43.24 | 77.39 | 63.51 |
| P0.2_XLMR_RealOnly | 48.48 | 27.42 | 62.88 | 40.13 | 76.52 | 63.55 |

## 2. Degenerate Baseline Calibration (Frozen Test, N = 688)

| Baseline / Model | Type | Strict F1 | IoU>=0.50 F1 | Relaxed F1 | Aspect F1 | Opinion F1 |
|---|---|---:|---:|---:|---:|---:|
| Degenerate_WholeSent_NEG | degenerate | 0.00 | 0.26 | 62.76 | 0.00 | 0.00 |
| Degenerate_Head2_Rest_NEG | degenerate | 0.77 | 4.59 | 29.08 | 4.58 | 0.84 |
| Degenerate_Head3_Rest_NEG | degenerate | 0.00 | 2.17 | 30.99 | 3.10 | 0.14 |
| Degenerate_PrePunct_PostPunct_NEG | degenerate | 0.00 | 6.25 | 31.51 | 5.53 | 0.28 |
| Degenerate_OracleAsp_Rest_NEG | degenerate | 1.79 | 15.99 | 64.08 | 100.00 | 2.22 |
| P0.4_PhoBERT_AllSyn | model | 44.27 | 60.24 | 76.21 | 85.05 | 48.49 |
| P0.5_PhoBERT_v3Syn | model | 44.13 | 57.29 | 73.85 | 84.04 | 49.20 |
| P0.1_PhoBERT_RealOnly | model | 43.69 | 57.88 | 73.41 | 82.38 | 47.94 |
| P0.6_XLMR_v3Syn | model | 42.20 | 56.62 | 72.68 | 81.51 | 45.08 |
| P0.3_XLMR_AllSyn | model | 41.92 | 55.44 | 74.23 | 82.26 | 47.66 |
| P0.2_XLMR_RealOnly | model | 41.57 | 56.98 | 73.17 | 80.99 | 47.26 |
| Gemma-4-26B_5shot | model | 25.40 | 42.72 | 67.03 | 71.30 | 35.24 |
| Gemma-4-26B_0shot | model | 21.53 | 39.81 | 66.52 | 63.05 | 33.59 |
| P0.7_Heuristic | model | 18.45 | 28.85 | 44.70 | 55.28 | 32.29 |

## 3. F1 by Opinion Span Length Bucket (Total Gold Triplets = 880)

Gold Opinion distribution: `1-2`: 325 (36.9%) | `3-4`: 213 (24.2%) | `5-7`: 189 (21.5%) | `8+`: 153 (17.4%)

| System | Crit | 1–2 tok | 3–4 tok | 5–7 tok | 8+ tok |
|---|---|---:|---:|---:|---:|
| P0.4_PhoBERT_AllSyn | Strict | 50.07 | 47.49 | 39.76 | 32.15 |
| P0.4_PhoBERT_AllSyn | IoU_50 | 61.02 | 67.97 | 57.45 | 50.79 |
| P0.4_PhoBERT_AllSyn | Relaxed | 75.72 | 79.24 | 72.37 | 77.43 |
| P0.5_PhoBERT_v3Syn | Strict | 49.58 | 44.78 | 42.68 | 30.00 |
| P0.5_PhoBERT_v3Syn | IoU_50 | 59.05 | 62.92 | 57.14 | 42.46 |
| P0.5_PhoBERT_v3Syn | Relaxed | 72.91 | 74.75 | 72.35 | 78.30 |
| P0.1_PhoBERT_RealOnly | Strict | 49.12 | 45.45 | 42.07 | 31.35 |
| P0.1_PhoBERT_RealOnly | IoU_50 | 58.66 | 62.86 | 60.05 | 47.04 |
| P0.1_PhoBERT_RealOnly | Relaxed | 71.16 | 76.60 | 72.74 | 74.60 |
| P0.6_XLMR_v3Syn | Strict | 46.20 | 44.70 | 42.59 | 27.61 |
| P0.6_XLMR_v3Syn | IoU_50 | 56.49 | 62.55 | 59.62 | 43.84 |
| P0.6_XLMR_v3Syn | Relaxed | 71.67 | 74.72 | 73.02 | 71.70 |
| P0.3_XLMR_AllSyn | Strict | 49.13 | 39.44 | 40.73 | 29.93 |
| P0.3_XLMR_AllSyn | IoU_50 | 59.88 | 59.07 | 54.26 | 41.09 |
| P0.3_XLMR_AllSyn | Relaxed | 77.20 | 73.68 | 70.91 | 72.11 |
| P0.2_XLMR_RealOnly | Strict | 45.33 | 43.22 | 43.15 | 26.81 |
| P0.2_XLMR_RealOnly | IoU_50 | 57.27 | 63.22 | 58.99 | 44.11 |
| P0.2_XLMR_RealOnly | Relaxed | 71.10 | 77.02 | 74.25 | 72.63 |
| Gemma-4-26B_5shot | Strict | 28.91 | 27.33 | 28.31 | 16.78 |
| Gemma-4-26B_5shot | IoU_50 | 41.47 | 48.88 | 47.00 | 35.63 |
| Gemma-4-26B_5shot | Relaxed | 67.76 | 64.98 | 64.14 | 68.98 |
| Gemma-4-26B_0shot | Strict | 31.19 | 19.91 | 22.33 | 11.64 |
| Gemma-4-26B_0shot | IoU_50 | 43.48 | 39.87 | 47.57 | 29.55 |
| Gemma-4-26B_0shot | Relaxed | 70.28 | 62.21 | 65.31 | 64.84 |
| P0.7_Heuristic | Strict | 20.51 | 18.13 | 12.46 | 15.13 |
| P0.7_Heuristic | IoU_50 | 29.77 | 34.32 | 23.08 | 19.67 |
| P0.7_Heuristic | Relaxed | 43.60 | 47.98 | 44.52 | 47.47 |

## 4. Span Length Distributions by Data Source + KS Tests vs Real Train

| Source | Sents | Triplets | Empty% | NEG/NEU/POS% | Asp Mean±SD | Op Mean±SD | Op Med (IQR) | Op ≥5 tok% | Op ≥8 tok% |
|---|---:|---:|---:|---|---:|---:|---|---:|---:|
| Real Train (news+social) | 5504 | 6767 | 9.6% | 74.7/17.5/7.8 | 2.84±1.27 | 5.37±4.69 | 4.0 (2–7) | 41.5% | 22.0% |
| Real Train — News | 2141 | 2753 | 4.7% | 77.6/12.6/9.8 | 2.99±1.26 | 4.43±4.35 | 3.0 (2–5) | 29.6% | 13.8% |
| Real Train — Social | 3363 | 4014 | 12.8% | 72.7/20.8/6.5 | 2.73±1.27 | 6.02±4.80 | 4.0 (2–8) | 49.6% | 27.6% |
| Real Dev (frozen) | 688 | 853 | 10.0% | 77.4/14.5/8.1 | 2.86±1.40 | 5.38±4.96 | 4.0 (2–7) | 38.0% | 22.0% |
| Real Test (frozen) | 688 | 880 | 8.9% | 77.0/15.2/7.7 | 2.82±1.27 | 4.85±4.06 | 4.0 (2–6) | 38.9% | 17.4% |
| Synthetic — CDA | 886 | 859 | 3.0% | 0.0/8.3/91.7 | 3.26±1.22 | 13.51±3.19 | 14.0 (13–15) | 94.2% | 93.5% |
| Synthetic — Expert | 2483 | 3415 | 0.0% | 34.0/14.7/51.3 | 3.30±0.71 | 4.41±1.93 | 4.0 (3–5) | 27.3% | 6.8% |
| Synthetic — Phase 4 LLM | 2500 | 2844 | 6.6% | 40.2/28.2/31.6 | 3.47±0.91 | 9.66±3.90 | 10.0 (6–13) | 92.4% | 54.8% |
| Synthetic v3 (CDA+Expert) | 3369 | 4274 | 0.8% | 27.1/13.4/59.4 | 3.29±0.84 | 6.24±4.28 | 4.0 (4–7) | 40.7% | 24.2% |
| Synthetic All (v3+Phase4) | 5869 | 7118 | 3.3% | 32.4/19.3/48.3 | 3.36±0.87 | 7.61±4.46 | 6.0 (4–12) | 61.4% | 36.5% |

| Comparison (Opinion Span Length) | Δ Mean | KS Stat | KS p-value | MWU p-value |
|---|---:|---:|---:|---:|
| train:news_vs_Real_Train | -0.94 | 0.1210 | 2.100e-25 | 7.942e-32 |
| train:social_vs_Real_Train | +0.65 | 0.0830 | 1.548e-15 | 9.526e-20 |
| Real_Dev_vs_Real_Train | +0.01 | 0.0347 | 3.141e-01 | 5.020e-01 |
| Real_Test_vs_Real_Train | -0.52 | 0.0473 | 5.950e-02 | 1.779e-02 |
| train:synthetic_cda_vs_Real_Train | +8.14 | 0.7764 | 1.497e-321 | 0.000e+00 |
| train:synthetic_expert_vs_Real_Train | -0.97 | 0.2395 | 1.079e-114 | 1.421e-06 |
| train:synthetic_phase4_vs_Real_Train | +4.29 | 0.5237 | 4.679e-321 | 0.000e+00 |
| Syn_v3_CDA_Expert_vs_Real_Train | +0.86 | 0.2600 | 3.920e-156 | 1.686e-78 |
| Syn_All_vs_Real_Train | +2.23 | 0.3247 | 3.612e-321 | 3.664e-310 |
| News_vs_Social | +1.59 | 0.2039 | 6.593e-60 | 1.093e-72 |

## 5. Stage-0 Test Split Decomposition (Frozen Test vs Pre-Stage-0 Test)

Counts: All=688 | Retained Exact=501 | Retained Hashtag-Stripped=53 | Swapped/Modified=134 | Prov Hashtag-Stripped=84 / Clean=604

| System | All (688) | Retained Exact (501) | Retained HT-Strip (53) | Swapped/New (134) | Prov HT-Strip (84) | Prov Clean (604) |
|---|---:|---:|---:|---:|---:|---:|
| P0.4_PhoBERT_AllSyn | 44.27 (60.24) | 44.84 (60.16) | 41.51 (52.83) | 43.05 (62.67) | 46.43 (60.71) | 44.04 (60.19) |
| P0.5_PhoBERT_v3Syn | 44.13 (57.29) | 46.22 (58.24) | 37.74 (50.94) | 38.44 (55.71) | 38.37 (55.81) | 44.75 (57.45) |
| P0.1_PhoBERT_RealOnly | 43.69 (57.88) | 44.02 (57.58) | 43.40 (52.83) | 42.59 (60.38) | 41.14 (53.71) | 43.96 (58.33) |
| P0.6_XLMR_v3Syn | 42.20 (56.62) | 43.32 (56.04) | 31.07 (50.49) | 41.55 (60.39) | 32.10 (53.09) | 43.26 (56.99) |
| P0.3_XLMR_AllSyn | 41.92 (55.44) | 44.55 (57.88) | 38.18 (49.09) | 33.80 (48.75) | 39.29 (51.19) | 42.21 (55.89) |
| P0.2_XLMR_RealOnly | 41.57 (56.98) | 44.04 (58.22) | 32.14 (48.21) | 35.52 (55.19) | 34.12 (50.59) | 42.35 (57.65) |
| Gemma-4-26B_5shot | 25.40 (42.72) | 24.91 (40.92) | 30.25 (45.38) | 25.61 (48.50) | 32.26 (48.39) | 24.62 (42.09) |
| Gemma-4-26B_0shot | 21.53 (39.81) | 21.02 (38.34) | 25.42 (37.29) | 22.11 (45.79) | 24.60 (41.71) | 21.18 (39.59) |
| P0.7_Heuristic | 18.45 (28.85) | 17.77 (27.79) | 27.71 (33.73) | 17.90 (31.13) | 24.52 (32.95) | 17.75 (28.38) |

*(Note: Stage-0 table cells show `Strict F1 (IoU>=0.50 F1)`.)*
