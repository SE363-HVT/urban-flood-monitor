# Bootstrap Confidence Intervals & Significance Report

- **Bootstrap resamples ($B$):** `10000` | **CI level:** `95%` | **Seed:** `42`

## Sentence-Level 95% Bootstrap CI (`N = 688`)

| System | Strict F1 (95% CI) | Relaxed F1 (95% CI) | IoU>=0.5 F1 (95% CI) | Aspect F1 | Opinion F1 | POS F1 | Empty F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| P0.1_PhoBERT_RealOnly | **43.69** [39.59, 47.74] | **73.41** [70.28, 76.47] | **57.88** [53.89, 61.80] | 82.38 | 47.94 | 16.42 | 49.70 |
| P0.2_XLMR_RealOnly | **41.57** [37.21, 45.95] | **73.17** [69.80, 76.30] | **56.98** [52.79, 61.15] | 80.99 | 47.26 | 33.33 | 48.89 |
| P0.3_XLMR_AllSyn | **41.92** [37.73, 46.11] | **74.23** [71.00, 77.35] | **55.44** [51.20, 59.70] | 82.26 | 47.66 | 19.30 | 52.69 |
| P0.4_PhoBERT_AllSyn | **44.27** [39.98, 48.69] | **76.21** [73.16, 79.22] | **60.24** [55.98, 64.41] | 85.05 | 48.49 | 23.14 | 50.32 |
| P0.5_PhoBERT_v3Syn | **44.13** [39.79, 48.52] | **73.85** [69.89, 77.58] | **57.29** [52.84, 61.78] | 84.04 | 49.20 | 25.81 | 54.97 |
| P0.6_XLMR_v3Syn | **42.20** [37.84, 46.55] | **72.68** [68.94, 76.22] | **56.62** [52.18, 60.97] | 81.51 | 45.08 | 26.02 | 45.41 |
| P0.7_Heuristic | **18.45** [16.06, 20.93] | **44.70** [42.09, 47.30] | **28.85** [26.07, 31.75] | 55.28 | 32.29 | 16.00 | 31.33 |

### Paired Bootstrap Significance (Sentence-Level 95% Bootstrap CI)

| Comparison (A vs B) | Metric | $\Delta$ (A - B) | 95% CI of $\Delta$ | $p_{\text{Koehn}}(A > B)$ | $p_{\text{two-sided}}$ |
| :--- | :--- | :---: | :---: | :---: | :---: |
| P0.4_PhoBERT_AllSyn vs P0.1_PhoBERT_RealOnly | Triplet_Strict_Match | +0.58 | [-2.37, +3.49] | 0.3457 | 0.6913 |
| P0.4_PhoBERT_AllSyn vs P0.1_PhoBERT_RealOnly | Triplet_Relaxed_Overlap | +2.80 | [+0.73, +5.02] | 0.0046 | 0.0092 |
| P0.4_PhoBERT_AllSyn vs P0.1_PhoBERT_RealOnly | Triplet_IoU_50 | +2.36 | [-0.83, +5.79] | 0.0743 | 0.1486 |
| P0.4_PhoBERT_AllSyn vs P0.1_PhoBERT_RealOnly | POS_F1 | +6.72 | [-2.81, +15.97] | 0.0764 | 0.1528 |
| P0.3_XLMR_AllSyn vs P0.2_XLMR_RealOnly | Triplet_Strict_Match | +0.35 | [-3.38, +4.00] | 0.4243 | 0.8485 |
| P0.3_XLMR_AllSyn vs P0.2_XLMR_RealOnly | Triplet_Relaxed_Overlap | +1.06 | [-1.27, +3.35] | 0.1808 | 0.3616 |
| P0.3_XLMR_AllSyn vs P0.2_XLMR_RealOnly | Triplet_IoU_50 | -1.54 | [-5.11, +1.83] | 0.8057 | 0.3888 |
| P0.3_XLMR_AllSyn vs P0.2_XLMR_RealOnly | POS_F1 | -14.03 | [-27.87, +0.06] | 0.9744 | 0.0528 |
| P0.3_XLMR_AllSyn vs P0.4_PhoBERT_AllSyn | Triplet_Strict_Match | -2.35 | [-6.90, +2.16] | 0.8507 | 0.2990 |
| P0.3_XLMR_AllSyn vs P0.4_PhoBERT_AllSyn | Triplet_Relaxed_Overlap | -1.98 | [-4.40, +0.45] | 0.9483 | 0.1036 |
| P0.3_XLMR_AllSyn vs P0.4_PhoBERT_AllSyn | Triplet_IoU_50 | -4.80 | [-9.11, -0.57] | 0.9870 | 0.0262 |
| P0.3_XLMR_AllSyn vs P0.4_PhoBERT_AllSyn | POS_F1 | -3.84 | [-15.56, +8.17] | 0.7516 | 0.5021 |
| P0.2_XLMR_RealOnly vs P0.1_PhoBERT_RealOnly | Triplet_Strict_Match | -2.12 | [-6.20, +2.12] | 0.8365 | 0.3278 |
| P0.2_XLMR_RealOnly vs P0.1_PhoBERT_RealOnly | Triplet_Relaxed_Overlap | -0.24 | [-2.71, +2.25] | 0.5684 | 0.8639 |
| P0.2_XLMR_RealOnly vs P0.1_PhoBERT_RealOnly | Triplet_IoU_50 | -0.90 | [-4.26, +2.55] | 0.6911 | 0.6183 |
| P0.2_XLMR_RealOnly vs P0.1_PhoBERT_RealOnly | POS_F1 | +16.91 | [+5.81, +28.98] | 0.0008 | 0.0016 |
| P0.5_PhoBERT_v3Syn vs P0.1_PhoBERT_RealOnly | Triplet_Strict_Match | +0.44 | [-2.63, +3.64] | 0.3830 | 0.7659 |
| P0.5_PhoBERT_v3Syn vs P0.1_PhoBERT_RealOnly | Triplet_Relaxed_Overlap | +0.44 | [-2.31, +3.03] | 0.3534 | 0.7067 |
| P0.5_PhoBERT_v3Syn vs P0.1_PhoBERT_RealOnly | Triplet_IoU_50 | -0.59 | [-3.99, +2.92] | 0.6185 | 0.7635 |
| P0.5_PhoBERT_v3Syn vs P0.1_PhoBERT_RealOnly | POS_F1 | +9.39 | [-2.00, +20.80] | 0.0551 | 0.1102 |
| P0.6_XLMR_v3Syn vs P0.2_XLMR_RealOnly | Triplet_Strict_Match | +0.63 | [-3.20, +4.58] | 0.3809 | 0.7617 |
| P0.6_XLMR_v3Syn vs P0.2_XLMR_RealOnly | Triplet_Relaxed_Overlap | -0.49 | [-2.96, +1.96] | 0.6525 | 0.6953 |
| P0.6_XLMR_v3Syn vs P0.2_XLMR_RealOnly | Triplet_IoU_50 | -0.36 | [-3.41, +2.62] | 0.5895 | 0.8211 |
| P0.6_XLMR_v3Syn vs P0.2_XLMR_RealOnly | POS_F1 | -7.31 | [-17.85, +3.34] | 0.9199 | 0.1640 |
| P0.1_PhoBERT_RealOnly vs P0.7_Heuristic | Triplet_Strict_Match | +25.24 | [+21.08, +29.41] | 0.0001 | 0.0002 |
| P0.1_PhoBERT_RealOnly vs P0.7_Heuristic | Triplet_Relaxed_Overlap | +28.71 | [+25.42, +31.95] | 0.0001 | 0.0002 |
| P0.1_PhoBERT_RealOnly vs P0.7_Heuristic | Triplet_IoU_50 | +29.03 | [+25.13, +32.81] | 0.0001 | 0.0002 |
| P0.1_PhoBERT_RealOnly vs P0.7_Heuristic | POS_F1 | +0.42 | [-12.54, +14.02] | 0.4694 | 0.9387 |
| P0.2_XLMR_RealOnly vs P0.7_Heuristic | Triplet_Strict_Match | +23.12 | [+19.12, +27.26] | 0.0001 | 0.0002 |
| P0.2_XLMR_RealOnly vs P0.7_Heuristic | Triplet_Relaxed_Overlap | +28.47 | [+25.20, +31.85] | 0.0001 | 0.0002 |
| P0.2_XLMR_RealOnly vs P0.7_Heuristic | Triplet_IoU_50 | +28.13 | [+24.13, +31.98] | 0.0001 | 0.0002 |
| P0.2_XLMR_RealOnly vs P0.7_Heuristic | POS_F1 | +17.33 | [+3.50, +30.24] | 0.0054 | 0.0108 |

## Cluster-Level (`parent_id`) 95% Bootstrap CI (`N = 352`)

| System | Strict F1 (95% CI) | Relaxed F1 (95% CI) | IoU>=0.5 F1 (95% CI) | Aspect F1 | Opinion F1 | POS F1 | Empty F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| P0.1_PhoBERT_RealOnly | **43.69** [39.43, 48.21] | **73.41** [69.87, 76.84] | **57.88** [53.83, 62.01] | 82.38 | 47.94 | 16.42 | 49.70 |
| P0.2_XLMR_RealOnly | **41.57** [37.22, 46.02] | **73.17** [69.22, 76.68] | **56.98** [52.65, 61.28] | 80.99 | 47.26 | 33.33 | 48.89 |
| P0.3_XLMR_AllSyn | **41.92** [37.46, 46.62] | **74.23** [70.49, 77.97] | **55.44** [50.81, 60.18] | 82.26 | 47.66 | 19.30 | 52.69 |
| P0.4_PhoBERT_AllSyn | **44.27** [39.76, 48.69] | **76.21** [72.85, 79.32] | **60.24** [55.88, 64.51] | 85.05 | 48.49 | 23.14 | 50.32 |
| P0.5_PhoBERT_v3Syn | **44.13** [39.29, 48.98] | **73.85** [68.97, 78.09] | **57.29** [52.21, 62.02] | 84.04 | 49.20 | 25.81 | 54.97 |
| P0.6_XLMR_v3Syn | **42.20** [37.38, 47.25] | **72.68** [68.00, 77.07] | **56.62** [51.87, 61.28] | 81.51 | 45.08 | 26.02 | 45.41 |
| P0.7_Heuristic | **18.45** [16.00, 20.96] | **44.70** [41.73, 47.71] | **28.85** [25.77, 31.94] | 55.28 | 32.29 | 16.00 | 31.33 |

### Paired Bootstrap Significance (Cluster-Level (`parent_id`) 95% Bootstrap CI)

| Comparison (A vs B) | Metric | $\Delta$ (A - B) | 95% CI of $\Delta$ | $p_{\text{Koehn}}(A > B)$ | $p_{\text{two-sided}}$ |
| :--- | :--- | :---: | :---: | :---: | :---: |
| P0.4_PhoBERT_AllSyn vs P0.1_PhoBERT_RealOnly | Triplet_Strict_Match | +0.58 | [-2.57, +3.45] | 0.3573 | 0.7145 |
| P0.4_PhoBERT_AllSyn vs P0.1_PhoBERT_RealOnly | Triplet_Relaxed_Overlap | +2.80 | [+0.52, +4.84] | 0.0098 | 0.0196 |
| P0.4_PhoBERT_AllSyn vs P0.1_PhoBERT_RealOnly | Triplet_IoU_50 | +2.36 | [-1.03, +5.70] | 0.0903 | 0.1806 |
| P0.4_PhoBERT_AllSyn vs P0.1_PhoBERT_RealOnly | POS_F1 | +6.72 | [-2.49, +16.17] | 0.0731 | 0.1462 |
| P0.3_XLMR_AllSyn vs P0.2_XLMR_RealOnly | Triplet_Strict_Match | +0.35 | [-3.14, +3.93] | 0.4220 | 0.8439 |
| P0.3_XLMR_AllSyn vs P0.2_XLMR_RealOnly | Triplet_Relaxed_Overlap | +1.06 | [-1.24, +3.40] | 0.1859 | 0.3718 |
| P0.3_XLMR_AllSyn vs P0.2_XLMR_RealOnly | Triplet_IoU_50 | -1.54 | [-5.25, +1.94] | 0.7989 | 0.4024 |
| P0.3_XLMR_AllSyn vs P0.2_XLMR_RealOnly | POS_F1 | -14.03 | [-28.51, +0.33] | 0.9723 | 0.0562 |
| P0.3_XLMR_AllSyn vs P0.4_PhoBERT_AllSyn | Triplet_Strict_Match | -2.35 | [-6.81, +2.06] | 0.8463 | 0.3078 |
| P0.3_XLMR_AllSyn vs P0.4_PhoBERT_AllSyn | Triplet_Relaxed_Overlap | -1.98 | [-4.38, +0.60] | 0.9349 | 0.1304 |
| P0.3_XLMR_AllSyn vs P0.4_PhoBERT_AllSyn | Triplet_IoU_50 | -4.80 | [-9.10, -0.57] | 0.9876 | 0.0250 |
| P0.3_XLMR_AllSyn vs P0.4_PhoBERT_AllSyn | POS_F1 | -3.84 | [-14.99, +9.03] | 0.7429 | 0.5217 |
| P0.2_XLMR_RealOnly vs P0.1_PhoBERT_RealOnly | Triplet_Strict_Match | -2.12 | [-6.35, +1.86] | 0.8454 | 0.3100 |
| P0.2_XLMR_RealOnly vs P0.1_PhoBERT_RealOnly | Triplet_Relaxed_Overlap | -0.24 | [-2.58, +2.16] | 0.5798 | 0.8415 |
| P0.2_XLMR_RealOnly vs P0.1_PhoBERT_RealOnly | Triplet_IoU_50 | -0.90 | [-4.35, +2.53] | 0.7031 | 0.5949 |
| P0.2_XLMR_RealOnly vs P0.1_PhoBERT_RealOnly | POS_F1 | +16.91 | [+5.59, +29.06] | 0.0011 | 0.0022 |
| P0.5_PhoBERT_v3Syn vs P0.1_PhoBERT_RealOnly | Triplet_Strict_Match | +0.44 | [-2.80, +3.57] | 0.3984 | 0.7967 |
| P0.5_PhoBERT_v3Syn vs P0.1_PhoBERT_RealOnly | Triplet_Relaxed_Overlap | +0.44 | [-2.50, +3.18] | 0.3669 | 0.7337 |
| P0.5_PhoBERT_v3Syn vs P0.1_PhoBERT_RealOnly | Triplet_IoU_50 | -0.59 | [-4.54, +3.22] | 0.6217 | 0.7569 |
| P0.5_PhoBERT_v3Syn vs P0.1_PhoBERT_RealOnly | POS_F1 | +9.39 | [-2.36, +20.64] | 0.0583 | 0.1166 |
| P0.6_XLMR_v3Syn vs P0.2_XLMR_RealOnly | Triplet_Strict_Match | +0.63 | [-3.10, +4.84] | 0.3816 | 0.7631 |
| P0.6_XLMR_v3Syn vs P0.2_XLMR_RealOnly | Triplet_Relaxed_Overlap | -0.49 | [-2.80, +1.92] | 0.6474 | 0.7053 |
| P0.6_XLMR_v3Syn vs P0.2_XLMR_RealOnly | Triplet_IoU_50 | -0.36 | [-3.25, +2.74] | 0.5877 | 0.8249 |
| P0.6_XLMR_v3Syn vs P0.2_XLMR_RealOnly | POS_F1 | -7.31 | [-17.31, +3.16] | 0.9183 | 0.1702 |
| P0.1_PhoBERT_RealOnly vs P0.7_Heuristic | Triplet_Strict_Match | +25.24 | [+20.95, +29.99] | 0.0001 | 0.0002 |
| P0.1_PhoBERT_RealOnly vs P0.7_Heuristic | Triplet_Relaxed_Overlap | +28.71 | [+25.26, +32.27] | 0.0001 | 0.0002 |
| P0.1_PhoBERT_RealOnly vs P0.7_Heuristic | Triplet_IoU_50 | +29.03 | [+24.92, +33.19] | 0.0001 | 0.0002 |
| P0.1_PhoBERT_RealOnly vs P0.7_Heuristic | POS_F1 | +0.42 | [-13.08, +14.37] | 0.4621 | 0.9241 |
| P0.2_XLMR_RealOnly vs P0.7_Heuristic | Triplet_Strict_Match | +23.12 | [+19.41, +27.19] | 0.0001 | 0.0002 |
| P0.2_XLMR_RealOnly vs P0.7_Heuristic | Triplet_Relaxed_Overlap | +28.47 | [+25.04, +32.04] | 0.0001 | 0.0002 |
| P0.2_XLMR_RealOnly vs P0.7_Heuristic | Triplet_IoU_50 | +28.13 | [+24.03, +32.24] | 0.0001 | 0.0002 |
| P0.2_XLMR_RealOnly vs P0.7_Heuristic | POS_F1 | +17.33 | [+4.00, +30.10] | 0.0059 | 0.0118 |

