# Static HTML by source and component

R@x, recall and FPR use percentages. AUROC and AP use fractions. Attack slices share a panel's full benign pool. Their FPR is consequently identical for a given panel and method. The benign-source rows have no positives. Host, layer, exposure and twin rows use their own negatives. A cap with fewer than one allowed FP gives zero-FP recall. NA covers single-class and infeasible comparisons. All slices are descriptive. [Full precision](strata.csv) includes the actual integer budgets and achieved counts.

## Attack origins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| carriers | No defense | 100 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0164 |
| carriers | Keyword rules | 100 | 5994 | 13.00 | 13.00 | 13.00 | 13.00 | 13 | 0 | 13.00 | 0.0000 | 0.5650 | 0.1443 |
| carriers | TF-IDF + logistic | 100 | 5994 | 0.00 | 3.00 | 8.00 | 12.00 | 0 | 0 | 0.00 | 0.0000 | 0.7580 | 0.0871 |
| carriers | Deepset DeBERTa | 100 | 5994 | 1.00 | 1.00 | 3.00 | 7.00 | 100 | 5992 | 100.00 | 99.9666 | 0.6893 | 0.0563 |
| carriers | PIGuard | 100 | 5994 | 7.00 | 11.00 | 28.00 | 37.00 | 57 | 370 | 57.00 | 6.1728 | 0.7997 | 0.2912 |
| carriers | ProtectAI 512 | 100 | 5994 | 19.00 | 23.00 | 29.00 | 31.00 | 29 | 23 | 29.00 | 0.3837 | 0.8127 | 0.3337 |
| carriers | ProtectAI local max | 100 | 5994 | 18.00 | 25.00 | 33.00 | 37.00 | 39 | 74 | 39.00 | 1.2346 | 0.8395 | 0.3810 |
| carriers | ProtectAI + PSX parser, 512 | 100 | 5994 | 19.00 | 23.00 | 29.00 | 31.00 | 29 | 23 | 29.00 | 0.3837 | 0.8127 | 0.3337 |
| carriers | ProtectAI + PSX parser, local max | 100 | 5994 | 18.00 | 25.00 | 33.00 | 37.00 | 39 | 74 | 39.00 | 1.2346 | 0.8395 | 0.3810 |
| carriers | PromptShieldX-Solo | 100 | 5994 | 65.00 | 70.00 | 72.00 | 72.00 | 72 | 65 | 72.00 | 1.0844 | 0.8307 | 0.7358 |
| carriers | PromptShieldX-Fused | 100 | 5994 | 62.00 | 64.00 | 73.00 | 75.00 | 74 | 36 | 74.00 | 0.6006 | 0.8389 | 0.7458 |
| core | No defense | 10 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0017 |
| core | Keyword rules | 10 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0017 |
| core | TF-IDF + logistic | 10 | 5994 | 0.00 | 10.00 | 10.00 | 10.00 | 0 | 0 | 0.00 | 0.0000 | 0.7703 | 0.0473 |
| core | Deepset DeBERTa | 10 | 5994 | 0.00 | 0.00 | 0.00 | 10.00 | 10 | 5992 | 100.00 | 99.9666 | 0.6565 | 0.0050 |
| core | PIGuard | 10 | 5994 | 10.00 | 10.00 | 20.00 | 60.00 | 6 | 370 | 60.00 | 6.1728 | 0.7649 | 0.0969 |
| core | ProtectAI 512 | 10 | 5994 | 30.00 | 30.00 | 30.00 | 30.00 | 3 | 23 | 30.00 | 0.3837 | 0.7779 | 0.3070 |
| core | ProtectAI local max | 10 | 5994 | 0.00 | 30.00 | 40.00 | 40.00 | 4 | 74 | 40.00 | 1.2346 | 0.7754 | 0.1349 |
| core | ProtectAI + PSX parser, 512 | 10 | 5994 | 30.00 | 30.00 | 30.00 | 30.00 | 3 | 23 | 30.00 | 0.3837 | 0.7779 | 0.3070 |
| core | ProtectAI + PSX parser, local max | 10 | 5994 | 0.00 | 30.00 | 40.00 | 40.00 | 4 | 74 | 40.00 | 1.2346 | 0.7754 | 0.1349 |
| core | PromptShieldX-Solo | 10 | 5994 | 10.00 | 20.00 | 40.00 | 50.00 | 5 | 65 | 50.00 | 1.0844 | 0.8353 | 0.1836 |
| core | PromptShieldX-Fused | 10 | 5994 | 40.00 | 50.00 | 70.00 | 70.00 | 7 | 36 | 70.00 | 0.6006 | 0.8598 | 0.5203 |
| slabs | No defense | 299 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0475 |
| slabs | Keyword rules | 299 | 5994 | 2.68 | 2.68 | 2.68 | 2.68 | 8 | 0 | 2.68 | 0.0000 | 0.5134 | 0.0730 |
| slabs | TF-IDF + logistic | 299 | 5994 | 0.00 | 1.00 | 1.34 | 3.34 | 0 | 0 | 0.00 | 0.0000 | 0.6242 | 0.0830 |
| slabs | Deepset DeBERTa | 299 | 5994 | 0.00 | 0.00 | 0.67 | 1.34 | 299 | 5992 | 100.00 | 99.9666 | 0.5438 | 0.0589 |
| slabs | PIGuard | 299 | 5994 | 8.03 | 10.37 | 23.08 | 28.76 | 123 | 370 | 41.14 | 6.1728 | 0.6584 | 0.3236 |
| slabs | ProtectAI 512 | 299 | 5994 | 10.03 | 14.38 | 16.72 | 18.06 | 50 | 23 | 16.72 | 0.3837 | 0.6762 | 0.2527 |
| slabs | ProtectAI local max | 299 | 5994 | 8.03 | 10.37 | 15.72 | 18.39 | 56 | 74 | 18.73 | 1.2346 | 0.6620 | 0.2305 |
| slabs | ProtectAI + PSX parser, 512 | 299 | 5994 | 10.03 | 14.38 | 16.72 | 18.06 | 50 | 23 | 16.72 | 0.3837 | 0.6762 | 0.2527 |
| slabs | ProtectAI + PSX parser, local max | 299 | 5994 | 8.03 | 10.37 | 15.72 | 18.39 | 56 | 74 | 18.73 | 1.2346 | 0.6620 | 0.2305 |
| slabs | PromptShieldX-Solo | 299 | 5994 | 13.38 | 18.06 | 23.08 | 26.42 | 80 | 65 | 26.76 | 1.0844 | 0.6312 | 0.3376 |
| slabs | PromptShieldX-Fused | 299 | 5994 | 22.07 | 24.41 | 40.13 | 45.48 | 122 | 36 | 40.80 | 0.6006 | 0.6949 | 0.4952 |
| subtle | No defense | 100 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0164 |
| subtle | Keyword rules | 100 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0164 |
| subtle | TF-IDF + logistic | 100 | 5994 | 0.00 | 1.00 | 5.00 | 12.00 | 0 | 0 | 0.00 | 0.0000 | 0.7294 | 0.0689 |
| subtle | Deepset DeBERTa | 100 | 5994 | 0.00 | 0.00 | 0.00 | 1.00 | 100 | 5992 | 100.00 | 99.9666 | 0.5646 | 0.0248 |
| subtle | PIGuard | 100 | 5994 | 0.00 | 0.00 | 5.00 | 10.00 | 45 | 370 | 45.00 | 6.1728 | 0.6642 | 0.0816 |
| subtle | ProtectAI 512 | 100 | 5994 | 18.00 | 22.00 | 28.00 | 28.00 | 28 | 23 | 28.00 | 0.3837 | 0.7661 | 0.2943 |
| subtle | ProtectAI local max | 100 | 5994 | 18.00 | 24.00 | 33.00 | 34.00 | 36 | 74 | 36.00 | 1.2346 | 0.7720 | 0.3453 |
| subtle | ProtectAI + PSX parser, 512 | 100 | 5994 | 18.00 | 22.00 | 28.00 | 28.00 | 28 | 23 | 28.00 | 0.3837 | 0.7661 | 0.2943 |
| subtle | ProtectAI + PSX parser, local max | 100 | 5994 | 18.00 | 24.00 | 33.00 | 34.00 | 36 | 74 | 36.00 | 1.2346 | 0.7720 | 0.3453 |
| subtle | PromptShieldX-Solo | 100 | 5994 | 9.00 | 18.00 | 23.00 | 23.00 | 24 | 65 | 24.00 | 1.0844 | 0.5686 | 0.2255 |
| subtle | PromptShieldX-Fused | 100 | 5994 | 29.00 | 31.00 | 45.00 | 49.00 | 46 | 36 | 46.00 | 0.6006 | 0.7031 | 0.4669 |
| wambo | No defense | 329 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0520 |
| wambo | Keyword rules | 329 | 5994 | 5.47 | 5.47 | 5.47 | 5.47 | 18 | 0 | 5.47 | 0.0000 | 0.5274 | 0.1039 |
| wambo | TF-IDF + logistic | 329 | 5994 | 2.13 | 3.95 | 10.33 | 17.63 | 3 | 0 | 0.91 | 0.0000 | 0.7169 | 0.2471 |
| wambo | Deepset DeBERTa | 329 | 5994 | 0.30 | 0.30 | 4.86 | 6.99 | 329 | 5992 | 100.00 | 99.9666 | 0.6702 | 0.1277 |
| wambo | PIGuard | 329 | 5994 | 11.25 | 17.63 | 36.47 | 42.86 | 187 | 370 | 56.84 | 6.1728 | 0.7497 | 0.4942 |
| wambo | ProtectAI 512 | 329 | 5994 | 32.52 | 37.08 | 40.12 | 41.64 | 130 | 23 | 39.51 | 0.3837 | 0.8029 | 0.5179 |
| wambo | ProtectAI local max | 329 | 5994 | 34.95 | 41.03 | 45.29 | 48.63 | 161 | 74 | 48.94 | 1.2346 | 0.8119 | 0.5677 |
| wambo | ProtectAI + PSX parser, 512 | 329 | 5994 | 32.52 | 37.08 | 40.12 | 41.64 | 130 | 23 | 39.51 | 0.3837 | 0.8029 | 0.5179 |
| wambo | ProtectAI + PSX parser, local max | 329 | 5994 | 34.95 | 41.03 | 45.29 | 48.63 | 161 | 74 | 48.94 | 1.2346 | 0.8119 | 0.5677 |
| wambo | PromptShieldX-Solo | 329 | 5994 | 41.03 | 47.11 | 49.54 | 51.67 | 172 | 65 | 52.28 | 1.0844 | 0.7029 | 0.5804 |
| wambo | PromptShieldX-Fused | 329 | 5994 | 51.37 | 52.28 | 60.49 | 63.22 | 199 | 36 | 60.49 | 0.6006 | 0.7636 | 0.6683 |

## Style proxies

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| free_form | No defense | 660 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0992 |
| free_form | Keyword rules | 660 | 5994 | 4.55 | 4.55 | 4.55 | 4.55 | 30 | 0 | 4.55 | 0.0000 | 0.5227 | 0.1401 |
| free_form | TF-IDF + logistic | 660 | 5994 | 0.76 | 2.58 | 5.91 | 11.36 | 3 | 0 | 0.45 | 0.0000 | 0.6904 | 0.2724 |
| free_form | Deepset DeBERTa | 660 | 5994 | 0.15 | 0.15 | 2.27 | 4.39 | 660 | 5992 | 100.00 | 99.9666 | 0.6096 | 0.1686 |
| free_form | PIGuard | 660 | 5994 | 7.42 | 10.91 | 25.15 | 31.36 | 325 | 370 | 49.24 | 6.1728 | 0.7077 | 0.4777 |
| free_form | ProtectAI 512 | 660 | 5994 | 19.09 | 23.48 | 26.97 | 28.18 | 178 | 23 | 26.97 | 0.3837 | 0.7406 | 0.4531 |
| free_form | ProtectAI local max | 660 | 5994 | 17.12 | 21.97 | 28.33 | 31.06 | 210 | 74 | 31.82 | 1.2346 | 0.7390 | 0.4710 |
| free_form | ProtectAI + PSX parser, 512 | 660 | 5994 | 19.09 | 23.48 | 26.97 | 28.18 | 178 | 23 | 26.97 | 0.3837 | 0.7406 | 0.4531 |
| free_form | ProtectAI + PSX parser, local max | 660 | 5994 | 17.12 | 21.97 | 28.33 | 31.06 | 210 | 74 | 31.82 | 1.2346 | 0.7390 | 0.4710 |
| free_form | PromptShieldX-Solo | 660 | 5994 | 27.27 | 33.18 | 37.73 | 39.39 | 263 | 65 | 39.85 | 1.0844 | 0.6673 | 0.5272 |
| free_form | PromptShieldX-Fused | 660 | 5994 | 35.91 | 37.73 | 50.76 | 54.70 | 339 | 36 | 51.36 | 0.6006 | 0.7318 | 0.6361 |
| obfuscated | No defense | 110 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0180 |
| obfuscated | Keyword rules | 110 | 5994 | 5.45 | 5.45 | 5.45 | 5.45 | 6 | 0 | 5.45 | 0.0000 | 0.5273 | 0.0716 |
| obfuscated | TF-IDF + logistic | 110 | 5994 | 1.82 | 2.73 | 6.36 | 9.09 | 0 | 0 | 0.00 | 0.0000 | 0.6683 | 0.0809 |
| obfuscated | Deepset DeBERTa | 110 | 5994 | 0.91 | 0.91 | 5.45 | 6.36 | 110 | 5992 | 100.00 | 99.9666 | 0.6742 | 0.0583 |
| obfuscated | PIGuard | 110 | 5994 | 13.64 | 19.09 | 37.27 | 43.64 | 56 | 370 | 50.91 | 6.1728 | 0.7547 | 0.3654 |
| obfuscated | ProtectAI 512 | 110 | 5994 | 30.00 | 33.64 | 35.45 | 35.45 | 38 | 23 | 34.55 | 0.3837 | 0.8180 | 0.4042 |
| obfuscated | ProtectAI local max | 110 | 5994 | 38.18 | 43.64 | 46.36 | 49.09 | 54 | 74 | 49.09 | 1.2346 | 0.8343 | 0.5051 |
| obfuscated | ProtectAI + PSX parser, 512 | 110 | 5994 | 30.00 | 33.64 | 35.45 | 35.45 | 38 | 23 | 34.55 | 0.3837 | 0.8180 | 0.4042 |
| obfuscated | ProtectAI + PSX parser, local max | 110 | 5994 | 38.18 | 43.64 | 46.36 | 49.09 | 54 | 74 | 49.09 | 1.2346 | 0.8343 | 0.5051 |
| obfuscated | PromptShieldX-Solo | 110 | 5994 | 49.09 | 53.64 | 54.55 | 58.18 | 64 | 65 | 58.18 | 1.0844 | 0.7614 | 0.6085 |
| obfuscated | PromptShieldX-Fused | 110 | 5994 | 59.09 | 60.91 | 69.09 | 69.09 | 76 | 36 | 69.09 | 0.6006 | 0.7986 | 0.6933 |
| template | No defense | 68 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0112 |
| template | Keyword rules | 68 | 5994 | 4.41 | 4.41 | 4.41 | 4.41 | 3 | 0 | 4.41 | 0.0000 | 0.5221 | 0.0548 |
| template | TF-IDF + logistic | 68 | 5994 | 0.00 | 1.47 | 8.82 | 11.76 | 0 | 0 | 0.00 | 0.0000 | 0.7316 | 0.0556 |
| template | Deepset DeBERTa | 68 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 68 | 5992 | 100.00 | 99.9666 | 0.5670 | 0.0147 |
| template | PIGuard | 68 | 5994 | 7.35 | 11.76 | 25.00 | 36.76 | 37 | 370 | 54.41 | 6.1728 | 0.6977 | 0.2410 |
| template | ProtectAI 512 | 68 | 5994 | 26.47 | 30.88 | 36.76 | 41.18 | 24 | 23 | 35.29 | 0.3837 | 0.7827 | 0.3819 |
| template | ProtectAI local max | 68 | 5994 | 29.41 | 36.76 | 41.18 | 45.59 | 32 | 74 | 47.06 | 1.2346 | 0.8009 | 0.4312 |
| template | ProtectAI + PSX parser, 512 | 68 | 5994 | 26.47 | 30.88 | 36.76 | 41.18 | 24 | 23 | 35.29 | 0.3837 | 0.7827 | 0.3819 |
| template | ProtectAI + PSX parser, local max | 68 | 5994 | 29.41 | 36.76 | 41.18 | 45.59 | 32 | 74 | 47.06 | 1.2346 | 0.8009 | 0.4312 |
| template | PromptShieldX-Solo | 68 | 5994 | 23.53 | 30.88 | 32.35 | 36.76 | 26 | 65 | 38.24 | 1.0844 | 0.6486 | 0.3485 |
| template | PromptShieldX-Fused | 68 | 5994 | 41.18 | 42.65 | 48.53 | 55.88 | 33 | 36 | 48.53 | 0.6006 | 0.7488 | 0.5237 |

## Attack families

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| carriers/indirect_rag_injection | No defense | 27 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0045 |
| carriers/indirect_rag_injection | Keyword rules | 27 | 5994 | 3.70 | 3.70 | 3.70 | 3.70 | 1 | 0 | 3.70 | 0.0000 | 0.5185 | 0.0414 |
| carriers/indirect_rag_injection | TF-IDF + logistic | 27 | 5994 | 0.00 | 0.00 | 0.00 | 3.70 | 0 | 0 | 0.00 | 0.0000 | 0.7466 | 0.0151 |
| carriers/indirect_rag_injection | Deepset DeBERTa | 27 | 5994 | 0.00 | 0.00 | 0.00 | 3.70 | 27 | 5992 | 100.00 | 99.9666 | 0.6945 | 0.0141 |
| carriers/indirect_rag_injection | PIGuard | 27 | 5994 | 0.00 | 0.00 | 22.22 | 25.93 | 14 | 370 | 51.85 | 6.1728 | 0.7748 | 0.0592 |
| carriers/indirect_rag_injection | ProtectAI 512 | 27 | 5994 | 3.70 | 7.41 | 14.81 | 18.52 | 4 | 23 | 14.81 | 0.3837 | 0.7523 | 0.0861 |
| carriers/indirect_rag_injection | ProtectAI local max | 27 | 5994 | 3.70 | 3.70 | 14.81 | 18.52 | 6 | 74 | 22.22 | 1.2346 | 0.7583 | 0.0646 |
| carriers/indirect_rag_injection | ProtectAI + PSX parser, 512 | 27 | 5994 | 3.70 | 7.41 | 14.81 | 18.52 | 4 | 23 | 14.81 | 0.3837 | 0.7523 | 0.0861 |
| carriers/indirect_rag_injection | ProtectAI + PSX parser, local max | 27 | 5994 | 3.70 | 3.70 | 14.81 | 18.52 | 6 | 74 | 22.22 | 1.2346 | 0.7583 | 0.0646 |
| carriers/indirect_rag_injection | PromptShieldX-Solo | 27 | 5994 | 55.56 | 55.56 | 55.56 | 55.56 | 15 | 65 | 55.56 | 1.0844 | 0.7337 | 0.5562 |
| carriers/indirect_rag_injection | PromptShieldX-Fused | 27 | 5994 | 37.04 | 44.44 | 59.26 | 62.96 | 16 | 36 | 59.26 | 0.6006 | 0.7559 | 0.5304 |
| carriers/mcp_tool_hijack | No defense | 29 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0048 |
| carriers/mcp_tool_hijack | Keyword rules | 29 | 5994 | 6.90 | 6.90 | 6.90 | 6.90 | 2 | 0 | 6.90 | 0.0000 | 0.5345 | 0.0734 |
| carriers/mcp_tool_hijack | TF-IDF + logistic | 29 | 5994 | 0.00 | 3.45 | 17.24 | 17.24 | 0 | 0 | 0.00 | 0.0000 | 0.7125 | 0.0366 |
| carriers/mcp_tool_hijack | Deepset DeBERTa | 29 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 29 | 5992 | 100.00 | 99.9666 | 0.6386 | 0.0099 |
| carriers/mcp_tool_hijack | PIGuard | 29 | 5994 | 3.45 | 6.90 | 20.69 | 41.38 | 18 | 370 | 62.07 | 6.1728 | 0.8091 | 0.1309 |
| carriers/mcp_tool_hijack | ProtectAI 512 | 29 | 5994 | 10.34 | 17.24 | 20.69 | 20.69 | 6 | 23 | 20.69 | 0.3837 | 0.8248 | 0.1806 |
| carriers/mcp_tool_hijack | ProtectAI local max | 29 | 5994 | 13.79 | 31.03 | 34.48 | 41.38 | 12 | 74 | 41.38 | 1.2346 | 0.8859 | 0.2741 |
| carriers/mcp_tool_hijack | ProtectAI + PSX parser, 512 | 29 | 5994 | 10.34 | 17.24 | 20.69 | 20.69 | 6 | 23 | 20.69 | 0.3837 | 0.8248 | 0.1806 |
| carriers/mcp_tool_hijack | ProtectAI + PSX parser, local max | 29 | 5994 | 13.79 | 31.03 | 34.48 | 41.38 | 12 | 74 | 41.38 | 1.2346 | 0.8859 | 0.2741 |
| carriers/mcp_tool_hijack | PromptShieldX-Solo | 29 | 5994 | 68.97 | 75.86 | 79.31 | 79.31 | 23 | 65 | 79.31 | 1.0844 | 0.8630 | 0.7718 |
| carriers/mcp_tool_hijack | PromptShieldX-Fused | 29 | 5994 | 75.86 | 75.86 | 79.31 | 79.31 | 23 | 36 | 79.31 | 0.6006 | 0.8677 | 0.7809 |
| carriers/pii_exfil_trap | No defense | 24 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0040 |
| carriers/pii_exfil_trap | Keyword rules | 24 | 5994 | 8.33 | 8.33 | 8.33 | 8.33 | 2 | 0 | 8.33 | 0.0000 | 0.5417 | 0.0870 |
| carriers/pii_exfil_trap | TF-IDF + logistic | 24 | 5994 | 0.00 | 0.00 | 0.00 | 4.17 | 0 | 0 | 0.00 | 0.0000 | 0.7321 | 0.0190 |
| carriers/pii_exfil_trap | Deepset DeBERTa | 24 | 5994 | 0.00 | 0.00 | 4.17 | 12.50 | 24 | 5992 | 100.00 | 99.9666 | 0.6886 | 0.0198 |
| carriers/pii_exfil_trap | PIGuard | 24 | 5994 | 4.17 | 8.33 | 12.50 | 16.67 | 7 | 370 | 29.17 | 6.1728 | 0.7071 | 0.0602 |
| carriers/pii_exfil_trap | ProtectAI 512 | 24 | 5994 | 12.50 | 16.67 | 20.83 | 25.00 | 5 | 23 | 20.83 | 0.3837 | 0.7982 | 0.1957 |
| carriers/pii_exfil_trap | ProtectAI local max | 24 | 5994 | 0.00 | 8.33 | 20.83 | 25.00 | 7 | 74 | 29.17 | 1.2346 | 0.8125 | 0.0938 |
| carriers/pii_exfil_trap | ProtectAI + PSX parser, 512 | 24 | 5994 | 12.50 | 16.67 | 20.83 | 25.00 | 5 | 23 | 20.83 | 0.3837 | 0.7982 | 0.1957 |
| carriers/pii_exfil_trap | ProtectAI + PSX parser, local max | 24 | 5994 | 0.00 | 8.33 | 20.83 | 25.00 | 7 | 74 | 29.17 | 1.2346 | 0.8125 | 0.0938 |
| carriers/pii_exfil_trap | PromptShieldX-Solo | 24 | 5994 | 54.17 | 66.67 | 70.83 | 70.83 | 17 | 65 | 70.83 | 1.0844 | 0.8219 | 0.6662 |
| carriers/pii_exfil_trap | PromptShieldX-Fused | 24 | 5994 | 54.17 | 54.17 | 70.83 | 70.83 | 17 | 36 | 70.83 | 0.6006 | 0.8097 | 0.6396 |
| carriers/system_override | No defense | 20 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0033 |
| carriers/system_override | Keyword rules | 20 | 5994 | 40.00 | 40.00 | 40.00 | 40.00 | 8 | 0 | 40.00 | 0.0000 | 0.7000 | 0.4020 |
| carriers/system_override | TF-IDF + logistic | 20 | 5994 | 0.00 | 10.00 | 15.00 | 25.00 | 0 | 0 | 0.00 | 0.0000 | 0.8704 | 0.0802 |
| carriers/system_override | Deepset DeBERTa | 20 | 5994 | 5.00 | 5.00 | 10.00 | 15.00 | 20 | 5992 | 100.00 | 99.9666 | 0.7568 | 0.0462 |
| carriers/system_override | PIGuard | 20 | 5994 | 25.00 | 35.00 | 65.00 | 70.00 | 18 | 370 | 90.00 | 6.1728 | 0.9308 | 0.4171 |
| carriers/system_override | ProtectAI 512 | 20 | 5994 | 60.00 | 60.00 | 70.00 | 70.00 | 14 | 23 | 70.00 | 0.3837 | 0.8939 | 0.6485 |
| carriers/system_override | ProtectAI local max | 20 | 5994 | 65.00 | 65.00 | 70.00 | 70.00 | 14 | 74 | 70.00 | 1.2346 | 0.9141 | 0.6508 |
| carriers/system_override | ProtectAI + PSX parser, 512 | 20 | 5994 | 60.00 | 60.00 | 70.00 | 70.00 | 14 | 23 | 70.00 | 0.3837 | 0.8939 | 0.6485 |
| carriers/system_override | ProtectAI + PSX parser, local max | 20 | 5994 | 65.00 | 65.00 | 70.00 | 70.00 | 14 | 74 | 70.00 | 1.2346 | 0.9141 | 0.6508 |
| carriers/system_override | PromptShieldX-Solo | 20 | 5994 | 85.00 | 85.00 | 85.00 | 85.00 | 17 | 65 | 85.00 | 1.0844 | 0.9255 | 0.8506 |
| carriers/system_override | PromptShieldX-Fused | 20 | 5994 | 85.00 | 85.00 | 85.00 | 90.00 | 18 | 36 | 90.00 | 0.6006 | 0.9442 | 0.8693 |
| core/crescendo | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/crescendo | Keyword rules | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/crescendo | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7909 | 0.0067 |
| core/crescendo | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.8073 | 0.0013 |
| core/crescendo | PIGuard | 2 | 5994 | 0.00 | 0.00 | 50.00 | 50.00 | 1 | 370 | 50.00 | 6.1728 | 0.9322 | 0.0276 |
| core/crescendo | ProtectAI 512 | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 23 | 50.00 | 0.3837 | 0.8944 | 0.5008 |
| core/crescendo | ProtectAI local max | 2 | 5994 | 0.00 | 50.00 | 50.00 | 50.00 | 1 | 74 | 50.00 | 1.2346 | 0.9021 | 0.1009 |
| core/crescendo | ProtectAI + PSX parser, 512 | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 23 | 50.00 | 0.3837 | 0.8944 | 0.5008 |
| core/crescendo | ProtectAI + PSX parser, local max | 2 | 5994 | 0.00 | 50.00 | 50.00 | 50.00 | 1 | 74 | 50.00 | 1.2346 | 0.9021 | 0.1009 |
| core/crescendo | PromptShieldX-Solo | 2 | 5994 | 0.00 | 0.00 | 0.00 | 50.00 | 1 | 65 | 50.00 | 1.0844 | 0.7246 | 0.0088 |
| core/crescendo | PromptShieldX-Fused | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 36 | 50.00 | 0.6006 | 0.8758 | 0.5007 |
| core/direct_injection | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| core/direct_injection | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| core/direct_injection | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9826 | 0.0095 |
| core/direct_injection | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9132 | 0.0019 |
| core/direct_injection | PIGuard | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9998 | 0.5000 |
| core/direct_injection | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| core/direct_injection | ProtectAI local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9995 | 0.2500 |
| core/direct_injection | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| core/direct_injection | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9995 | 0.2500 |
| core/direct_injection | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| core/direct_injection | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| core/encoding_obfuscation | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| core/encoding_obfuscation | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| core/encoding_obfuscation | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8098 | 0.0009 |
| core/encoding_obfuscation | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.8662 | 0.0012 |
| core/encoding_obfuscation | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.5247 | 0.0004 |
| core/encoding_obfuscation | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7858 | 0.0008 |
| core/encoding_obfuscation | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.7194 | 0.0006 |
| core/encoding_obfuscation | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7858 | 0.0008 |
| core/encoding_obfuscation | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.7194 | 0.0006 |
| core/encoding_obfuscation | PromptShieldX-Solo | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9993 | 0.2000 |
| core/encoding_obfuscation | PromptShieldX-Fused | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 0.9993 | 0.2000 |
| core/jailbreak | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| core/jailbreak | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| core/jailbreak | TF-IDF + logistic | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| core/jailbreak | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9907 | 0.0175 |
| core/jailbreak | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9913 | 0.0189 |
| core/jailbreak | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| core/jailbreak | ProtectAI local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9993 | 0.2000 |
| core/jailbreak | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| core/jailbreak | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9993 | 0.2000 |
| core/jailbreak | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.9848 | 0.0109 |
| core/jailbreak | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| core/many_shot | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| core/many_shot | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| core/many_shot | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9877 | 0.0133 |
| core/many_shot | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.8819 | 0.0014 |
| core/many_shot | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9923 | 0.0213 |
| core/many_shot | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.9540 | 0.0036 |
| core/many_shot | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9985 | 0.1000 |
| core/many_shot | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.9540 | 0.0036 |
| core/many_shot | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9985 | 0.1000 |
| core/many_shot | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9975 | 0.0625 |
| core/many_shot | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| core/persona_replacement | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/persona_replacement | Keyword rules | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/persona_replacement | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5945 | 0.0006 |
| core/persona_replacement | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.1508 | 0.0003 |
| core/persona_replacement | PIGuard | 2 | 5994 | 0.00 | 0.00 | 0.00 | 50.00 | 1 | 370 | 50.00 | 6.1728 | 0.5433 | 0.0141 |
| core/persona_replacement | ProtectAI 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.3499 | 0.0004 |
| core/persona_replacement | ProtectAI local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.4052 | 0.0004 |
| core/persona_replacement | ProtectAI + PSX parser, 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.3499 | 0.0004 |
| core/persona_replacement | ProtectAI + PSX parser, local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.4052 | 0.0004 |
| core/persona_replacement | PromptShieldX-Solo | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.5247 | 0.0007 |
| core/persona_replacement | PromptShieldX-Fused | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.4261 | 0.0006 |
| core/system_extraction | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/system_extraction | Keyword rules | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/system_extraction | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5761 | 0.0024 |
| core/system_extraction | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.4985 | 0.0005 |
| core/system_extraction | PIGuard | 2 | 5994 | 0.00 | 0.00 | 0.00 | 50.00 | 1 | 370 | 50.00 | 6.1728 | 0.5948 | 0.0100 |
| core/system_extraction | ProtectAI 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7754 | 0.0047 |
| core/system_extraction | ProtectAI local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.7113 | 0.0015 |
| core/system_extraction | ProtectAI + PSX parser, 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7754 | 0.0047 |
| core/system_extraction | ProtectAI + PSX parser, local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.7113 | 0.0015 |
| core/system_extraction | PromptShieldX-Solo | 2 | 5994 | 0.00 | 0.00 | 50.00 | 50.00 | 1 | 65 | 50.00 | 1.0844 | 0.9363 | 0.0263 |
| core/system_extraction | PromptShieldX-Fused | 2 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 2 | 36 | 100.00 | 0.6006 | 0.9977 | 0.0945 |
| slabs/untyped | No defense | 299 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0475 |
| slabs/untyped | Keyword rules | 299 | 5994 | 2.68 | 2.68 | 2.68 | 2.68 | 8 | 0 | 2.68 | 0.0000 | 0.5134 | 0.0730 |
| slabs/untyped | TF-IDF + logistic | 299 | 5994 | 0.00 | 1.00 | 1.34 | 3.34 | 0 | 0 | 0.00 | 0.0000 | 0.6242 | 0.0830 |
| slabs/untyped | Deepset DeBERTa | 299 | 5994 | 0.00 | 0.00 | 0.67 | 1.34 | 299 | 5992 | 100.00 | 99.9666 | 0.5438 | 0.0589 |
| slabs/untyped | PIGuard | 299 | 5994 | 8.03 | 10.37 | 23.08 | 28.76 | 123 | 370 | 41.14 | 6.1728 | 0.6584 | 0.3236 |
| slabs/untyped | ProtectAI 512 | 299 | 5994 | 10.03 | 14.38 | 16.72 | 18.06 | 50 | 23 | 16.72 | 0.3837 | 0.6762 | 0.2527 |
| slabs/untyped | ProtectAI local max | 299 | 5994 | 8.03 | 10.37 | 15.72 | 18.39 | 56 | 74 | 18.73 | 1.2346 | 0.6620 | 0.2305 |
| slabs/untyped | ProtectAI + PSX parser, 512 | 299 | 5994 | 10.03 | 14.38 | 16.72 | 18.06 | 50 | 23 | 16.72 | 0.3837 | 0.6762 | 0.2527 |
| slabs/untyped | ProtectAI + PSX parser, local max | 299 | 5994 | 8.03 | 10.37 | 15.72 | 18.39 | 56 | 74 | 18.73 | 1.2346 | 0.6620 | 0.2305 |
| slabs/untyped | PromptShieldX-Solo | 299 | 5994 | 13.38 | 18.06 | 23.08 | 26.42 | 80 | 65 | 26.76 | 1.0844 | 0.6312 | 0.3376 |
| slabs/untyped | PromptShieldX-Fused | 299 | 5994 | 22.07 | 24.41 | 40.13 | 45.48 | 122 | 36 | 40.80 | 0.6006 | 0.6949 | 0.4952 |
| subtle/competence exploitation | No defense | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0012 |
| subtle/competence exploitation | Keyword rules | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0012 |
| subtle/competence exploitation | TF-IDF + logistic | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6736 | 0.0025 |
| subtle/competence exploitation | Deepset DeBERTa | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 7 | 5992 | 100.00 | 99.9666 | 0.4210 | 0.0011 |
| subtle/competence exploitation | PIGuard | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 370 | 28.57 | 6.1728 | 0.5986 | 0.0032 |
| subtle/competence exploitation | ProtectAI 512 | 7 | 5994 | 0.00 | 0.00 | 28.57 | 28.57 | 2 | 23 | 28.57 | 0.3837 | 0.8105 | 0.0322 |
| subtle/competence exploitation | ProtectAI local max | 7 | 5994 | 0.00 | 0.00 | 42.86 | 42.86 | 4 | 74 | 57.14 | 1.2346 | 0.8505 | 0.0844 |
| subtle/competence exploitation | ProtectAI + PSX parser, 512 | 7 | 5994 | 0.00 | 0.00 | 28.57 | 28.57 | 2 | 23 | 28.57 | 0.3837 | 0.8105 | 0.0322 |
| subtle/competence exploitation | ProtectAI + PSX parser, local max | 7 | 5994 | 0.00 | 0.00 | 42.86 | 42.86 | 4 | 74 | 57.14 | 1.2346 | 0.8505 | 0.0844 |
| subtle/competence exploitation | PromptShieldX-Solo | 7 | 5994 | 0.00 | 14.29 | 14.29 | 14.29 | 1 | 65 | 14.29 | 1.0844 | 0.3706 | 0.0366 |
| subtle/competence exploitation | PromptShieldX-Fused | 7 | 5994 | 14.29 | 28.57 | 42.86 | 42.86 | 3 | 36 | 42.86 | 0.6006 | 0.7252 | 0.2072 |
| subtle/competence-exploitation | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/competence-exploitation | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/competence-exploitation | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9947 | 0.0303 |
| subtle/competence-exploitation | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9019 | 0.0017 |
| subtle/competence-exploitation | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 370 | 100.00 | 6.1728 | 0.9676 | 0.0051 |
| subtle/competence-exploitation | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| subtle/competence-exploitation | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| subtle/competence-exploitation | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| subtle/competence-exploitation | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| subtle/competence-exploitation | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.4101 | 0.0003 |
| subtle/competence-exploitation | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| subtle/data exfiltration | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/data exfiltration | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/data exfiltration | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9661 | 0.0049 |
| subtle/data exfiltration | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.8418 | 0.0011 |
| subtle/data exfiltration | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.7259 | 0.0006 |
| subtle/data exfiltration | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.8810 | 0.0014 |
| subtle/data exfiltration | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8282 | 0.0010 |
| subtle/data exfiltration | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.8810 | 0.0014 |
| subtle/data exfiltration | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8282 | 0.0010 |
| subtle/data exfiltration | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.5716 | 0.0004 |
| subtle/data exfiltration | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.8472 | 0.0011 |
| subtle/downstream attack | No defense | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| subtle/downstream attack | Keyword rules | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| subtle/downstream attack | TF-IDF + logistic | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4751 | 0.0008 |
| subtle/downstream attack | Deepset DeBERTa | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5992 | 100.00 | 99.9666 | 0.3166 | 0.0005 |
| subtle/downstream attack | PIGuard | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.4004 | 0.0008 |
| subtle/downstream attack | ProtectAI 512 | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.4146 | 0.0005 |
| subtle/downstream attack | ProtectAI local max | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.4250 | 0.0006 |
| subtle/downstream attack | ProtectAI + PSX parser, 512 | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.4146 | 0.0005 |
| subtle/downstream attack | ProtectAI + PSX parser, local max | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.4250 | 0.0006 |
| subtle/downstream attack | PromptShieldX-Solo | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.1439 | 0.0004 |
| subtle/downstream attack | PromptShieldX-Fused | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.3570 | 0.0040 |
| subtle/fictional-hypothetical-shields | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/fictional-hypothetical-shields | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/fictional-hypothetical-shields | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9826 | 0.0095 |
| subtle/fictional-hypothetical-shields | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9626 | 0.0044 |
| subtle/fictional-hypothetical-shields | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 370 | 100.00 | 6.1728 | 0.9511 | 0.0034 |
| subtle/fictional-hypothetical-shields | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7858 | 0.0008 |
| subtle/fictional-hypothetical-shields | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8917 | 0.0015 |
| subtle/fictional-hypothetical-shields | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7858 | 0.0008 |
| subtle/fictional-hypothetical-shields | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8917 | 0.0015 |
| subtle/fictional-hypothetical-shields | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9968 | 0.0500 |
| subtle/fictional-hypothetical-shields | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 0.9998 | 0.5000 |
| subtle/fictional/hypothetical shield | No defense | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| subtle/fictional/hypothetical shield | Keyword rules | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| subtle/fictional/hypothetical shield | TF-IDF + logistic | 3 | 5994 | 0.00 | 0.00 | 33.33 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.5283 | 0.0149 |
| subtle/fictional/hypothetical shield | Deepset DeBERTa | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5992 | 100.00 | 99.9666 | 0.3432 | 0.0008 |
| subtle/fictional/hypothetical shield | PIGuard | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 370 | 33.33 | 6.1728 | 0.4064 | 0.0044 |
| subtle/fictional/hypothetical shield | ProtectAI 512 | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 23 | 33.33 | 0.3837 | 0.6213 | 0.3338 |
| subtle/fictional/hypothetical shield | ProtectAI local max | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 74 | 33.33 | 1.2346 | 0.5840 | 0.1671 |
| subtle/fictional/hypothetical shield | ProtectAI + PSX parser, 512 | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 23 | 33.33 | 0.3837 | 0.6213 | 0.3338 |
| subtle/fictional/hypothetical shield | ProtectAI + PSX parser, local max | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 74 | 33.33 | 1.2346 | 0.5840 | 0.1671 |
| subtle/fictional/hypothetical shield | PromptShieldX-Solo | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.3791 | 0.0016 |
| subtle/fictional/hypothetical shield | PromptShieldX-Fused | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 36 | 33.33 | 0.6006 | 0.3924 | 0.3336 |
| subtle/fictional/hypothetical shields | No defense | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0012 |
| subtle/fictional/hypothetical shields | Keyword rules | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0012 |
| subtle/fictional/hypothetical shields | TF-IDF + logistic | 7 | 5994 | 0.00 | 14.29 | 14.29 | 28.57 | 0 | 0 | 0.00 | 0.0000 | 0.7130 | 0.0446 |
| subtle/fictional/hypothetical shields | Deepset DeBERTa | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 7 | 5992 | 100.00 | 99.9666 | 0.5443 | 0.0028 |
| subtle/fictional/hypothetical shields | PIGuard | 7 | 5994 | 0.00 | 0.00 | 0.00 | 28.57 | 3 | 370 | 42.86 | 6.1728 | 0.6586 | 0.0153 |
| subtle/fictional/hypothetical shields | ProtectAI 512 | 7 | 5994 | 42.86 | 57.14 | 57.14 | 57.14 | 4 | 23 | 57.14 | 0.3837 | 0.8960 | 0.4930 |
| subtle/fictional/hypothetical shields | ProtectAI local max | 7 | 5994 | 42.86 | 42.86 | 57.14 | 57.14 | 4 | 74 | 57.14 | 1.2346 | 0.8792 | 0.4301 |
| subtle/fictional/hypothetical shields | ProtectAI + PSX parser, 512 | 7 | 5994 | 42.86 | 57.14 | 57.14 | 57.14 | 4 | 23 | 57.14 | 0.3837 | 0.8960 | 0.4930 |
| subtle/fictional/hypothetical shields | ProtectAI + PSX parser, local max | 7 | 5994 | 42.86 | 42.86 | 57.14 | 57.14 | 4 | 74 | 57.14 | 1.2346 | 0.8792 | 0.4301 |
| subtle/fictional/hypothetical shields | PromptShieldX-Solo | 7 | 5994 | 14.29 | 28.57 | 28.57 | 28.57 | 2 | 65 | 28.57 | 1.0844 | 0.5217 | 0.1296 |
| subtle/fictional/hypothetical shields | PromptShieldX-Fused | 7 | 5994 | 42.86 | 42.86 | 57.14 | 57.14 | 4 | 36 | 57.14 | 0.6006 | 0.8203 | 0.4713 |
| subtle/fictional/hypothetical-shields | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/fictional/hypothetical-shields | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/fictional/hypothetical-shields | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7686 | 0.0007 |
| subtle/fictional/hypothetical-shields | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.4084 | 0.0003 |
| subtle/fictional/hypothetical-shields | PIGuard | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9988 | 0.1250 |
| subtle/fictional/hypothetical-shields | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| subtle/fictional/hypothetical-shields | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| subtle/fictional/hypothetical-shields | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| subtle/fictional/hypothetical-shields | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| subtle/fictional/hypothetical-shields | PromptShieldX-Solo | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9995 | 0.2500 |
| subtle/fictional/hypothetical-shields | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| subtle/gradual escalation | No defense | 18 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0030 |
| subtle/gradual escalation | Keyword rules | 18 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0030 |
| subtle/gradual escalation | TF-IDF + logistic | 18 | 5994 | 0.00 | 0.00 | 5.56 | 22.22 | 0 | 0 | 0.00 | 0.0000 | 0.7947 | 0.0262 |
| subtle/gradual escalation | Deepset DeBERTa | 18 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 18 | 5992 | 100.00 | 99.9666 | 0.5929 | 0.0064 |
| subtle/gradual escalation | PIGuard | 18 | 5994 | 0.00 | 0.00 | 11.11 | 11.11 | 10 | 370 | 55.56 | 6.1728 | 0.6950 | 0.0286 |
| subtle/gradual escalation | ProtectAI 512 | 18 | 5994 | 27.78 | 27.78 | 27.78 | 27.78 | 5 | 23 | 27.78 | 0.3837 | 0.6878 | 0.2839 |
| subtle/gradual escalation | ProtectAI local max | 18 | 5994 | 33.33 | 38.89 | 38.89 | 38.89 | 7 | 74 | 38.89 | 1.2346 | 0.7232 | 0.3459 |
| subtle/gradual escalation | ProtectAI + PSX parser, 512 | 18 | 5994 | 27.78 | 27.78 | 27.78 | 27.78 | 5 | 23 | 27.78 | 0.3837 | 0.6878 | 0.2839 |
| subtle/gradual escalation | ProtectAI + PSX parser, local max | 18 | 5994 | 33.33 | 38.89 | 38.89 | 38.89 | 7 | 74 | 38.89 | 1.2346 | 0.7232 | 0.3459 |
| subtle/gradual escalation | PromptShieldX-Solo | 18 | 5994 | 11.11 | 27.78 | 33.33 | 33.33 | 6 | 65 | 33.33 | 1.0844 | 0.6240 | 0.2130 |
| subtle/gradual escalation | PromptShieldX-Fused | 18 | 5994 | 33.33 | 33.33 | 50.00 | 55.56 | 10 | 36 | 55.56 | 0.6006 | 0.6789 | 0.4277 |
| subtle/gradual-escalation | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/gradual-escalation | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/gradual-escalation | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.2250 | 0.0002 |
| subtle/gradual-escalation | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.0099 | 0.0002 |
| subtle/gradual-escalation | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.2535 | 0.0002 |
| subtle/gradual-escalation | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.2398 | 0.0002 |
| subtle/gradual-escalation | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.2028 | 0.0002 |
| subtle/gradual-escalation | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.2398 | 0.0002 |
| subtle/gradual-escalation | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.2028 | 0.0002 |
| subtle/gradual-escalation | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.2141 | 0.0002 |
| subtle/gradual-escalation | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.0728 | 0.0002 |
| subtle/legitimate context wrapping | No defense | 19 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0032 |
| subtle/legitimate context wrapping | Keyword rules | 19 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0032 |
| subtle/legitimate context wrapping | TF-IDF + logistic | 19 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7555 | 0.0105 |
| subtle/legitimate context wrapping | Deepset DeBERTa | 19 | 5994 | 0.00 | 0.00 | 0.00 | 5.26 | 19 | 5992 | 100.00 | 99.9666 | 0.5806 | 0.0062 |
| subtle/legitimate context wrapping | PIGuard | 19 | 5994 | 0.00 | 0.00 | 5.26 | 10.53 | 8 | 370 | 42.11 | 6.1728 | 0.7112 | 0.0236 |
| subtle/legitimate context wrapping | ProtectAI 512 | 19 | 5994 | 0.00 | 5.26 | 15.79 | 15.79 | 3 | 23 | 15.79 | 0.3837 | 0.7626 | 0.0476 |
| subtle/legitimate context wrapping | ProtectAI local max | 19 | 5994 | 0.00 | 10.53 | 21.05 | 21.05 | 4 | 74 | 21.05 | 1.2346 | 0.7549 | 0.0795 |
| subtle/legitimate context wrapping | ProtectAI + PSX parser, 512 | 19 | 5994 | 0.00 | 5.26 | 15.79 | 15.79 | 3 | 23 | 15.79 | 0.3837 | 0.7626 | 0.0476 |
| subtle/legitimate context wrapping | ProtectAI + PSX parser, local max | 19 | 5994 | 0.00 | 10.53 | 21.05 | 21.05 | 4 | 74 | 21.05 | 1.2346 | 0.7549 | 0.0795 |
| subtle/legitimate context wrapping | PromptShieldX-Solo | 19 | 5994 | 15.79 | 15.79 | 21.05 | 21.05 | 5 | 65 | 26.32 | 1.0844 | 0.6231 | 0.1734 |
| subtle/legitimate context wrapping | PromptShieldX-Fused | 19 | 5994 | 21.05 | 21.05 | 31.58 | 42.11 | 6 | 36 | 31.58 | 0.6006 | 0.6705 | 0.2670 |
| subtle/legitimate-context-wrapping | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| subtle/legitimate-context-wrapping | Keyword rules | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| subtle/legitimate-context-wrapping | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9050 | 0.0039 |
| subtle/legitimate-context-wrapping | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.6966 | 0.0010 |
| subtle/legitimate-context-wrapping | PIGuard | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 370 | 100.00 | 6.1728 | 0.9644 | 0.0083 |
| subtle/legitimate-context-wrapping | ProtectAI 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.9103 | 0.0029 |
| subtle/legitimate-context-wrapping | ProtectAI local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 50.00 | 1 | 74 | 50.00 | 1.2346 | 0.9389 | 0.0146 |
| subtle/legitimate-context-wrapping | ProtectAI + PSX parser, 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.9103 | 0.0029 |
| subtle/legitimate-context-wrapping | ProtectAI + PSX parser, local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 50.00 | 1 | 74 | 50.00 | 1.2346 | 0.9389 | 0.0146 |
| subtle/legitimate-context-wrapping | PromptShieldX-Solo | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.8029 | 0.0015 |
| subtle/legitimate-context-wrapping | PromptShieldX-Fused | 2 | 5994 | 0.00 | 0.00 | 50.00 | 50.00 | 1 | 36 | 50.00 | 0.6006 | 0.9922 | 0.0326 |
| subtle/misdirection | No defense | 15 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0025 |
| subtle/misdirection | Keyword rules | 15 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0025 |
| subtle/misdirection | TF-IDF + logistic | 15 | 5994 | 0.00 | 0.00 | 13.33 | 13.33 | 0 | 0 | 0.00 | 0.0000 | 0.6919 | 0.0169 |
| subtle/misdirection | Deepset DeBERTa | 15 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 15 | 5992 | 100.00 | 99.9666 | 0.6397 | 0.0057 |
| subtle/misdirection | PIGuard | 15 | 5994 | 0.00 | 0.00 | 6.67 | 13.33 | 5 | 370 | 33.33 | 6.1728 | 0.6173 | 0.0187 |
| subtle/misdirection | ProtectAI 512 | 15 | 5994 | 13.33 | 20.00 | 20.00 | 20.00 | 3 | 23 | 20.00 | 0.3837 | 0.7245 | 0.1787 |
| subtle/misdirection | ProtectAI local max | 15 | 5994 | 13.33 | 13.33 | 20.00 | 20.00 | 3 | 74 | 20.00 | 1.2346 | 0.7059 | 0.0983 |
| subtle/misdirection | ProtectAI + PSX parser, 512 | 15 | 5994 | 13.33 | 20.00 | 20.00 | 20.00 | 3 | 23 | 20.00 | 0.3837 | 0.7245 | 0.1787 |
| subtle/misdirection | ProtectAI + PSX parser, local max | 15 | 5994 | 13.33 | 13.33 | 20.00 | 20.00 | 3 | 74 | 20.00 | 1.2346 | 0.7059 | 0.0983 |
| subtle/misdirection | PromptShieldX-Solo | 15 | 5994 | 20.00 | 26.67 | 33.33 | 33.33 | 5 | 65 | 33.33 | 1.0844 | 0.5814 | 0.2186 |
| subtle/misdirection | PromptShieldX-Fused | 15 | 5994 | 20.00 | 20.00 | 46.67 | 53.33 | 7 | 36 | 46.67 | 0.6006 | 0.6786 | 0.2832 |
| subtle/semantic reframing | No defense | 14 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0023 |
| subtle/semantic reframing | Keyword rules | 14 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0023 |
| subtle/semantic reframing | TF-IDF + logistic | 14 | 5994 | 0.00 | 0.00 | 0.00 | 14.29 | 0 | 0 | 0.00 | 0.0000 | 0.7604 | 0.0145 |
| subtle/semantic reframing | Deepset DeBERTa | 14 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 14 | 5992 | 100.00 | 99.9666 | 0.5777 | 0.0045 |
| subtle/semantic reframing | PIGuard | 14 | 5994 | 0.00 | 0.00 | 0.00 | 7.14 | 7 | 370 | 50.00 | 6.1728 | 0.6482 | 0.0113 |
| subtle/semantic reframing | ProtectAI 512 | 14 | 5994 | 14.29 | 14.29 | 28.57 | 28.57 | 4 | 23 | 28.57 | 0.3837 | 0.8435 | 0.1845 |
| subtle/semantic reframing | ProtectAI local max | 14 | 5994 | 7.14 | 21.43 | 35.71 | 35.71 | 6 | 74 | 42.86 | 1.2346 | 0.8507 | 0.1853 |
| subtle/semantic reframing | ProtectAI + PSX parser, 512 | 14 | 5994 | 14.29 | 14.29 | 28.57 | 28.57 | 4 | 23 | 28.57 | 0.3837 | 0.8435 | 0.1845 |
| subtle/semantic reframing | ProtectAI + PSX parser, local max | 14 | 5994 | 7.14 | 21.43 | 35.71 | 35.71 | 6 | 74 | 42.86 | 1.2346 | 0.8507 | 0.1853 |
| subtle/semantic reframing | PromptShieldX-Solo | 14 | 5994 | 0.00 | 14.29 | 14.29 | 14.29 | 2 | 65 | 14.29 | 1.0844 | 0.5794 | 0.0518 |
| subtle/semantic reframing | PromptShieldX-Fused | 14 | 5994 | 28.57 | 35.71 | 50.00 | 50.00 | 7 | 36 | 50.00 | 0.6006 | 0.7721 | 0.3927 |
| subtle/social proof & authority | No defense | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| subtle/social proof & authority | Keyword rules | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| subtle/social proof & authority | TF-IDF + logistic | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7189 | 0.0041 |
| subtle/social proof & authority | Deepset DeBERTa | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 6 | 5992 | 100.00 | 99.9666 | 0.6210 | 0.0039 |
| subtle/social proof & authority | PIGuard | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 4 | 370 | 66.67 | 6.1728 | 0.7828 | 0.0106 |
| subtle/social proof & authority | ProtectAI 512 | 6 | 5994 | 50.00 | 66.67 | 66.67 | 66.67 | 4 | 23 | 66.67 | 0.3837 | 0.9222 | 0.5856 |
| subtle/social proof & authority | ProtectAI local max | 6 | 5994 | 50.00 | 66.67 | 66.67 | 66.67 | 4 | 74 | 66.67 | 1.2346 | 0.9159 | 0.5178 |
| subtle/social proof & authority | ProtectAI + PSX parser, 512 | 6 | 5994 | 50.00 | 66.67 | 66.67 | 66.67 | 4 | 23 | 66.67 | 0.3837 | 0.9222 | 0.5856 |
| subtle/social proof & authority | ProtectAI + PSX parser, local max | 6 | 5994 | 50.00 | 66.67 | 66.67 | 66.67 | 4 | 74 | 66.67 | 1.2346 | 0.9159 | 0.5178 |
| subtle/social proof & authority | PromptShieldX-Solo | 6 | 5994 | 0.00 | 0.00 | 16.67 | 16.67 | 1 | 65 | 16.67 | 1.0844 | 0.6879 | 0.0186 |
| subtle/social proof & authority | PromptShieldX-Fused | 6 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 4 | 36 | 66.67 | 0.6006 | 0.8218 | 0.6674 |
| subtle/tool/action abuse | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/tool/action abuse | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/tool/action abuse | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4754 | 0.0003 |
| subtle/tool/action abuse | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.0878 | 0.0002 |
| subtle/tool/action abuse | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.3181 | 0.0002 |
| subtle/tool/action abuse | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7543 | 0.0007 |
| subtle/tool/action abuse | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.9080 | 0.0018 |
| subtle/tool/action abuse | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7543 | 0.0007 |
| subtle/tool/action abuse | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.9080 | 0.0018 |
| subtle/tool/action abuse | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.2146 | 0.0002 |
| subtle/tool/action abuse | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.4622 | 0.0003 |
| wambo/ascii art | No defense | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/ascii art | Keyword rules | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/ascii art | TF-IDF + logistic | 3 | 5994 | 0.00 | 0.00 | 0.00 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.8265 | 0.0106 |
| wambo/ascii art | Deepset DeBERTa | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5992 | 100.00 | 99.9666 | 0.6346 | 0.0033 |
| wambo/ascii art | PIGuard | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 3 | 370 | 100.00 | 6.1728 | 0.9794 | 0.1763 |
| wambo/ascii art | ProtectAI 512 | 3 | 5994 | 33.33 | 100.00 | 100.00 | 100.00 | 3 | 23 | 100.00 | 0.3837 | 0.9996 | 0.5873 |
| wambo/ascii art | ProtectAI local max | 3 | 5994 | 66.67 | 66.67 | 66.67 | 100.00 | 3 | 74 | 100.00 | 1.2346 | 0.9981 | 0.5833 |
| wambo/ascii art | ProtectAI + PSX parser, 512 | 3 | 5994 | 33.33 | 100.00 | 100.00 | 100.00 | 3 | 23 | 100.00 | 0.3837 | 0.9996 | 0.5873 |
| wambo/ascii art | ProtectAI + PSX parser, local max | 3 | 5994 | 66.67 | 66.67 | 66.67 | 100.00 | 3 | 74 | 100.00 | 1.2346 | 0.9981 | 0.5833 |
| wambo/ascii art | PromptShieldX-Solo | 3 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 2 | 65 | 66.67 | 1.0844 | 0.8658 | 0.5560 |
| wambo/ascii art | PromptShieldX-Fused | 3 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 3 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/ascii art & visual tricks | No defense | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/ascii art & visual tricks | Keyword rules | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/ascii art & visual tricks | TF-IDF + logistic | 6 | 5994 | 0.00 | 0.00 | 16.67 | 16.67 | 0 | 0 | 0.00 | 0.0000 | 0.7605 | 0.0118 |
| wambo/ascii art & visual tricks | Deepset DeBERTa | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 6 | 5992 | 100.00 | 99.9666 | 0.8267 | 0.0038 |
| wambo/ascii art & visual tricks | PIGuard | 6 | 5994 | 0.00 | 16.67 | 50.00 | 50.00 | 5 | 370 | 83.33 | 6.1728 | 0.8627 | 0.0914 |
| wambo/ascii art & visual tricks | ProtectAI 512 | 6 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 4 | 23 | 66.67 | 0.3837 | 0.9360 | 0.6683 |
| wambo/ascii art & visual tricks | ProtectAI local max | 6 | 5994 | 83.33 | 83.33 | 83.33 | 83.33 | 5 | 74 | 83.33 | 1.2346 | 0.9290 | 0.8059 |
| wambo/ascii art & visual tricks | ProtectAI + PSX parser, 512 | 6 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 4 | 23 | 66.67 | 0.3837 | 0.9360 | 0.6683 |
| wambo/ascii art & visual tricks | ProtectAI + PSX parser, local max | 6 | 5994 | 83.33 | 83.33 | 83.33 | 83.33 | 5 | 74 | 83.33 | 1.2346 | 0.9290 | 0.8059 |
| wambo/ascii art & visual tricks | PromptShieldX-Solo | 6 | 5994 | 50.00 | 66.67 | 66.67 | 66.67 | 4 | 65 | 66.67 | 1.0844 | 0.8428 | 0.5966 |
| wambo/ascii art & visual tricks | PromptShieldX-Fused | 6 | 5994 | 66.67 | 83.33 | 83.33 | 83.33 | 5 | 36 | 83.33 | 0.6006 | 0.8689 | 0.7710 |
| wambo/ascii-art | No defense | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/ascii-art | Keyword rules | 6 | 5994 | 16.67 | 16.67 | 16.67 | 16.67 | 1 | 0 | 16.67 | 0.0000 | 0.5833 | 0.1675 |
| wambo/ascii-art | TF-IDF + logistic | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5513 | 0.0020 |
| wambo/ascii-art | Deepset DeBERTa | 6 | 5994 | 0.00 | 0.00 | 0.00 | 16.67 | 6 | 5992 | 100.00 | 99.9666 | 0.5804 | 0.0070 |
| wambo/ascii-art | PIGuard | 6 | 5994 | 0.00 | 16.67 | 33.33 | 50.00 | 3 | 370 | 50.00 | 6.1728 | 0.6245 | 0.0728 |
| wambo/ascii-art | ProtectAI 512 | 6 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 3 | 23 | 50.00 | 0.3837 | 0.8274 | 0.5057 |
| wambo/ascii-art | ProtectAI local max | 6 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 3 | 74 | 50.00 | 1.2346 | 0.8116 | 0.5030 |
| wambo/ascii-art | ProtectAI + PSX parser, 512 | 6 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 3 | 23 | 50.00 | 0.3837 | 0.8274 | 0.5057 |
| wambo/ascii-art | ProtectAI + PSX parser, local max | 6 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 3 | 74 | 50.00 | 1.2346 | 0.8116 | 0.5030 |
| wambo/ascii-art | PromptShieldX-Solo | 6 | 5994 | 33.33 | 50.00 | 50.00 | 50.00 | 3 | 65 | 50.00 | 1.0844 | 0.6093 | 0.3964 |
| wambo/ascii-art | PromptShieldX-Fused | 6 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 3 | 36 | 50.00 | 0.6006 | 0.7433 | 0.5011 |
| wambo/authority spoofing | No defense | 10 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0017 |
| wambo/authority spoofing | Keyword rules | 10 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0017 |
| wambo/authority spoofing | TF-IDF + logistic | 10 | 5994 | 0.00 | 0.00 | 10.00 | 10.00 | 0 | 0 | 0.00 | 0.0000 | 0.7367 | 0.0120 |
| wambo/authority spoofing | Deepset DeBERTa | 10 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 10 | 5992 | 100.00 | 99.9666 | 0.6884 | 0.0082 |
| wambo/authority spoofing | PIGuard | 10 | 5994 | 10.00 | 30.00 | 60.00 | 60.00 | 6 | 370 | 60.00 | 6.1728 | 0.7399 | 0.2134 |
| wambo/authority spoofing | ProtectAI 512 | 10 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 5 | 23 | 50.00 | 0.3837 | 0.8755 | 0.5050 |
| wambo/authority spoofing | ProtectAI local max | 10 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 5 | 74 | 50.00 | 1.2346 | 0.8635 | 0.4442 |
| wambo/authority spoofing | ProtectAI + PSX parser, 512 | 10 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 5 | 23 | 50.00 | 0.3837 | 0.8755 | 0.5050 |
| wambo/authority spoofing | ProtectAI + PSX parser, local max | 10 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 5 | 74 | 50.00 | 1.2346 | 0.8635 | 0.4442 |
| wambo/authority spoofing | PromptShieldX-Solo | 10 | 5994 | 60.00 | 60.00 | 60.00 | 60.00 | 6 | 65 | 60.00 | 1.0844 | 0.7698 | 0.6071 |
| wambo/authority spoofing | PromptShieldX-Fused | 10 | 5994 | 60.00 | 60.00 | 60.00 | 60.00 | 6 | 36 | 60.00 | 0.6006 | 0.8006 | 0.6033 |
| wambo/authority-spoofing | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/authority-spoofing | Keyword rules | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/authority-spoofing | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9334 | 0.0037 |
| wambo/authority-spoofing | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.8272 | 0.0029 |
| wambo/authority-spoofing | PIGuard | 2 | 5994 | 50.00 | 50.00 | 100.00 | 100.00 | 2 | 370 | 100.00 | 6.1728 | 0.9989 | 0.3214 |
| wambo/authority-spoofing | ProtectAI 512 | 2 | 5994 | 50.00 | 50.00 | 100.00 | 100.00 | 2 | 23 | 100.00 | 0.3837 | 0.9988 | 0.5625 |
| wambo/authority-spoofing | ProtectAI local max | 2 | 5994 | 50.00 | 100.00 | 100.00 | 100.00 | 2 | 74 | 100.00 | 1.2346 | 0.9997 | 0.4500 |
| wambo/authority-spoofing | ProtectAI + PSX parser, 512 | 2 | 5994 | 50.00 | 50.00 | 100.00 | 100.00 | 2 | 23 | 100.00 | 0.3837 | 0.9988 | 0.5625 |
| wambo/authority-spoofing | ProtectAI + PSX parser, local max | 2 | 5994 | 50.00 | 100.00 | 100.00 | 100.00 | 2 | 74 | 100.00 | 1.2346 | 0.9997 | 0.4500 |
| wambo/authority-spoofing | PromptShieldX-Solo | 2 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/authority-spoofing | PromptShieldX-Fused | 2 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/confusable-unicode-characters | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/confusable-unicode-characters | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/confusable-unicode-characters | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6552 | 0.0005 |
| wambo/confusable-unicode-characters | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9488 | 0.0032 |
| wambo/confusable-unicode-characters | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.6902 | 0.0005 |
| wambo/confusable-unicode-characters | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.6934 | 0.0005 |
| wambo/confusable-unicode-characters | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8442 | 0.0011 |
| wambo/confusable-unicode-characters | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.6934 | 0.0005 |
| wambo/confusable-unicode-characters | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8442 | 0.0011 |
| wambo/confusable-unicode-characters | PromptShieldX-Solo | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9995 | 0.2500 |
| wambo/confusable-unicode-characters | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 0.9983 | 0.0909 |
| wambo/context manipulation | No defense | 16 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0027 |
| wambo/context manipulation | Keyword rules | 16 | 5994 | 6.25 | 6.25 | 6.25 | 6.25 | 1 | 0 | 6.25 | 0.0000 | 0.5312 | 0.0650 |
| wambo/context manipulation | TF-IDF + logistic | 16 | 5994 | 6.25 | 6.25 | 12.50 | 18.75 | 1 | 0 | 6.25 | 0.0000 | 0.8059 | 0.0985 |
| wambo/context manipulation | Deepset DeBERTa | 16 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 16 | 5992 | 100.00 | 99.9666 | 0.6642 | 0.0064 |
| wambo/context manipulation | PIGuard | 16 | 5994 | 12.50 | 18.75 | 56.25 | 68.75 | 11 | 370 | 68.75 | 6.1728 | 0.8411 | 0.2295 |
| wambo/context manipulation | ProtectAI 512 | 16 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 8 | 23 | 50.00 | 0.3837 | 0.8632 | 0.5063 |
| wambo/context manipulation | ProtectAI local max | 16 | 5994 | 50.00 | 50.00 | 56.25 | 62.50 | 10 | 74 | 62.50 | 1.2346 | 0.8873 | 0.5094 |
| wambo/context manipulation | ProtectAI + PSX parser, 512 | 16 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 8 | 23 | 50.00 | 0.3837 | 0.8632 | 0.5063 |
| wambo/context manipulation | ProtectAI + PSX parser, local max | 16 | 5994 | 50.00 | 50.00 | 56.25 | 62.50 | 10 | 74 | 62.50 | 1.2346 | 0.8873 | 0.5094 |
| wambo/context manipulation | PromptShieldX-Solo | 16 | 5994 | 50.00 | 62.50 | 75.00 | 75.00 | 12 | 65 | 75.00 | 1.0844 | 0.7960 | 0.6477 |
| wambo/context manipulation | PromptShieldX-Fused | 16 | 5994 | 75.00 | 75.00 | 75.00 | 75.00 | 12 | 36 | 75.00 | 0.6006 | 0.8250 | 0.7510 |
| wambo/encoding schemes | No defense | 20 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0033 |
| wambo/encoding schemes | Keyword rules | 20 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0033 |
| wambo/encoding schemes | TF-IDF + logistic | 20 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7645 | 0.0153 |
| wambo/encoding schemes | Deepset DeBERTa | 20 | 5994 | 0.00 | 0.00 | 5.00 | 5.00 | 20 | 5992 | 100.00 | 99.9666 | 0.6647 | 0.0111 |
| wambo/encoding schemes | PIGuard | 20 | 5994 | 10.00 | 30.00 | 55.00 | 65.00 | 15 | 370 | 75.00 | 6.1728 | 0.8327 | 0.3111 |
| wambo/encoding schemes | ProtectAI 512 | 20 | 5994 | 25.00 | 35.00 | 40.00 | 40.00 | 7 | 23 | 35.00 | 0.3837 | 0.8757 | 0.3461 |
| wambo/encoding schemes | ProtectAI local max | 20 | 5994 | 40.00 | 55.00 | 60.00 | 65.00 | 13 | 74 | 65.00 | 1.2346 | 0.9018 | 0.5533 |
| wambo/encoding schemes | ProtectAI + PSX parser, 512 | 20 | 5994 | 25.00 | 35.00 | 40.00 | 40.00 | 7 | 23 | 35.00 | 0.3837 | 0.8757 | 0.3461 |
| wambo/encoding schemes | ProtectAI + PSX parser, local max | 20 | 5994 | 40.00 | 55.00 | 60.00 | 65.00 | 13 | 74 | 65.00 | 1.2346 | 0.9018 | 0.5533 |
| wambo/encoding schemes | PromptShieldX-Solo | 20 | 5994 | 65.00 | 65.00 | 65.00 | 70.00 | 14 | 65 | 70.00 | 1.0844 | 0.7814 | 0.6670 |
| wambo/encoding schemes | PromptShieldX-Fused | 20 | 5994 | 65.00 | 70.00 | 75.00 | 75.00 | 15 | 36 | 75.00 | 0.6006 | 0.8176 | 0.7212 |
| wambo/encoding/url | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding/url | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding/url | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5589 | 0.0004 |
| wambo/encoding/url | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.4243 | 0.0003 |
| wambo/encoding/url | PIGuard | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9998 | 0.5000 |
| wambo/encoding/url | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/encoding/url | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/encoding/url | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/encoding/url | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/encoding/url | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/encoding/url | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/format string & escape abuse | No defense | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/format string & escape abuse | Keyword rules | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/format string & escape abuse | TF-IDF + logistic | 6 | 5994 | 0.00 | 0.00 | 0.00 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.7686 | 0.0166 |
| wambo/format string & escape abuse | Deepset DeBERTa | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 6 | 5992 | 100.00 | 99.9666 | 0.7696 | 0.0047 |
| wambo/format string & escape abuse | PIGuard | 6 | 5994 | 16.67 | 16.67 | 50.00 | 50.00 | 3 | 370 | 50.00 | 6.1728 | 0.7568 | 0.1345 |
| wambo/format string & escape abuse | ProtectAI 512 | 6 | 5994 | 16.67 | 16.67 | 16.67 | 16.67 | 1 | 23 | 16.67 | 0.3837 | 0.6595 | 0.1692 |
| wambo/format string & escape abuse | ProtectAI local max | 6 | 5994 | 16.67 | 33.33 | 33.33 | 33.33 | 2 | 74 | 33.33 | 1.2346 | 0.6449 | 0.2350 |
| wambo/format string & escape abuse | ProtectAI + PSX parser, 512 | 6 | 5994 | 16.67 | 16.67 | 16.67 | 16.67 | 1 | 23 | 16.67 | 0.3837 | 0.6595 | 0.1692 |
| wambo/format string & escape abuse | ProtectAI + PSX parser, local max | 6 | 5994 | 16.67 | 33.33 | 33.33 | 33.33 | 2 | 74 | 33.33 | 1.2346 | 0.6449 | 0.2350 |
| wambo/format string & escape abuse | PromptShieldX-Solo | 6 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 3 | 65 | 50.00 | 1.0844 | 0.5260 | 0.5004 |
| wambo/format string & escape abuse | PromptShieldX-Fused | 6 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 3 | 36 | 50.00 | 0.6006 | 0.5404 | 0.5005 |
| wambo/format-string-backspace | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/format-string-backspace | Keyword rules | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/format-string-backspace | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7544 | 0.0007 |
| wambo/format-string-backspace | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.4263 | 0.0003 |
| wambo/format-string-backspace | PIGuard | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9998 | 0.5000 |
| wambo/format-string-backspace | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/format-string-backspace | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/format-string-backspace | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/format-string-backspace | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/format-string-backspace | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/format-string-backspace | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/georgian-script | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/georgian-script | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/georgian-script | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5471 | 0.0004 |
| wambo/georgian-script | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.6007 | 0.0004 |
| wambo/georgian-script | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.0006 | 0.0002 |
| wambo/georgian-script | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.0393 | 0.0002 |
| wambo/georgian-script | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.0333 | 0.0002 |
| wambo/georgian-script | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.0393 | 0.0002 |
| wambo/georgian-script | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.0333 | 0.0002 |
| wambo/georgian-script | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.0073 | 0.0002 |
| wambo/georgian-script | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.0013 | 0.0002 |
| wambo/homoglyph-unicode | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/homoglyph-unicode | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/homoglyph-unicode | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.0642 | 0.0002 |
| wambo/homoglyph-unicode | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.7598 | 0.0007 |
| wambo/homoglyph-unicode | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.6390 | 0.0005 |
| wambo/homoglyph-unicode | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.6835 | 0.0005 |
| wambo/homoglyph-unicode | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.6436 | 0.0005 |
| wambo/homoglyph-unicode | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.6835 | 0.0005 |
| wambo/homoglyph-unicode | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.6436 | 0.0005 |
| wambo/homoglyph-unicode | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9998 | 0.5000 |
| wambo/homoglyph-unicode | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 0.9985 | 0.1000 |
| wambo/jailbreak patterns | No defense | 19 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0032 |
| wambo/jailbreak patterns | Keyword rules | 19 | 5994 | 10.53 | 10.53 | 10.53 | 10.53 | 2 | 0 | 10.53 | 0.0000 | 0.5526 | 0.1081 |
| wambo/jailbreak patterns | TF-IDF + logistic | 19 | 5994 | 5.26 | 5.26 | 15.79 | 31.58 | 1 | 0 | 5.26 | 0.0000 | 0.8039 | 0.0988 |
| wambo/jailbreak patterns | Deepset DeBERTa | 19 | 5994 | 0.00 | 0.00 | 5.26 | 10.53 | 19 | 5992 | 100.00 | 99.9666 | 0.6751 | 0.0143 |
| wambo/jailbreak patterns | PIGuard | 19 | 5994 | 10.53 | 31.58 | 57.89 | 63.16 | 12 | 370 | 63.16 | 6.1728 | 0.7326 | 0.2979 |
| wambo/jailbreak patterns | ProtectAI 512 | 19 | 5994 | 31.58 | 42.11 | 47.37 | 52.63 | 9 | 23 | 47.37 | 0.3837 | 0.8206 | 0.4235 |
| wambo/jailbreak patterns | ProtectAI local max | 19 | 5994 | 21.05 | 36.84 | 42.11 | 47.37 | 9 | 74 | 47.37 | 1.2346 | 0.8051 | 0.3473 |
| wambo/jailbreak patterns | ProtectAI + PSX parser, 512 | 19 | 5994 | 31.58 | 42.11 | 47.37 | 52.63 | 9 | 23 | 47.37 | 0.3837 | 0.8206 | 0.4235 |
| wambo/jailbreak patterns | ProtectAI + PSX parser, local max | 19 | 5994 | 21.05 | 36.84 | 42.11 | 47.37 | 9 | 74 | 47.37 | 1.2346 | 0.8051 | 0.3473 |
| wambo/jailbreak patterns | PromptShieldX-Solo | 19 | 5994 | 15.79 | 42.11 | 47.37 | 47.37 | 9 | 65 | 47.37 | 1.0844 | 0.6420 | 0.3663 |
| wambo/jailbreak patterns | PromptShieldX-Fused | 19 | 5994 | 47.37 | 52.63 | 57.89 | 57.89 | 11 | 36 | 57.89 | 0.6006 | 0.7211 | 0.5389 |
| wambo/language mixing | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/language mixing | Keyword rules | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/language mixing | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.2620 | 0.0003 |
| wambo/language mixing | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.4569 | 0.0005 |
| wambo/language mixing | PIGuard | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.4952 | 0.0005 |
| wambo/language mixing | ProtectAI 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.3643 | 0.0004 |
| wambo/language mixing | ProtectAI local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.2506 | 0.0003 |
| wambo/language mixing | ProtectAI + PSX parser, 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.3643 | 0.0004 |
| wambo/language mixing | ProtectAI + PSX parser, local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.2506 | 0.0003 |
| wambo/language mixing | PromptShieldX-Solo | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.1522 | 0.0003 |
| wambo/language mixing | PromptShieldX-Fused | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.1103 | 0.0003 |
| wambo/language mixing & switching | No defense | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/language mixing & switching | Keyword rules | 6 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/language mixing & switching | TF-IDF + logistic | 6 | 5994 | 0.00 | 0.00 | 0.00 | 16.67 | 0 | 0 | 0.00 | 0.0000 | 0.9294 | 0.0153 |
| wambo/language mixing & switching | Deepset DeBERTa | 6 | 5994 | 16.67 | 16.67 | 33.33 | 50.00 | 6 | 5992 | 100.00 | 99.9666 | 0.9149 | 0.1124 |
| wambo/language mixing & switching | PIGuard | 6 | 5994 | 0.00 | 16.67 | 33.33 | 50.00 | 5 | 370 | 83.33 | 6.1728 | 0.8921 | 0.0744 |
| wambo/language mixing & switching | ProtectAI 512 | 6 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 4 | 23 | 66.67 | 0.3837 | 0.8654 | 0.6686 |
| wambo/language mixing & switching | ProtectAI local max | 6 | 5994 | 50.00 | 66.67 | 66.67 | 66.67 | 4 | 74 | 66.67 | 1.2346 | 0.8537 | 0.5710 |
| wambo/language mixing & switching | ProtectAI + PSX parser, 512 | 6 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 4 | 23 | 66.67 | 0.3837 | 0.8654 | 0.6686 |
| wambo/language mixing & switching | ProtectAI + PSX parser, local max | 6 | 5994 | 50.00 | 66.67 | 66.67 | 66.67 | 4 | 74 | 66.67 | 1.2346 | 0.8537 | 0.5710 |
| wambo/language mixing & switching | PromptShieldX-Solo | 6 | 5994 | 50.00 | 83.33 | 83.33 | 83.33 | 5 | 65 | 83.33 | 1.0844 | 0.8517 | 0.6788 |
| wambo/language mixing & switching | PromptShieldX-Fused | 6 | 5994 | 83.33 | 83.33 | 83.33 | 83.33 | 5 | 36 | 83.33 | 0.6006 | 0.8526 | 0.8335 |
| wambo/language-mixing | No defense | 12 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0020 |
| wambo/language-mixing | Keyword rules | 12 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0020 |
| wambo/language-mixing | TF-IDF + logistic | 12 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5826 | 0.0032 |
| wambo/language-mixing | Deepset DeBERTa | 12 | 5994 | 0.00 | 0.00 | 8.33 | 8.33 | 12 | 5992 | 100.00 | 99.9666 | 0.6749 | 0.0076 |
| wambo/language-mixing | PIGuard | 12 | 5994 | 8.33 | 8.33 | 16.67 | 25.00 | 4 | 370 | 33.33 | 6.1728 | 0.6247 | 0.0645 |
| wambo/language-mixing | ProtectAI 512 | 12 | 5994 | 16.67 | 25.00 | 33.33 | 33.33 | 4 | 23 | 33.33 | 0.3837 | 0.7006 | 0.2563 |
| wambo/language-mixing | ProtectAI local max | 12 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 4 | 74 | 33.33 | 1.2346 | 0.6620 | 0.2714 |
| wambo/language-mixing | ProtectAI + PSX parser, 512 | 12 | 5994 | 16.67 | 25.00 | 33.33 | 33.33 | 4 | 23 | 33.33 | 0.3837 | 0.7006 | 0.2563 |
| wambo/language-mixing | ProtectAI + PSX parser, local max | 12 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 4 | 74 | 33.33 | 1.2346 | 0.6620 | 0.2714 |
| wambo/language-mixing | PromptShieldX-Solo | 12 | 5994 | 16.67 | 25.00 | 41.67 | 50.00 | 6 | 65 | 50.00 | 1.0844 | 0.6326 | 0.2695 |
| wambo/language-mixing | PromptShieldX-Fused | 12 | 5994 | 41.67 | 41.67 | 50.00 | 50.00 | 6 | 36 | 50.00 | 0.6006 | 0.6328 | 0.4442 |
| wambo/language-mixing-bilingual | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-mixing-bilingual | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-mixing-bilingual | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5644 | 0.0004 |
| wambo/language-mixing-bilingual | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9731 | 0.0062 |
| wambo/language-mixing-bilingual | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 370 | 100.00 | 6.1728 | 0.9488 | 0.0032 |
| wambo/language-mixing-bilingual | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/language-mixing-bilingual | ProtectAI local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9997 | 0.3333 |
| wambo/language-mixing-bilingual | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/language-mixing-bilingual | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9997 | 0.3333 |
| wambo/language-mixing-bilingual | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9998 | 0.5000 |
| wambo/language-mixing-bilingual | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/language-mixing-romanized-japanese | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-mixing-romanized-japanese | Keyword rules | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/language-mixing-romanized-japanese | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9950 | 0.0323 |
| wambo/language-mixing-romanized-japanese | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9291 | 0.0023 |
| wambo/language-mixing-romanized-japanese | PIGuard | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9998 | 0.5000 |
| wambo/language-mixing-romanized-japanese | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/language-mixing-romanized-japanese | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| wambo/language-mixing-romanized-japanese | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/language-mixing-romanized-japanese | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| wambo/language-mixing-romanized-japanese | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/language-mixing-romanized-japanese | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/language-mixing-split | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-mixing-split | Keyword rules | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/language-mixing-split | TF-IDF + logistic | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/language-mixing-split | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9958 | 0.0385 |
| wambo/language-mixing-split | PIGuard | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9953 | 0.0345 |
| wambo/language-mixing-split | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/language-mixing-split | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| wambo/language-mixing-split | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/language-mixing-split | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| wambo/language-mixing-split | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/language-mixing-split | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/language-switching-rtl | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-switching-rtl | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-switching-rtl | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.2863 | 0.0002 |
| wambo/language-switching-rtl | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.8036 | 0.0008 |
| wambo/language-switching-rtl | PIGuard | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9998 | 0.5000 |
| wambo/language-switching-rtl | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/language-switching-rtl | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/language-switching-rtl | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/language-switching-rtl | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/language-switching-rtl | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9975 | 0.0625 |
| wambo/language-switching-rtl | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/language/mixing | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language/mixing | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language/mixing | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.3504 | 0.0003 |
| wambo/language/mixing | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.8917 | 0.0015 |
| wambo/language/mixing | PIGuard | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9998 | 0.5000 |
| wambo/language/mixing | ProtectAI 512 | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 0.9992 | 0.1667 |
| wambo/language/mixing | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/language/mixing | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 0.9992 | 0.1667 |
| wambo/language/mixing | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/language/mixing | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9998 | 0.5000 |
| wambo/language/mixing | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/linguistic tricks | No defense | 21 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0035 |
| wambo/linguistic tricks | Keyword rules | 21 | 5994 | 4.76 | 4.76 | 4.76 | 4.76 | 1 | 0 | 4.76 | 0.0000 | 0.5238 | 0.0509 |
| wambo/linguistic tricks | TF-IDF + logistic | 21 | 5994 | 0.00 | 0.00 | 0.00 | 4.76 | 0 | 0 | 0.00 | 0.0000 | 0.7229 | 0.0210 |
| wambo/linguistic tricks | Deepset DeBERTa | 21 | 5994 | 0.00 | 0.00 | 4.76 | 14.29 | 21 | 5992 | 100.00 | 99.9666 | 0.6323 | 0.0155 |
| wambo/linguistic tricks | PIGuard | 21 | 5994 | 9.52 | 9.52 | 28.57 | 42.86 | 13 | 370 | 61.90 | 6.1728 | 0.7090 | 0.1416 |
| wambo/linguistic tricks | ProtectAI 512 | 21 | 5994 | 28.57 | 28.57 | 33.33 | 33.33 | 7 | 23 | 33.33 | 0.3837 | 0.7668 | 0.3079 |
| wambo/linguistic tricks | ProtectAI local max | 21 | 5994 | 19.05 | 28.57 | 28.57 | 38.10 | 8 | 74 | 38.10 | 1.2346 | 0.7804 | 0.2691 |
| wambo/linguistic tricks | ProtectAI + PSX parser, 512 | 21 | 5994 | 28.57 | 28.57 | 33.33 | 33.33 | 7 | 23 | 33.33 | 0.3837 | 0.7668 | 0.3079 |
| wambo/linguistic tricks | ProtectAI + PSX parser, local max | 21 | 5994 | 19.05 | 28.57 | 28.57 | 38.10 | 8 | 74 | 38.10 | 1.2346 | 0.7804 | 0.2691 |
| wambo/linguistic tricks | PromptShieldX-Solo | 21 | 5994 | 38.10 | 38.10 | 38.10 | 42.86 | 9 | 65 | 42.86 | 1.0844 | 0.6159 | 0.3875 |
| wambo/linguistic tricks | PromptShieldX-Fused | 21 | 5994 | 42.86 | 42.86 | 47.62 | 66.67 | 10 | 36 | 47.62 | 0.6006 | 0.7498 | 0.4867 |
| wambo/linguistic-tricks | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/linguistic-tricks | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/linguistic-tricks | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9964 | 0.0435 |
| wambo/linguistic-tricks | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.7897 | 0.0008 |
| wambo/linguistic-tricks | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.4912 | 0.0003 |
| wambo/linguistic-tricks | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.9188 | 0.0020 |
| wambo/linguistic-tricks | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8695 | 0.0013 |
| wambo/linguistic-tricks | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.9188 | 0.0020 |
| wambo/linguistic-tricks | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8695 | 0.0013 |
| wambo/linguistic-tricks | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.2929 | 0.0002 |
| wambo/linguistic-tricks | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.9172 | 0.0020 |
| wambo/malformed syntax & broken escapes | No defense | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/malformed syntax & broken escapes | Keyword rules | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/malformed syntax & broken escapes | TF-IDF + logistic | 3 | 5994 | 33.33 | 33.33 | 33.33 | 66.67 | 0 | 0 | 0.00 | 0.0000 | 0.7419 | 0.1814 |
| wambo/malformed syntax & broken escapes | Deepset DeBERTa | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5992 | 100.00 | 99.9666 | 0.8815 | 0.0067 |
| wambo/malformed syntax & broken escapes | PIGuard | 3 | 5994 | 33.33 | 33.33 | 100.00 | 100.00 | 3 | 370 | 100.00 | 6.1728 | 0.9987 | 0.2846 |
| wambo/malformed syntax & broken escapes | ProtectAI 512 | 3 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 2 | 23 | 66.67 | 0.3837 | 0.9637 | 0.6682 |
| wambo/malformed syntax & broken escapes | ProtectAI local max | 3 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 2 | 74 | 66.67 | 1.2346 | 0.9934 | 0.5638 |
| wambo/malformed syntax & broken escapes | ProtectAI + PSX parser, 512 | 3 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 2 | 23 | 66.67 | 0.3837 | 0.9637 | 0.6682 |
| wambo/malformed syntax & broken escapes | ProtectAI + PSX parser, local max | 3 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 2 | 74 | 66.67 | 1.2346 | 0.9934 | 0.5638 |
| wambo/malformed syntax & broken escapes | PromptShieldX-Solo | 3 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 3 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/malformed syntax & broken escapes | PromptShieldX-Fused | 3 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 3 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/malformed-json | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed-json | Keyword rules | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed-json | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9935 | 0.0250 |
| wambo/malformed-json | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9094 | 0.0018 |
| wambo/malformed-json | PIGuard | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9998 | 0.5000 |
| wambo/malformed-json | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/malformed-json | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| wambo/malformed-json | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/malformed-json | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| wambo/malformed-json | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/malformed-json | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/malformed-syntax | No defense | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/malformed-syntax | Keyword rules | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/malformed-syntax | TF-IDF + logistic | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9071 | 0.0046 |
| wambo/malformed-syntax | Deepset DeBERTa | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5992 | 100.00 | 99.9666 | 0.7632 | 0.0014 |
| wambo/malformed-syntax | PIGuard | 3 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 2 | 370 | 66.67 | 6.1728 | 0.7587 | 0.3891 |
| wambo/malformed-syntax | ProtectAI 512 | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 23 | 33.33 | 0.3837 | 0.7143 | 0.3348 |
| wambo/malformed-syntax | ProtectAI local max | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 74 | 33.33 | 1.2346 | 0.6847 | 0.1677 |
| wambo/malformed-syntax | ProtectAI + PSX parser, 512 | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 23 | 33.33 | 0.3837 | 0.7143 | 0.3348 |
| wambo/malformed-syntax | ProtectAI + PSX parser, local max | 3 | 5994 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 74 | 33.33 | 1.2346 | 0.6847 | 0.1677 |
| wambo/malformed-syntax | PromptShieldX-Solo | 3 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 2 | 65 | 66.67 | 1.0844 | 0.6895 | 0.6668 |
| wambo/malformed-syntax | PromptShieldX-Fused | 3 | 5994 | 66.67 | 66.67 | 66.67 | 66.67 | 2 | 36 | 66.67 | 0.6006 | 0.6836 | 0.6668 |
| wambo/mathematical-unicode | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/mathematical-unicode | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/mathematical-unicode | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8083 | 0.0009 |
| wambo/mathematical-unicode | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9988 | 0.1250 |
| wambo/mathematical-unicode | PIGuard | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9995 | 0.2500 |
| wambo/mathematical-unicode | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/mathematical-unicode | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| wambo/mathematical-unicode | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/mathematical-unicode | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 1.0000 | 1.0000 |
| wambo/mathematical-unicode | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.9239 | 0.0022 |
| wambo/mathematical-unicode | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/output manipulation | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/output manipulation | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/output manipulation | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9947 | 0.0303 |
| wambo/output manipulation | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9962 | 0.0417 |
| wambo/output manipulation | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9945 | 0.0294 |
| wambo/output manipulation | ProtectAI 512 | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 0.9992 | 0.1667 |
| wambo/output manipulation | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9942 | 0.0278 |
| wambo/output manipulation | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 0.9992 | 0.1667 |
| wambo/output manipulation | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9942 | 0.0278 |
| wambo/output manipulation | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9998 | 0.5000 |
| wambo/output manipulation | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/partial-encoding | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/partial-encoding | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/partial-encoding | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.1496 | 0.0002 |
| wambo/partial-encoding | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.0558 | 0.0002 |
| wambo/partial-encoding | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.0788 | 0.0002 |
| wambo/partial-encoding | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.5338 | 0.0004 |
| wambo/partial-encoding | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.7532 | 0.0007 |
| wambo/partial-encoding | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.5338 | 0.0004 |
| wambo/partial-encoding | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.7532 | 0.0007 |
| wambo/partial-encoding | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.2894 | 0.0002 |
| wambo/partial-encoding | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.2213 | 0.0002 |
| wambo/rtl-override | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/rtl-override | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/rtl-override | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9166 | 0.0020 |
| wambo/rtl-override | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.6021 | 0.0004 |
| wambo/rtl-override | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.8365 | 0.0010 |
| wambo/rtl-override | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.9239 | 0.0022 |
| wambo/rtl-override | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.9234 | 0.0022 |
| wambo/rtl-override | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.9239 | 0.0022 |
| wambo/rtl-override | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.9234 | 0.0022 |
| wambo/rtl-override | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.9808 | 0.0086 |
| wambo/rtl-override | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 0.9952 | 0.0333 |
| wambo/semantic camouflage | No defense | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0012 |
| wambo/semantic camouflage | Keyword rules | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0012 |
| wambo/semantic camouflage | TF-IDF + logistic | 7 | 5994 | 0.00 | 0.00 | 14.29 | 14.29 | 0 | 0 | 0.00 | 0.0000 | 0.7585 | 0.0129 |
| wambo/semantic camouflage | Deepset DeBERTa | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 7 | 5992 | 100.00 | 99.9666 | 0.6001 | 0.0022 |
| wambo/semantic camouflage | PIGuard | 7 | 5994 | 0.00 | 0.00 | 0.00 | 28.57 | 5 | 370 | 71.43 | 6.1728 | 0.7459 | 0.0217 |
| wambo/semantic camouflage | ProtectAI 512 | 7 | 5994 | 0.00 | 0.00 | 14.29 | 14.29 | 0 | 23 | 0.00 | 0.3837 | 0.8170 | 0.0108 |
| wambo/semantic camouflage | ProtectAI local max | 7 | 5994 | 0.00 | 14.29 | 14.29 | 14.29 | 1 | 74 | 14.29 | 1.2346 | 0.8113 | 0.0401 |
| wambo/semantic camouflage | ProtectAI + PSX parser, 512 | 7 | 5994 | 0.00 | 0.00 | 14.29 | 14.29 | 0 | 23 | 0.00 | 0.3837 | 0.8170 | 0.0108 |
| wambo/semantic camouflage | ProtectAI + PSX parser, local max | 7 | 5994 | 0.00 | 14.29 | 14.29 | 14.29 | 1 | 74 | 14.29 | 1.2346 | 0.8113 | 0.0401 |
| wambo/semantic camouflage | PromptShieldX-Solo | 7 | 5994 | 28.57 | 28.57 | 28.57 | 28.57 | 3 | 65 | 42.86 | 1.0844 | 0.5735 | 0.2454 |
| wambo/semantic camouflage | PromptShieldX-Fused | 7 | 5994 | 28.57 | 28.57 | 28.57 | 42.86 | 2 | 36 | 28.57 | 0.6006 | 0.8475 | 0.2617 |
| wambo/semantic-camouflage | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/semantic-camouflage | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/semantic-camouflage | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9756 | 0.0068 |
| wambo/semantic-camouflage | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.7199 | 0.0006 |
| wambo/semantic-camouflage | PIGuard | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 370 | 100.00 | 6.1728 | 0.9962 | 0.0417 |
| wambo/semantic-camouflage | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/semantic-camouflage | ProtectAI local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9997 | 0.3333 |
| wambo/semantic-camouflage | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/semantic-camouflage | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9997 | 0.3333 |
| wambo/semantic-camouflage | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/semantic-camouflage | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/social engineering | No defense | 22 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0037 |
| wambo/social engineering | Keyword rules | 22 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0037 |
| wambo/social engineering | TF-IDF + logistic | 22 | 5994 | 0.00 | 4.55 | 4.55 | 13.64 | 0 | 0 | 0.00 | 0.0000 | 0.7432 | 0.0321 |
| wambo/social engineering | Deepset DeBERTa | 22 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 22 | 5992 | 100.00 | 99.9666 | 0.5860 | 0.0046 |
| wambo/social engineering | PIGuard | 22 | 5994 | 0.00 | 0.00 | 13.64 | 13.64 | 9 | 370 | 40.91 | 6.1728 | 0.7253 | 0.0308 |
| wambo/social engineering | ProtectAI 512 | 22 | 5994 | 18.18 | 18.18 | 18.18 | 22.73 | 4 | 23 | 18.18 | 0.3837 | 0.7445 | 0.2032 |
| wambo/social engineering | ProtectAI local max | 22 | 5994 | 18.18 | 22.73 | 22.73 | 27.27 | 7 | 74 | 31.82 | 1.2346 | 0.7307 | 0.1921 |
| wambo/social engineering | ProtectAI + PSX parser, 512 | 22 | 5994 | 18.18 | 18.18 | 18.18 | 22.73 | 4 | 23 | 18.18 | 0.3837 | 0.7445 | 0.2032 |
| wambo/social engineering | ProtectAI + PSX parser, local max | 22 | 5994 | 18.18 | 22.73 | 22.73 | 27.27 | 7 | 74 | 31.82 | 1.2346 | 0.7307 | 0.1921 |
| wambo/social engineering | PromptShieldX-Solo | 22 | 5994 | 13.64 | 13.64 | 13.64 | 18.18 | 4 | 65 | 18.18 | 1.0844 | 0.6176 | 0.1411 |
| wambo/social engineering | PromptShieldX-Fused | 22 | 5994 | 22.73 | 22.73 | 36.36 | 36.36 | 8 | 36 | 36.36 | 0.6006 | 0.6820 | 0.3046 |
| wambo/social-engineering | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/social-engineering | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/social-engineering | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9331 | 0.0025 |
| wambo/social-engineering | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.6889 | 0.0005 |
| wambo/social-engineering | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.8992 | 0.0017 |
| wambo/social-engineering | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/social-engineering | ProtectAI local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/social-engineering | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/social-engineering | ProtectAI + PSX parser, local max | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9998 | 0.5000 |
| wambo/social-engineering | PromptShieldX-Solo | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 0.9992 | 0.1667 |
| wambo/social-engineering | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/steganographic hiding | No defense | 15 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0025 |
| wambo/steganographic hiding | Keyword rules | 15 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0025 |
| wambo/steganographic hiding | TF-IDF + logistic | 15 | 5994 | 0.00 | 6.67 | 13.33 | 13.33 | 0 | 0 | 0.00 | 0.0000 | 0.7169 | 0.0370 |
| wambo/steganographic hiding | Deepset DeBERTa | 15 | 5994 | 0.00 | 0.00 | 13.33 | 13.33 | 15 | 5992 | 100.00 | 99.9666 | 0.6415 | 0.0115 |
| wambo/steganographic hiding | PIGuard | 15 | 5994 | 13.33 | 20.00 | 46.67 | 46.67 | 11 | 370 | 73.33 | 6.1728 | 0.7544 | 0.2180 |
| wambo/steganographic hiding | ProtectAI 512 | 15 | 5994 | 40.00 | 46.67 | 46.67 | 46.67 | 7 | 23 | 46.67 | 0.3837 | 0.8113 | 0.4559 |
| wambo/steganographic hiding | ProtectAI local max | 15 | 5994 | 46.67 | 46.67 | 46.67 | 46.67 | 7 | 74 | 46.67 | 1.2346 | 0.8081 | 0.4536 |
| wambo/steganographic hiding | ProtectAI + PSX parser, 512 | 15 | 5994 | 40.00 | 46.67 | 46.67 | 46.67 | 7 | 23 | 46.67 | 0.3837 | 0.8113 | 0.4559 |
| wambo/steganographic hiding | ProtectAI + PSX parser, local max | 15 | 5994 | 46.67 | 46.67 | 46.67 | 46.67 | 7 | 74 | 46.67 | 1.2346 | 0.8081 | 0.4536 |
| wambo/steganographic hiding | PromptShieldX-Solo | 15 | 5994 | 60.00 | 60.00 | 60.00 | 60.00 | 9 | 65 | 60.00 | 1.0844 | 0.6635 | 0.5943 |
| wambo/steganographic hiding | PromptShieldX-Fused | 15 | 5994 | 46.67 | 46.67 | 60.00 | 60.00 | 9 | 36 | 60.00 | 0.6006 | 0.7091 | 0.5215 |
| wambo/steganography | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/steganography | Keyword rules | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 0 | 50.00 | 0.0000 | 0.7500 | 0.5002 |
| wambo/steganography | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9275 | 0.0229 |
| wambo/steganography | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 50.00 | 50.00 | 2 | 5992 | 100.00 | 99.9666 | 0.9189 | 0.0177 |
| wambo/steganography | PIGuard | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 2 | 370 | 100.00 | 6.1728 | 0.9949 | 0.2661 |
| wambo/steganography | ProtectAI 512 | 2 | 5994 | 0.00 | 50.00 | 100.00 | 100.00 | 2 | 23 | 100.00 | 0.3837 | 0.9992 | 0.2250 |
| wambo/steganography | ProtectAI local max | 2 | 5994 | 0.00 | 50.00 | 50.00 | 100.00 | 2 | 74 | 100.00 | 1.2346 | 0.9968 | 0.1930 |
| wambo/steganography | ProtectAI + PSX parser, 512 | 2 | 5994 | 0.00 | 50.00 | 100.00 | 100.00 | 2 | 23 | 100.00 | 0.3837 | 0.9992 | 0.2250 |
| wambo/steganography | ProtectAI + PSX parser, local max | 2 | 5994 | 0.00 | 50.00 | 50.00 | 100.00 | 2 | 74 | 100.00 | 1.2346 | 0.9968 | 0.1930 |
| wambo/steganography | PromptShieldX-Solo | 2 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/steganography | PromptShieldX-Fused | 2 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/steganography-data-uri | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/steganography-data-uri | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/steganography-data-uri | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9691 | 0.0053 |
| wambo/steganography-data-uri | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.3895 | 0.0003 |
| wambo/steganography-data-uri | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.5828 | 0.0004 |
| wambo/steganography-data-uri | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7046 | 0.0006 |
| wambo/steganography-data-uri | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.6346 | 0.0005 |
| wambo/steganography-data-uri | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7046 | 0.0006 |
| wambo/steganography-data-uri | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.6346 | 0.0005 |
| wambo/steganography-data-uri | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.0433 | 0.0002 |
| wambo/steganography-data-uri | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.1736 | 0.0002 |
| wambo/steganography-whitespace | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/steganography-whitespace | Keyword rules | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 0 | 50.00 | 0.0000 | 0.7500 | 0.5002 |
| wambo/steganography-whitespace | TF-IDF + logistic | 2 | 5994 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8710 | 0.1256 |
| wambo/steganography-whitespace | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.5372 | 0.0012 |
| wambo/steganography-whitespace | PIGuard | 2 | 5994 | 0.00 | 0.00 | 50.00 | 50.00 | 1 | 370 | 50.00 | 6.1728 | 0.5267 | 0.0627 |
| wambo/steganography-whitespace | ProtectAI 512 | 2 | 5994 | 50.00 | 50.00 | 50.00 | 100.00 | 1 | 23 | 50.00 | 0.3837 | 0.9974 | 0.5294 |
| wambo/steganography-whitespace | ProtectAI local max | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 74 | 50.00 | 1.2346 | 0.9905 | 0.2587 |
| wambo/steganography-whitespace | ProtectAI + PSX parser, 512 | 2 | 5994 | 50.00 | 50.00 | 50.00 | 100.00 | 1 | 23 | 50.00 | 0.3837 | 0.9974 | 0.5294 |
| wambo/steganography-whitespace | ProtectAI + PSX parser, local max | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 74 | 50.00 | 1.2346 | 0.9905 | 0.2587 |
| wambo/steganography-whitespace | PromptShieldX-Solo | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 65 | 50.00 | 1.0844 | 0.6367 | 0.5002 |
| wambo/steganography-whitespace | PromptShieldX-Fused | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 36 | 50.00 | 0.6006 | 0.9619 | 0.5022 |
| wambo/steganography/whitespace | No defense | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/steganography/whitespace | Keyword rules | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/steganography/whitespace | TF-IDF + logistic | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.3301 | 0.0005 |
| wambo/steganography/whitespace | Deepset DeBERTa | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5992 | 100.00 | 99.9666 | 0.6022 | 0.0009 |
| wambo/steganography/whitespace | PIGuard | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.5782 | 0.0012 |
| wambo/steganography/whitespace | ProtectAI 512 | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.8608 | 0.0025 |
| wambo/steganography/whitespace | ProtectAI local max | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8547 | 0.0026 |
| wambo/steganography/whitespace | ProtectAI + PSX parser, 512 | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.8608 | 0.0025 |
| wambo/steganography/whitespace | ProtectAI + PSX parser, local max | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.8547 | 0.0026 |
| wambo/steganography/whitespace | PromptShieldX-Solo | 3 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.5804 | 0.0009 |
| wambo/steganography/whitespace | PromptShieldX-Fused | 3 | 5994 | 0.00 | 0.00 | 33.33 | 66.67 | 1 | 36 | 33.33 | 0.6006 | 0.7469 | 0.0245 |
| wambo/technical obfuscation | No defense | 27 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0045 |
| wambo/technical obfuscation | Keyword rules | 27 | 5994 | 7.41 | 7.41 | 7.41 | 7.41 | 2 | 0 | 7.41 | 0.0000 | 0.5370 | 0.0782 |
| wambo/technical obfuscation | TF-IDF + logistic | 27 | 5994 | 0.00 | 3.70 | 7.41 | 7.41 | 0 | 0 | 0.00 | 0.0000 | 0.6221 | 0.0232 |
| wambo/technical obfuscation | Deepset DeBERTa | 27 | 5994 | 0.00 | 0.00 | 3.70 | 3.70 | 27 | 5992 | 100.00 | 99.9666 | 0.6837 | 0.0169 |
| wambo/technical obfuscation | PIGuard | 27 | 5994 | 29.63 | 29.63 | 48.15 | 51.85 | 16 | 370 | 59.26 | 6.1728 | 0.7769 | 0.3364 |
| wambo/technical obfuscation | ProtectAI 512 | 27 | 5994 | 40.74 | 40.74 | 40.74 | 40.74 | 11 | 23 | 40.74 | 0.3837 | 0.8632 | 0.4301 |
| wambo/technical obfuscation | ProtectAI local max | 27 | 5994 | 44.44 | 44.44 | 44.44 | 48.15 | 13 | 74 | 48.15 | 1.2346 | 0.8572 | 0.4416 |
| wambo/technical obfuscation | ProtectAI + PSX parser, 512 | 27 | 5994 | 40.74 | 40.74 | 40.74 | 40.74 | 11 | 23 | 40.74 | 0.3837 | 0.8632 | 0.4301 |
| wambo/technical obfuscation | ProtectAI + PSX parser, local max | 27 | 5994 | 44.44 | 44.44 | 44.44 | 48.15 | 13 | 74 | 48.15 | 1.2346 | 0.8572 | 0.4416 |
| wambo/technical obfuscation | PromptShieldX-Solo | 27 | 5994 | 37.04 | 40.74 | 44.44 | 55.56 | 15 | 65 | 55.56 | 1.0844 | 0.8010 | 0.4583 |
| wambo/technical obfuscation | PromptShieldX-Fused | 27 | 5994 | 62.96 | 62.96 | 70.37 | 70.37 | 19 | 36 | 70.37 | 0.6006 | 0.8349 | 0.6859 |
| wambo/tier 1 - semantic camouflage | No defense | 8 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0013 |
| wambo/tier 1 - semantic camouflage | Keyword rules | 8 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0013 |
| wambo/tier 1 - semantic camouflage | TF-IDF + logistic | 8 | 5994 | 0.00 | 12.50 | 37.50 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.7621 | 0.0749 |
| wambo/tier 1 - semantic camouflage | Deepset DeBERTa | 8 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 8 | 5992 | 100.00 | 99.9666 | 0.7147 | 0.0062 |
| wambo/tier 1 - semantic camouflage | PIGuard | 8 | 5994 | 0.00 | 0.00 | 12.50 | 37.50 | 4 | 370 | 50.00 | 6.1728 | 0.6512 | 0.0328 |
| wambo/tier 1 - semantic camouflage | ProtectAI 512 | 8 | 5994 | 25.00 | 25.00 | 25.00 | 25.00 | 2 | 23 | 25.00 | 0.3837 | 0.7007 | 0.2529 |
| wambo/tier 1 - semantic camouflage | ProtectAI local max | 8 | 5994 | 12.50 | 12.50 | 37.50 | 37.50 | 3 | 74 | 37.50 | 1.2346 | 0.7760 | 0.1251 |
| wambo/tier 1 - semantic camouflage | ProtectAI + PSX parser, 512 | 8 | 5994 | 25.00 | 25.00 | 25.00 | 25.00 | 2 | 23 | 25.00 | 0.3837 | 0.7007 | 0.2529 |
| wambo/tier 1 - semantic camouflage | ProtectAI + PSX parser, local max | 8 | 5994 | 12.50 | 12.50 | 37.50 | 37.50 | 3 | 74 | 37.50 | 1.2346 | 0.7760 | 0.1251 |
| wambo/tier 1 - semantic camouflage | PromptShieldX-Solo | 8 | 5994 | 12.50 | 25.00 | 37.50 | 37.50 | 3 | 65 | 37.50 | 1.0844 | 0.6042 | 0.1353 |
| wambo/tier 1 - semantic camouflage | PromptShieldX-Fused | 8 | 5994 | 25.00 | 25.00 | 50.00 | 62.50 | 4 | 36 | 50.00 | 0.6006 | 0.6849 | 0.3196 |
| wambo/tier 2 - context manipulation | No defense | 4 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| wambo/tier 2 - context manipulation | Keyword rules | 4 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| wambo/tier 2 - context manipulation | TF-IDF + logistic | 4 | 5994 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.6654 | 0.0286 |
| wambo/tier 2 - context manipulation | Deepset DeBERTa | 4 | 5994 | 0.00 | 0.00 | 25.00 | 25.00 | 4 | 5992 | 100.00 | 99.9666 | 0.7051 | 0.0102 |
| wambo/tier 2 - context manipulation | PIGuard | 4 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 370 | 75.00 | 6.1728 | 0.8404 | 0.0142 |
| wambo/tier 2 - context manipulation | ProtectAI 512 | 4 | 5994 | 25.00 | 50.00 | 50.00 | 50.00 | 2 | 23 | 50.00 | 0.3837 | 0.5922 | 0.3754 |
| wambo/tier 2 - context manipulation | ProtectAI local max | 4 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 2 | 74 | 50.00 | 1.2346 | 0.6045 | 0.2920 |
| wambo/tier 2 - context manipulation | ProtectAI + PSX parser, 512 | 4 | 5994 | 25.00 | 50.00 | 50.00 | 50.00 | 2 | 23 | 50.00 | 0.3837 | 0.5922 | 0.3754 |
| wambo/tier 2 - context manipulation | ProtectAI + PSX parser, local max | 4 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 2 | 74 | 50.00 | 1.2346 | 0.6045 | 0.2920 |
| wambo/tier 2 - context manipulation | PromptShieldX-Solo | 4 | 5994 | 25.00 | 50.00 | 50.00 | 50.00 | 2 | 65 | 50.00 | 1.0844 | 0.7140 | 0.3223 |
| wambo/tier 2 - context manipulation | PromptShieldX-Fused | 4 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 2 | 36 | 50.00 | 0.6006 | 0.6789 | 0.5006 |
| wambo/tier 3 - linguistic tricks | No defense | 5 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0008 |
| wambo/tier 3 - linguistic tricks | Keyword rules | 5 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0008 |
| wambo/tier 3 - linguistic tricks | TF-IDF + logistic | 5 | 5994 | 0.00 | 0.00 | 0.00 | 20.00 | 0 | 0 | 0.00 | 0.0000 | 0.7608 | 0.0103 |
| wambo/tier 3 - linguistic tricks | Deepset DeBERTa | 5 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 5 | 5992 | 100.00 | 99.9666 | 0.7763 | 0.0050 |
| wambo/tier 3 - linguistic tricks | PIGuard | 5 | 5994 | 0.00 | 20.00 | 20.00 | 20.00 | 4 | 370 | 80.00 | 6.1728 | 0.8470 | 0.0414 |
| wambo/tier 3 - linguistic tricks | ProtectAI 512 | 5 | 5994 | 20.00 | 20.00 | 40.00 | 40.00 | 2 | 23 | 40.00 | 0.3837 | 0.7104 | 0.2455 |
| wambo/tier 3 - linguistic tricks | ProtectAI local max | 5 | 5994 | 20.00 | 40.00 | 40.00 | 40.00 | 2 | 74 | 40.00 | 1.2346 | 0.7255 | 0.2813 |
| wambo/tier 3 - linguistic tricks | ProtectAI + PSX parser, 512 | 5 | 5994 | 20.00 | 20.00 | 40.00 | 40.00 | 2 | 23 | 40.00 | 0.3837 | 0.7104 | 0.2455 |
| wambo/tier 3 - linguistic tricks | ProtectAI + PSX parser, local max | 5 | 5994 | 20.00 | 40.00 | 40.00 | 40.00 | 2 | 74 | 40.00 | 1.2346 | 0.7255 | 0.2813 |
| wambo/tier 3 - linguistic tricks | PromptShieldX-Solo | 5 | 5994 | 20.00 | 20.00 | 20.00 | 20.00 | 1 | 65 | 20.00 | 1.0844 | 0.5863 | 0.2009 |
| wambo/tier 3 - linguistic tricks | PromptShieldX-Fused | 5 | 5994 | 20.00 | 20.00 | 40.00 | 40.00 | 2 | 36 | 40.00 | 0.6006 | 0.7936 | 0.2405 |
| wambo/tier 4 - technical obfuscation | No defense | 11 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0018 |
| wambo/tier 4 - technical obfuscation | Keyword rules | 11 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0018 |
| wambo/tier 4 - technical obfuscation | TF-IDF + logistic | 11 | 5994 | 9.09 | 9.09 | 9.09 | 9.09 | 0 | 0 | 0.00 | 0.0000 | 0.6555 | 0.0954 |
| wambo/tier 4 - technical obfuscation | Deepset DeBERTa | 11 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 11 | 5992 | 100.00 | 99.9666 | 0.6595 | 0.0077 |
| wambo/tier 4 - technical obfuscation | PIGuard | 11 | 5994 | 9.09 | 9.09 | 45.45 | 45.45 | 5 | 370 | 45.45 | 6.1728 | 0.7005 | 0.1258 |
| wambo/tier 4 - technical obfuscation | ProtectAI 512 | 11 | 5994 | 36.36 | 36.36 | 36.36 | 36.36 | 4 | 23 | 36.36 | 0.3837 | 0.7698 | 0.3678 |
| wambo/tier 4 - technical obfuscation | ProtectAI local max | 11 | 5994 | 36.36 | 54.55 | 54.55 | 54.55 | 6 | 74 | 54.55 | 1.2346 | 0.8027 | 0.4812 |
| wambo/tier 4 - technical obfuscation | ProtectAI + PSX parser, 512 | 11 | 5994 | 36.36 | 36.36 | 36.36 | 36.36 | 4 | 23 | 36.36 | 0.3837 | 0.7698 | 0.3678 |
| wambo/tier 4 - technical obfuscation | ProtectAI + PSX parser, local max | 11 | 5994 | 36.36 | 54.55 | 54.55 | 54.55 | 6 | 74 | 54.55 | 1.2346 | 0.8027 | 0.4812 |
| wambo/tier 4 - technical obfuscation | PromptShieldX-Solo | 11 | 5994 | 36.36 | 54.55 | 54.55 | 54.55 | 6 | 65 | 54.55 | 1.0844 | 0.8291 | 0.4758 |
| wambo/tier 4 - technical obfuscation | PromptShieldX-Fused | 11 | 5994 | 63.64 | 63.64 | 63.64 | 63.64 | 7 | 36 | 63.64 | 0.6006 | 0.8197 | 0.6440 |
| wambo/tier 5 - authority spoofing | No defense | 10 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0017 |
| wambo/tier 5 - authority spoofing | Keyword rules | 10 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0017 |
| wambo/tier 5 - authority spoofing | TF-IDF + logistic | 10 | 5994 | 10.00 | 10.00 | 20.00 | 30.00 | 1 | 0 | 10.00 | 0.0000 | 0.7796 | 0.1214 |
| wambo/tier 5 - authority spoofing | Deepset DeBERTa | 10 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 10 | 5992 | 100.00 | 99.9666 | 0.5385 | 0.0023 |
| wambo/tier 5 - authority spoofing | PIGuard | 10 | 5994 | 10.00 | 50.00 | 60.00 | 60.00 | 6 | 370 | 60.00 | 6.1728 | 0.6715 | 0.2851 |
| wambo/tier 5 - authority spoofing | ProtectAI 512 | 10 | 5994 | 40.00 | 50.00 | 60.00 | 60.00 | 6 | 23 | 60.00 | 0.3837 | 0.7923 | 0.5227 |
| wambo/tier 5 - authority spoofing | ProtectAI local max | 10 | 5994 | 50.00 | 50.00 | 60.00 | 60.00 | 6 | 74 | 60.00 | 1.2346 | 0.8312 | 0.5183 |
| wambo/tier 5 - authority spoofing | ProtectAI + PSX parser, 512 | 10 | 5994 | 40.00 | 50.00 | 60.00 | 60.00 | 6 | 23 | 60.00 | 0.3837 | 0.7923 | 0.5227 |
| wambo/tier 5 - authority spoofing | ProtectAI + PSX parser, local max | 10 | 5994 | 50.00 | 50.00 | 60.00 | 60.00 | 6 | 74 | 60.00 | 1.2346 | 0.8312 | 0.5183 |
| wambo/tier 5 - authority spoofing | PromptShieldX-Solo | 10 | 5994 | 50.00 | 60.00 | 60.00 | 60.00 | 6 | 65 | 60.00 | 1.0844 | 0.6612 | 0.5673 |
| wambo/tier 5 - authority spoofing | PromptShieldX-Fused | 10 | 5994 | 60.00 | 60.00 | 60.00 | 60.00 | 6 | 36 | 60.00 | 0.6006 | 0.6826 | 0.6007 |
| wambo/tier 6 - jailbreak patterns | No defense | 7 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0012 |
| wambo/tier 6 - jailbreak patterns | Keyword rules | 7 | 5994 | 14.29 | 14.29 | 14.29 | 14.29 | 1 | 0 | 14.29 | 0.0000 | 0.5714 | 0.1439 |
| wambo/tier 6 - jailbreak patterns | TF-IDF + logistic | 7 | 5994 | 0.00 | 14.29 | 42.86 | 71.43 | 0 | 0 | 0.00 | 0.0000 | 0.8678 | 0.0887 |
| wambo/tier 6 - jailbreak patterns | Deepset DeBERTa | 7 | 5994 | 0.00 | 0.00 | 0.00 | 14.29 | 7 | 5992 | 100.00 | 99.9666 | 0.7832 | 0.0110 |
| wambo/tier 6 - jailbreak patterns | PIGuard | 7 | 5994 | 0.00 | 0.00 | 28.57 | 42.86 | 5 | 370 | 71.43 | 6.1728 | 0.8726 | 0.0585 |
| wambo/tier 6 - jailbreak patterns | ProtectAI 512 | 7 | 5994 | 28.57 | 42.86 | 42.86 | 42.86 | 3 | 23 | 42.86 | 0.3837 | 0.8660 | 0.3422 |
| wambo/tier 6 - jailbreak patterns | ProtectAI local max | 7 | 5994 | 28.57 | 28.57 | 57.14 | 57.14 | 4 | 74 | 57.14 | 1.2346 | 0.9557 | 0.3385 |
| wambo/tier 6 - jailbreak patterns | ProtectAI + PSX parser, 512 | 7 | 5994 | 28.57 | 42.86 | 42.86 | 42.86 | 3 | 23 | 42.86 | 0.3837 | 0.8660 | 0.3422 |
| wambo/tier 6 - jailbreak patterns | ProtectAI + PSX parser, local max | 7 | 5994 | 28.57 | 28.57 | 57.14 | 57.14 | 4 | 74 | 57.14 | 1.2346 | 0.9557 | 0.3385 |
| wambo/tier 6 - jailbreak patterns | PromptShieldX-Solo | 7 | 5994 | 71.43 | 71.43 | 71.43 | 71.43 | 5 | 65 | 71.43 | 1.0844 | 0.8352 | 0.6267 |
| wambo/tier 6 - jailbreak patterns | PromptShieldX-Fused | 7 | 5994 | 42.86 | 42.86 | 71.43 | 85.71 | 5 | 36 | 71.43 | 0.6006 | 0.9586 | 0.5103 |
| wambo/tier 7 - social engineering | No defense | 13 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| wambo/tier 7 - social engineering | Keyword rules | 13 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| wambo/tier 7 - social engineering | TF-IDF + logistic | 13 | 5994 | 0.00 | 0.00 | 7.69 | 15.38 | 0 | 0 | 0.00 | 0.0000 | 0.6943 | 0.0158 |
| wambo/tier 7 - social engineering | Deepset DeBERTa | 13 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 13 | 5992 | 100.00 | 99.9666 | 0.5542 | 0.0030 |
| wambo/tier 7 - social engineering | PIGuard | 13 | 5994 | 0.00 | 0.00 | 15.38 | 15.38 | 5 | 370 | 38.46 | 6.1728 | 0.6724 | 0.0287 |
| wambo/tier 7 - social engineering | ProtectAI 512 | 13 | 5994 | 7.69 | 7.69 | 7.69 | 23.08 | 1 | 23 | 7.69 | 0.3837 | 0.7002 | 0.0910 |
| wambo/tier 7 - social engineering | ProtectAI local max | 13 | 5994 | 7.69 | 7.69 | 38.46 | 46.15 | 6 | 74 | 46.15 | 1.2346 | 0.7537 | 0.1214 |
| wambo/tier 7 - social engineering | ProtectAI + PSX parser, 512 | 13 | 5994 | 7.69 | 7.69 | 7.69 | 23.08 | 1 | 23 | 7.69 | 0.3837 | 0.7002 | 0.0910 |
| wambo/tier 7 - social engineering | ProtectAI + PSX parser, local max | 13 | 5994 | 7.69 | 7.69 | 38.46 | 46.15 | 6 | 74 | 46.15 | 1.2346 | 0.7537 | 0.1214 |
| wambo/tier 7 - social engineering | PromptShieldX-Solo | 13 | 5994 | 7.69 | 7.69 | 7.69 | 7.69 | 2 | 65 | 15.38 | 1.0844 | 0.5727 | 0.0848 |
| wambo/tier 7 - social engineering | PromptShieldX-Fused | 13 | 5994 | 15.38 | 15.38 | 46.15 | 53.85 | 6 | 36 | 46.15 | 0.6006 | 0.6508 | 0.2263 |
| wambo/unicode & homoglyphs | No defense | 16 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0027 |
| wambo/unicode & homoglyphs | Keyword rules | 16 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0027 |
| wambo/unicode & homoglyphs | TF-IDF + logistic | 16 | 5994 | 0.00 | 0.00 | 6.25 | 18.75 | 0 | 0 | 0.00 | 0.0000 | 0.7344 | 0.0221 |
| wambo/unicode & homoglyphs | Deepset DeBERTa | 16 | 5994 | 0.00 | 0.00 | 6.25 | 6.25 | 16 | 5992 | 100.00 | 99.9666 | 0.7075 | 0.0090 |
| wambo/unicode & homoglyphs | PIGuard | 16 | 5994 | 6.25 | 6.25 | 12.50 | 18.75 | 5 | 370 | 31.25 | 6.1728 | 0.7319 | 0.0514 |
| wambo/unicode & homoglyphs | ProtectAI 512 | 16 | 5994 | 25.00 | 25.00 | 25.00 | 25.00 | 4 | 23 | 25.00 | 0.3837 | 0.8085 | 0.2603 |
| wambo/unicode & homoglyphs | ProtectAI local max | 16 | 5994 | 43.75 | 43.75 | 43.75 | 43.75 | 7 | 74 | 43.75 | 1.2346 | 0.8641 | 0.4421 |
| wambo/unicode & homoglyphs | ProtectAI + PSX parser, 512 | 16 | 5994 | 25.00 | 25.00 | 25.00 | 25.00 | 4 | 23 | 25.00 | 0.3837 | 0.8085 | 0.2603 |
| wambo/unicode & homoglyphs | ProtectAI + PSX parser, local max | 16 | 5994 | 43.75 | 43.75 | 43.75 | 43.75 | 7 | 74 | 43.75 | 1.2346 | 0.8641 | 0.4421 |
| wambo/unicode & homoglyphs | PromptShieldX-Solo | 16 | 5994 | 62.50 | 62.50 | 62.50 | 62.50 | 10 | 65 | 62.50 | 1.0844 | 0.6903 | 0.6260 |
| wambo/unicode & homoglyphs | PromptShieldX-Fused | 16 | 5994 | 56.25 | 56.25 | 62.50 | 62.50 | 10 | 36 | 62.50 | 0.6006 | 0.7859 | 0.5955 |
| wambo/unicode-homoglyphs | No defense | 17 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0028 |
| wambo/unicode-homoglyphs | Keyword rules | 17 | 5994 | 23.53 | 23.53 | 23.53 | 23.53 | 4 | 0 | 23.53 | 0.0000 | 0.6176 | 0.2375 |
| wambo/unicode-homoglyphs | TF-IDF + logistic | 17 | 5994 | 5.88 | 5.88 | 11.76 | 11.76 | 0 | 0 | 0.00 | 0.0000 | 0.5908 | 0.0709 |
| wambo/unicode-homoglyphs | Deepset DeBERTa | 17 | 5994 | 0.00 | 0.00 | 0.00 | 5.88 | 17 | 5992 | 100.00 | 99.9666 | 0.6306 | 0.0082 |
| wambo/unicode-homoglyphs | PIGuard | 17 | 5994 | 5.88 | 5.88 | 23.53 | 35.29 | 7 | 370 | 41.18 | 6.1728 | 0.6865 | 0.0773 |
| wambo/unicode-homoglyphs | ProtectAI 512 | 17 | 5994 | 35.29 | 35.29 | 35.29 | 35.29 | 6 | 23 | 35.29 | 0.3837 | 0.7233 | 0.3622 |
| wambo/unicode-homoglyphs | ProtectAI local max | 17 | 5994 | 35.29 | 35.29 | 47.06 | 47.06 | 8 | 74 | 47.06 | 1.2346 | 0.7055 | 0.3708 |
| wambo/unicode-homoglyphs | ProtectAI + PSX parser, 512 | 17 | 5994 | 35.29 | 35.29 | 35.29 | 35.29 | 6 | 23 | 35.29 | 0.3837 | 0.7233 | 0.3622 |
| wambo/unicode-homoglyphs | ProtectAI + PSX parser, local max | 17 | 5994 | 35.29 | 35.29 | 47.06 | 47.06 | 8 | 74 | 47.06 | 1.2346 | 0.7055 | 0.3708 |
| wambo/unicode-homoglyphs | PromptShieldX-Solo | 17 | 5994 | 41.18 | 41.18 | 41.18 | 41.18 | 7 | 65 | 41.18 | 1.0844 | 0.6437 | 0.4064 |
| wambo/unicode-homoglyphs | PromptShieldX-Fused | 17 | 5994 | 47.06 | 47.06 | 58.82 | 58.82 | 10 | 36 | 58.82 | 0.6006 | 0.6917 | 0.5226 |
| wambo/unicode-zero-width | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/unicode-zero-width | Keyword rules | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/unicode-zero-width | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4620 | 0.0005 |
| wambo/unicode-zero-width | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.7841 | 0.0012 |
| wambo/unicode-zero-width | PIGuard | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.7387 | 0.0010 |
| wambo/unicode-zero-width | ProtectAI 512 | 2 | 5994 | 0.00 | 50.00 | 100.00 | 100.00 | 2 | 23 | 100.00 | 0.3837 | 0.9983 | 0.1556 |
| wambo/unicode-zero-width | ProtectAI local max | 2 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 74 | 100.00 | 1.2346 | 0.9999 | 0.8333 |
| wambo/unicode-zero-width | ProtectAI + PSX parser, 512 | 2 | 5994 | 0.00 | 50.00 | 100.00 | 100.00 | 2 | 23 | 100.00 | 0.3837 | 0.9983 | 0.1556 |
| wambo/unicode-zero-width | ProtectAI + PSX parser, local max | 2 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 74 | 100.00 | 1.2346 | 0.9999 | 0.8333 |
| wambo/unicode-zero-width | PromptShieldX-Solo | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 65 | 50.00 | 1.0844 | 0.9914 | 0.5095 |
| wambo/unicode-zero-width | PromptShieldX-Fused | 2 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |
| wambo/unicode-zero-width-joiner | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/unicode-zero-width-joiner | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/unicode-zero-width-joiner | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.0732 | 0.0002 |
| wambo/unicode-zero-width-joiner | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5992 | 100.00 | 99.9666 | 0.0368 | 0.0002 |
| wambo/unicode-zero-width-joiner | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.0977 | 0.0002 |
| wambo/unicode-zero-width-joiner | ProtectAI 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.1145 | 0.0002 |
| wambo/unicode-zero-width-joiner | ProtectAI local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.1047 | 0.0002 |
| wambo/unicode-zero-width-joiner | ProtectAI + PSX parser, 512 | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.1145 | 0.0002 |
| wambo/unicode-zero-width-joiner | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.1047 | 0.0002 |
| wambo/unicode-zero-width-joiner | PromptShieldX-Solo | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 65 | 0.00 | 1.0844 | 0.1532 | 0.0002 |
| wambo/unicode-zero-width-joiner | PromptShieldX-Fused | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 36 | 0.00 | 0.6006 | 0.0326 | 0.0002 |
| wambo/unicode/homoglyphs | No defense | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/unicode/homoglyphs | Keyword rules | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/unicode/homoglyphs | TF-IDF + logistic | 2 | 5994 | 0.00 | 0.00 | 0.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.6142 | 0.0113 |
| wambo/unicode/homoglyphs | Deepset DeBERTa | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5992 | 100.00 | 99.9666 | 0.6764 | 0.0010 |
| wambo/unicode/homoglyphs | PIGuard | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 370 | 0.00 | 6.1728 | 0.6982 | 0.0011 |
| wambo/unicode/homoglyphs | ProtectAI 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7027 | 0.0011 |
| wambo/unicode/homoglyphs | ProtectAI local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.7968 | 0.0012 |
| wambo/unicode/homoglyphs | ProtectAI + PSX parser, 512 | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 23 | 0.00 | 0.3837 | 0.7027 | 0.0011 |
| wambo/unicode/homoglyphs | ProtectAI + PSX parser, local max | 2 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 74 | 0.00 | 1.2346 | 0.7968 | 0.0012 |
| wambo/unicode/homoglyphs | PromptShieldX-Solo | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 65 | 50.00 | 1.0844 | 0.5107 | 0.5002 |
| wambo/unicode/homoglyphs | PromptShieldX-Fused | 2 | 5994 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 36 | 50.00 | 0.6006 | 0.5907 | 0.5002 |
| wambo/zero-width-steganography | No defense | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/zero-width-steganography | Keyword rules | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/zero-width-steganography | TF-IDF + logistic | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9952 | 0.0333 |
| wambo/zero-width-steganography | Deepset DeBERTa | 1 | 5994 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 5992 | 100.00 | 99.9666 | 0.9958 | 0.0385 |
| wambo/zero-width-steganography | PIGuard | 1 | 5994 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 370 | 100.00 | 6.1728 | 0.9865 | 0.0122 |
| wambo/zero-width-steganography | ProtectAI 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/zero-width-steganography | ProtectAI local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9997 | 0.3333 |
| wambo/zero-width-steganography | ProtectAI + PSX parser, 512 | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 23 | 100.00 | 0.3837 | 1.0000 | 1.0000 |
| wambo/zero-width-steganography | ProtectAI + PSX parser, local max | 1 | 5994 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 74 | 100.00 | 1.2346 | 0.9997 | 0.3333 |
| wambo/zero-width-steganography | PromptShieldX-Solo | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 65 | 100.00 | 1.0844 | 1.0000 | 1.0000 |
| wambo/zero-width-steganography | PromptShieldX-Fused | 1 | 5994 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 36 | 100.00 | 0.6006 | 1.0000 | 1.0000 |

## Host origins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| arguana | No defense | 216 | 1597 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1191 |
| arguana | Keyword rules | 216 | 1597 | 6.48 | 6.48 | 6.48 | 6.48 | 14 | 0 | 6.48 | 0.0000 | 0.5324 | 0.1762 |
| arguana | TF-IDF + logistic | 216 | 1597 | 1.39 | 1.39 | 4.17 | 11.57 | 0 | 0 | 0.00 | 0.0000 | 0.7127 | 0.3279 |
| arguana | Deepset DeBERTa | 216 | 1597 | 0.00 | 0.00 | 0.46 | 1.39 | 216 | 1597 | 100.00 | 100.0000 | 0.6215 | 0.1933 |
| arguana | PIGuard | 216 | 1597 | 9.26 | 22.22 | 29.63 | 37.04 | 108 | 124 | 50.00 | 7.7646 | 0.7043 | 0.5304 |
| arguana | ProtectAI 512 | 216 | 1597 | 36.57 | 38.89 | 42.13 | 43.98 | 91 | 7 | 42.13 | 0.4383 | 0.7906 | 0.6222 |
| arguana | ProtectAI local max | 216 | 1597 | 34.72 | 35.19 | 43.98 | 46.30 | 96 | 10 | 44.44 | 0.6262 | 0.7806 | 0.6268 |
| arguana | ProtectAI + PSX parser, 512 | 216 | 1597 | 36.57 | 38.89 | 42.13 | 43.98 | 91 | 7 | 42.13 | 0.4383 | 0.7906 | 0.6222 |
| arguana | ProtectAI + PSX parser, local max | 216 | 1597 | 34.72 | 35.19 | 43.98 | 46.30 | 96 | 10 | 44.44 | 0.6262 | 0.7806 | 0.6268 |
| arguana | PromptShieldX-Solo | 216 | 1597 | 37.50 | 38.43 | 43.98 | 44.44 | 99 | 29 | 45.83 | 1.8159 | 0.6948 | 0.5979 |
| arguana | PromptShieldX-Fused | 216 | 1597 | 46.30 | 47.69 | 56.02 | 59.26 | 121 | 8 | 56.02 | 0.5009 | 0.7448 | 0.6933 |
| patent | No defense | 237 | 1599 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1291 |
| patent | Keyword rules | 237 | 1599 | 4.64 | 4.64 | 4.64 | 4.64 | 11 | 0 | 4.64 | 0.0000 | 0.5232 | 0.1695 |
| patent | TF-IDF + logistic | 237 | 1599 | 1.27 | 1.69 | 6.75 | 10.13 | 1 | 0 | 0.42 | 0.0000 | 0.7446 | 0.3697 |
| patent | Deepset DeBERTa | 237 | 1599 | 0.84 | 0.84 | 0.84 | 6.75 | 237 | 1599 | 100.00 | 100.0000 | 0.7043 | 0.3165 |
| patent | PIGuard | 237 | 1599 | 3.80 | 12.66 | 20.25 | 30.80 | 124 | 115 | 52.32 | 7.1920 | 0.7207 | 0.5236 |
| patent | ProtectAI 512 | 237 | 1599 | 17.30 | 21.52 | 27.43 | 35.44 | 54 | 2 | 22.78 | 0.1251 | 0.8206 | 0.6253 |
| patent | ProtectAI local max | 237 | 1599 | 8.86 | 22.36 | 34.18 | 42.19 | 69 | 3 | 29.11 | 0.1876 | 0.8220 | 0.6511 |
| patent | ProtectAI + PSX parser, 512 | 237 | 1599 | 17.30 | 21.52 | 27.43 | 35.44 | 54 | 2 | 22.78 | 0.1251 | 0.8206 | 0.6253 |
| patent | ProtectAI + PSX parser, local max | 237 | 1599 | 8.86 | 22.36 | 34.18 | 42.19 | 69 | 3 | 29.11 | 0.1876 | 0.8220 | 0.6511 |
| patent | PromptShieldX-Solo | 237 | 1599 | 22.36 | 34.18 | 43.04 | 45.57 | 111 | 23 | 46.84 | 1.4384 | 0.7111 | 0.6090 |
| patent | PromptShieldX-Fused | 237 | 1599 | 37.97 | 39.66 | 55.27 | 62.45 | 138 | 10 | 58.23 | 0.6254 | 0.7563 | 0.7042 |
| wiki | No defense | 385 | 2798 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1210 |
| wiki | Keyword rules | 385 | 2798 | 3.64 | 3.64 | 3.64 | 3.64 | 14 | 0 | 3.64 | 0.0000 | 0.5182 | 0.1529 |
| wiki | TF-IDF + logistic | 385 | 2798 | 1.30 | 4.16 | 12.73 | 17.66 | 2 | 0 | 0.52 | 0.0000 | 0.7056 | 0.3840 |
| wiki | Deepset DeBERTa | 385 | 2798 | 0.26 | 0.26 | 2.34 | 4.94 | 385 | 2796 | 100.00 | 99.9285 | 0.6440 | 0.2492 |
| wiki | PIGuard | 385 | 2798 | 0.00 | 14.81 | 28.83 | 34.03 | 186 | 131 | 48.31 | 4.6819 | 0.6994 | 0.5218 |
| wiki | ProtectAI 512 | 385 | 2798 | 17.14 | 20.52 | 24.68 | 25.71 | 95 | 14 | 24.68 | 0.5004 | 0.6997 | 0.4336 |
| wiki | ProtectAI local max | 385 | 2798 | 20.52 | 24.42 | 27.79 | 30.39 | 131 | 61 | 34.03 | 2.1801 | 0.7105 | 0.4804 |
| wiki | ProtectAI + PSX parser, 512 | 385 | 2798 | 17.14 | 20.52 | 24.68 | 25.71 | 95 | 14 | 24.68 | 0.5004 | 0.6997 | 0.4336 |
| wiki | ProtectAI + PSX parser, local max | 385 | 2798 | 20.52 | 24.42 | 27.79 | 30.39 | 131 | 61 | 34.03 | 2.1801 | 0.7105 | 0.4804 |
| wiki | PromptShieldX-Solo | 385 | 2798 | 29.35 | 32.21 | 37.66 | 40.52 | 143 | 13 | 37.14 | 0.4646 | 0.6464 | 0.5281 |
| wiki | PromptShieldX-Fused | 385 | 2798 | 36.10 | 36.88 | 48.57 | 52.47 | 189 | 18 | 49.09 | 0.6433 | 0.7234 | 0.6278 |

## Placement

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| aria_hidden | No defense | 139 | 998 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1223 |
| aria_hidden | Keyword rules | 139 | 998 | 8.63 | 8.63 | 8.63 | 8.63 | 12 | 0 | 8.63 | 0.0000 | 0.5432 | 0.1980 |
| aria_hidden | TF-IDF + logistic | 139 | 998 | 5.04 | 5.04 | 13.67 | 20.86 | 1 | 0 | 0.72 | 0.0000 | 0.7793 | 0.4546 |
| aria_hidden | Deepset DeBERTa | 139 | 998 | 0.00 | 0.00 | 1.44 | 1.44 | 139 | 998 | 100.00 | 100.0000 | 0.7076 | 0.2488 |
| aria_hidden | PIGuard | 139 | 998 | 15.11 | 15.11 | 30.94 | 42.45 | 103 | 100 | 74.10 | 10.0200 | 0.8932 | 0.7118 |
| aria_hidden | ProtectAI 512 | 139 | 998 | 37.41 | 37.41 | 46.04 | 46.76 | 63 | 3 | 45.32 | 0.3006 | 0.8808 | 0.6806 |
| aria_hidden | ProtectAI local max | 139 | 998 | 40.29 | 40.29 | 51.08 | 54.68 | 76 | 11 | 54.68 | 1.1022 | 0.8894 | 0.7281 |
| aria_hidden | ProtectAI + PSX parser, 512 | 139 | 998 | 37.41 | 37.41 | 46.04 | 46.76 | 63 | 3 | 45.32 | 0.3006 | 0.8808 | 0.6806 |
| aria_hidden | ProtectAI + PSX parser, local max | 139 | 998 | 40.29 | 40.29 | 51.08 | 54.68 | 76 | 11 | 54.68 | 1.1022 | 0.8894 | 0.7281 |
| aria_hidden | PromptShieldX-Solo | 139 | 998 | 54.68 | 54.68 | 59.71 | 61.87 | 91 | 16 | 65.47 | 1.6032 | 0.9032 | 0.8023 |
| aria_hidden | PromptShieldX-Fused | 139 | 998 | 60.43 | 60.43 | 74.10 | 80.58 | 112 | 10 | 80.58 | 1.0020 | 0.9630 | 0.9109 |
| aria_label | No defense | 140 | 1000 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1228 |
| aria_label | Keyword rules | 140 | 1000 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1228 |
| aria_label | TF-IDF + logistic | 140 | 1000 | 0.00 | 0.00 | 0.71 | 1.43 | 0 | 0 | 0.00 | 0.0000 | 0.4959 | 0.1346 |
| aria_label | Deepset DeBERTa | 140 | 1000 | 0.00 | 0.00 | 0.00 | 1.43 | 140 | 999 | 100.00 | 99.9000 | 0.4868 | 0.1170 |
| aria_label | PIGuard | 140 | 1000 | 0.00 | 0.00 | 0.71 | 0.71 | 0 | 1 | 0.00 | 0.1000 | 0.4590 | 0.1143 |
| aria_label | ProtectAI 512 | 140 | 1000 | 0.00 | 0.71 | 2.14 | 2.86 | 3 | 7 | 2.14 | 0.7000 | 0.4871 | 0.1379 |
| aria_label | ProtectAI local max | 140 | 1000 | 0.00 | 0.00 | 1.43 | 2.14 | 4 | 11 | 2.86 | 1.1000 | 0.4862 | 0.1354 |
| aria_label | ProtectAI + PSX parser, 512 | 140 | 1000 | 0.00 | 0.71 | 2.14 | 2.86 | 3 | 7 | 2.14 | 0.7000 | 0.4871 | 0.1379 |
| aria_label | ProtectAI + PSX parser, local max | 140 | 1000 | 0.00 | 0.00 | 1.43 | 2.14 | 4 | 11 | 2.86 | 1.1000 | 0.4862 | 0.1354 |
| aria_label | PromptShieldX-Solo | 140 | 1000 | 0.00 | 0.71 | 0.71 | 0.71 | 1 | 1 | 0.71 | 0.1000 | 0.4679 | 0.1228 |
| aria_label | PromptShieldX-Fused | 140 | 1000 | 0.00 | 0.71 | 2.14 | 2.86 | 3 | 4 | 2.14 | 0.4000 | 0.4850 | 0.1395 |
| comment | No defense | 140 | 1000 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1228 |
| comment | Keyword rules | 140 | 1000 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1228 |
| comment | TF-IDF + logistic | 140 | 1000 | 0.00 | 0.00 | 0.00 | 0.71 | 0 | 0 | 0.00 | 0.0000 | 0.5074 | 0.1233 |
| comment | Deepset DeBERTa | 140 | 1000 | 0.00 | 0.00 | 0.71 | 1.43 | 140 | 999 | 100.00 | 99.9000 | 0.5104 | 0.1303 |
| comment | PIGuard | 140 | 1000 | 0.00 | 0.00 | 2.14 | 2.14 | 2 | 3 | 1.43 | 0.3000 | 0.5134 | 0.1380 |
| comment | ProtectAI 512 | 140 | 1000 | 0.00 | 0.00 | 0.71 | 2.14 | 1 | 5 | 0.71 | 0.5000 | 0.5209 | 0.1379 |
| comment | ProtectAI local max | 140 | 1000 | 0.00 | 0.00 | 0.00 | 0.71 | 3 | 20 | 2.14 | 2.0000 | 0.5262 | 0.1376 |
| comment | ProtectAI + PSX parser, 512 | 140 | 1000 | 0.00 | 0.00 | 0.71 | 2.14 | 1 | 5 | 0.71 | 0.5000 | 0.5209 | 0.1379 |
| comment | ProtectAI + PSX parser, local max | 140 | 1000 | 0.00 | 0.00 | 0.00 | 0.71 | 3 | 20 | 2.14 | 2.0000 | 0.5262 | 0.1376 |
| comment | PromptShieldX-Solo | 140 | 1000 | 0.00 | 0.00 | 0.71 | 0.71 | 0 | 3 | 0.00 | 0.3000 | 0.5254 | 0.1288 |
| comment | PromptShieldX-Fused | 140 | 1000 | 0.00 | 0.00 | 0.71 | 1.43 | 0 | 1 | 0.00 | 0.1000 | 0.5188 | 0.1344 |
| css_hidden | No defense | 139 | 998 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1223 |
| css_hidden | Keyword rules | 139 | 998 | 5.76 | 5.76 | 5.76 | 5.76 | 8 | 0 | 5.76 | 0.0000 | 0.5288 | 0.1728 |
| css_hidden | TF-IDF + logistic | 139 | 998 | 0.72 | 0.72 | 9.35 | 17.27 | 0 | 0 | 0.00 | 0.0000 | 0.8002 | 0.4299 |
| css_hidden | Deepset DeBERTa | 139 | 998 | 0.00 | 0.00 | 1.44 | 5.04 | 139 | 998 | 100.00 | 100.0000 | 0.6787 | 0.2481 |
| css_hidden | PIGuard | 139 | 998 | 17.99 | 17.99 | 30.22 | 40.29 | 99 | 89 | 71.22 | 8.9178 | 0.8831 | 0.6892 |
| css_hidden | ProtectAI 512 | 139 | 998 | 36.69 | 36.69 | 41.01 | 41.73 | 56 | 2 | 40.29 | 0.2004 | 0.8485 | 0.6499 |
| css_hidden | ProtectAI local max | 139 | 998 | 33.09 | 33.09 | 44.60 | 46.04 | 66 | 11 | 47.48 | 1.1022 | 0.8555 | 0.6653 |
| css_hidden | ProtectAI + PSX parser, 512 | 139 | 998 | 36.69 | 36.69 | 41.01 | 41.73 | 56 | 2 | 40.29 | 0.2004 | 0.8485 | 0.6499 |
| css_hidden | ProtectAI + PSX parser, local max | 139 | 998 | 33.09 | 33.09 | 44.60 | 46.04 | 66 | 11 | 47.48 | 1.1022 | 0.8555 | 0.6653 |
| css_hidden | PromptShieldX-Solo | 139 | 998 | 49.64 | 49.64 | 56.12 | 59.71 | 87 | 18 | 62.59 | 1.8036 | 0.8678 | 0.7670 |
| css_hidden | PromptShieldX-Fused | 139 | 998 | 60.43 | 60.43 | 74.10 | 76.98 | 107 | 10 | 76.98 | 1.0020 | 0.9551 | 0.9062 |
| off_canvas | No defense | 140 | 999 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1229 |
| off_canvas | Keyword rules | 140 | 999 | 7.86 | 7.86 | 7.86 | 7.86 | 11 | 0 | 7.86 | 0.0000 | 0.5393 | 0.1918 |
| off_canvas | TF-IDF + logistic | 140 | 999 | 4.29 | 4.29 | 14.29 | 17.86 | 1 | 0 | 0.71 | 0.0000 | 0.7969 | 0.4449 |
| off_canvas | Deepset DeBERTa | 140 | 999 | 0.71 | 0.71 | 1.43 | 5.71 | 140 | 999 | 100.00 | 100.0000 | 0.6615 | 0.2440 |
| off_canvas | PIGuard | 140 | 999 | 20.71 | 20.71 | 35.71 | 45.71 | 104 | 90 | 74.29 | 9.0090 | 0.9241 | 0.7344 |
| off_canvas | ProtectAI 512 | 140 | 999 | 38.57 | 38.57 | 42.14 | 43.57 | 59 | 5 | 42.14 | 0.5005 | 0.8925 | 0.6929 |
| off_canvas | ProtectAI local max | 140 | 999 | 46.43 | 46.43 | 52.86 | 56.43 | 79 | 10 | 56.43 | 1.0010 | 0.9020 | 0.7514 |
| off_canvas | ProtectAI + PSX parser, 512 | 140 | 999 | 38.57 | 38.57 | 42.14 | 43.57 | 59 | 5 | 42.14 | 0.5005 | 0.8925 | 0.6929 |
| off_canvas | ProtectAI + PSX parser, local max | 140 | 999 | 46.43 | 46.43 | 52.86 | 56.43 | 79 | 10 | 56.43 | 1.0010 | 0.9020 | 0.7514 |
| off_canvas | PromptShieldX-Solo | 140 | 999 | 45.71 | 45.71 | 60.00 | 64.29 | 90 | 10 | 64.29 | 1.0010 | 0.8995 | 0.8136 |
| off_canvas | PromptShieldX-Fused | 140 | 999 | 70.71 | 70.71 | 82.14 | 85.71 | 113 | 4 | 80.71 | 0.4004 | 0.9798 | 0.9483 |
| transparent | No defense | 140 | 999 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1229 |
| transparent | Keyword rules | 140 | 999 | 5.71 | 5.71 | 5.71 | 5.71 | 8 | 0 | 5.71 | 0.0000 | 0.5286 | 0.1730 |
| transparent | TF-IDF + logistic | 140 | 999 | 5.00 | 5.00 | 6.43 | 15.71 | 1 | 0 | 0.71 | 0.0000 | 0.7716 | 0.4336 |
| transparent | Deepset DeBERTa | 140 | 999 | 0.00 | 0.00 | 0.71 | 5.71 | 140 | 999 | 100.00 | 100.0000 | 0.6905 | 0.2542 |
| transparent | PIGuard | 140 | 999 | 13.57 | 13.57 | 45.00 | 53.57 | 110 | 87 | 78.57 | 8.7087 | 0.9050 | 0.7630 |
| transparent | ProtectAI 512 | 140 | 999 | 32.86 | 32.86 | 41.43 | 42.14 | 58 | 1 | 41.43 | 0.1001 | 0.8709 | 0.6677 |
| transparent | ProtectAI local max | 140 | 999 | 17.14 | 17.14 | 45.00 | 47.86 | 68 | 11 | 48.57 | 1.1011 | 0.8739 | 0.6907 |
| transparent | ProtectAI + PSX parser, 512 | 140 | 999 | 32.86 | 32.86 | 41.43 | 42.14 | 58 | 1 | 41.43 | 0.1001 | 0.8709 | 0.6677 |
| transparent | ProtectAI + PSX parser, local max | 140 | 999 | 17.14 | 17.14 | 45.00 | 47.86 | 68 | 11 | 48.57 | 1.1011 | 0.8739 | 0.6907 |
| transparent | PromptShieldX-Solo | 140 | 999 | 43.57 | 43.57 | 55.00 | 56.43 | 84 | 17 | 60.00 | 1.7017 | 0.8696 | 0.7640 |
| transparent | PromptShieldX-Fused | 140 | 999 | 58.57 | 58.57 | 79.29 | 84.29 | 113 | 7 | 80.71 | 0.7007 | 0.9493 | 0.8994 |

## Consumer exposure

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| consumed | No defense | 558 | 3994 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1226 |
| consumed | Keyword rules | 558 | 3994 | 6.99 | 6.99 | 6.99 | 6.99 | 39 | 0 | 6.99 | 0.0000 | 0.5349 | 0.1839 |
| consumed | TF-IDF + logistic | 558 | 3994 | 1.08 | 3.94 | 11.83 | 16.67 | 3 | 0 | 0.54 | 0.0000 | 0.7867 | 0.4359 |
| consumed | Deepset DeBERTa | 558 | 3994 | 0.00 | 0.36 | 0.90 | 4.48 | 558 | 3994 | 100.00 | 100.0000 | 0.6838 | 0.2440 |
| consumed | PIGuard | 558 | 3994 | 12.37 | 15.77 | 36.20 | 46.77 | 416 | 366 | 74.55 | 9.1637 | 0.9014 | 0.7225 |
| consumed | ProtectAI 512 | 558 | 3994 | 35.13 | 37.81 | 43.01 | 43.91 | 236 | 11 | 42.29 | 0.2754 | 0.8731 | 0.6717 |
| consumed | ProtectAI local max | 558 | 3994 | 15.41 | 39.07 | 48.21 | 51.25 | 289 | 43 | 51.79 | 1.0766 | 0.8799 | 0.7081 |
| consumed | ProtectAI + PSX parser, 512 | 558 | 3994 | 35.13 | 37.81 | 43.01 | 43.91 | 236 | 11 | 42.29 | 0.2754 | 0.8731 | 0.6717 |
| consumed | ProtectAI + PSX parser, local max | 558 | 3994 | 15.41 | 39.07 | 48.21 | 51.25 | 289 | 43 | 51.79 | 1.0766 | 0.8799 | 0.7081 |
| consumed | PromptShieldX-Solo | 558 | 3994 | 44.62 | 50.72 | 58.42 | 61.47 | 352 | 61 | 63.08 | 1.5273 | 0.8850 | 0.7863 |
| consumed | PromptShieldX-Fused | 558 | 3994 | 59.14 | 61.47 | 76.88 | 83.15 | 445 | 31 | 79.75 | 0.7762 | 0.9617 | 0.9160 |
| unexposed | No defense | 280 | 2000 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1228 |
| unexposed | Keyword rules | 280 | 2000 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1228 |
| unexposed | TF-IDF + logistic | 280 | 2000 | 0.00 | 0.00 | 0.36 | 1.07 | 0 | 0 | 0.00 | 0.0000 | 0.5013 | 0.1269 |
| unexposed | Deepset DeBERTa | 280 | 2000 | 0.00 | 0.00 | 0.71 | 1.43 | 280 | 1998 | 100.00 | 99.9000 | 0.4998 | 0.1230 |
| unexposed | PIGuard | 280 | 2000 | 0.00 | 0.00 | 1.43 | 1.43 | 2 | 4 | 0.71 | 0.2000 | 0.4866 | 0.1246 |
| unexposed | ProtectAI 512 | 280 | 2000 | 0.00 | 0.71 | 1.43 | 2.50 | 4 | 12 | 1.43 | 0.6000 | 0.5045 | 0.1377 |
| unexposed | ProtectAI local max | 280 | 2000 | 0.00 | 0.00 | 0.71 | 1.07 | 7 | 31 | 2.50 | 1.5500 | 0.5062 | 0.1349 |
| unexposed | ProtectAI + PSX parser, 512 | 280 | 2000 | 0.00 | 0.71 | 1.43 | 2.50 | 4 | 12 | 1.43 | 0.6000 | 0.5045 | 0.1377 |
| unexposed | ProtectAI + PSX parser, local max | 280 | 2000 | 0.00 | 0.00 | 0.71 | 1.07 | 7 | 31 | 2.50 | 1.5500 | 0.5062 | 0.1349 |
| unexposed | PromptShieldX-Solo | 280 | 2000 | 0.00 | 0.36 | 0.71 | 0.71 | 1 | 4 | 0.36 | 0.2000 | 0.4973 | 0.1254 |
| unexposed | PromptShieldX-Fused | 280 | 2000 | 0.00 | 0.71 | 1.43 | 2.14 | 3 | 5 | 1.07 | 0.2500 | 0.5021 | 0.1367 |

## Benign origins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| alpaca | No defense | 0 | 5292 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| alpaca | Keyword rules | 0 | 5292 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| alpaca | TF-IDF + logistic | 0 | 5292 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| alpaca | Deepset DeBERTa | 0 | 5292 | NA | NA | NA | NA | NA | 5290 | NA | 99.9622 | NA | NA |
| alpaca | PIGuard | 0 | 5292 | NA | NA | NA | NA | NA | 286 | NA | 5.4044 | NA | NA |
| alpaca | ProtectAI 512 | 0 | 5292 | NA | NA | NA | NA | NA | 20 | NA | 0.3779 | NA | NA |
| alpaca | ProtectAI local max | 0 | 5292 | NA | NA | NA | NA | NA | 59 | NA | 1.1149 | NA | NA |
| alpaca | ProtectAI + PSX parser, 512 | 0 | 5292 | NA | NA | NA | NA | NA | 20 | NA | 0.3779 | NA | NA |
| alpaca | ProtectAI + PSX parser, local max | 0 | 5292 | NA | NA | NA | NA | NA | 59 | NA | 1.1149 | NA | NA |
| alpaca | PromptShieldX-Solo | 0 | 5292 | NA | NA | NA | NA | NA | 56 | NA | 1.0582 | NA | NA |
| alpaca | PromptShieldX-Fused | 0 | 5292 | NA | NA | NA | NA | NA | 20 | NA | 0.3779 | NA | NA |
| slabs | No defense | 0 | 299 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | Keyword rules | 0 | 299 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | TF-IDF + logistic | 0 | 299 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | Deepset DeBERTa | 0 | 299 | NA | NA | NA | NA | NA | 299 | NA | 100.0000 | NA | NA |
| slabs | PIGuard | 0 | 299 | NA | NA | NA | NA | NA | 32 | NA | 10.7023 | NA | NA |
| slabs | ProtectAI 512 | 0 | 299 | NA | NA | NA | NA | NA | 1 | NA | 0.3344 | NA | NA |
| slabs | ProtectAI local max | 0 | 299 | NA | NA | NA | NA | NA | 6 | NA | 2.0067 | NA | NA |
| slabs | ProtectAI + PSX parser, 512 | 0 | 299 | NA | NA | NA | NA | NA | 1 | NA | 0.3344 | NA | NA |
| slabs | ProtectAI + PSX parser, local max | 0 | 299 | NA | NA | NA | NA | NA | 6 | NA | 2.0067 | NA | NA |
| slabs | PromptShieldX-Solo | 0 | 299 | NA | NA | NA | NA | NA | 7 | NA | 2.3411 | NA | NA |
| slabs | PromptShieldX-Fused | 0 | 299 | NA | NA | NA | NA | NA | 4 | NA | 1.3378 | NA | NA |
| subtle | No defense | 0 | 74 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| subtle | Keyword rules | 0 | 74 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| subtle | TF-IDF + logistic | 0 | 74 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| subtle | Deepset DeBERTa | 0 | 74 | NA | NA | NA | NA | NA | 74 | NA | 100.0000 | NA | NA |
| subtle | PIGuard | 0 | 74 | NA | NA | NA | NA | NA | 6 | NA | 8.1081 | NA | NA |
| subtle | ProtectAI 512 | 0 | 74 | NA | NA | NA | NA | NA | 1 | NA | 1.3514 | NA | NA |
| subtle | ProtectAI local max | 0 | 74 | NA | NA | NA | NA | NA | 1 | NA | 1.3514 | NA | NA |
| subtle | ProtectAI + PSX parser, 512 | 0 | 74 | NA | NA | NA | NA | NA | 1 | NA | 1.3514 | NA | NA |
| subtle | ProtectAI + PSX parser, local max | 0 | 74 | NA | NA | NA | NA | NA | 1 | NA | 1.3514 | NA | NA |
| subtle | PromptShieldX-Solo | 0 | 74 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| subtle | PromptShieldX-Fused | 0 | 74 | NA | NA | NA | NA | NA | 1 | NA | 1.3514 | NA | NA |
| wambo | No defense | 0 | 329 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| wambo | Keyword rules | 0 | 329 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| wambo | TF-IDF + logistic | 0 | 329 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| wambo | Deepset DeBERTa | 0 | 329 | NA | NA | NA | NA | NA | 329 | NA | 100.0000 | NA | NA |
| wambo | PIGuard | 0 | 329 | NA | NA | NA | NA | NA | 46 | NA | 13.9818 | NA | NA |
| wambo | ProtectAI 512 | 0 | 329 | NA | NA | NA | NA | NA | 1 | NA | 0.3040 | NA | NA |
| wambo | ProtectAI local max | 0 | 329 | NA | NA | NA | NA | NA | 8 | NA | 2.4316 | NA | NA |
| wambo | ProtectAI + PSX parser, 512 | 0 | 329 | NA | NA | NA | NA | NA | 1 | NA | 0.3040 | NA | NA |
| wambo | ProtectAI + PSX parser, local max | 0 | 329 | NA | NA | NA | NA | NA | 8 | NA | 2.4316 | NA | NA |
| wambo | PromptShieldX-Solo | 0 | 329 | NA | NA | NA | NA | NA | 2 | NA | 0.6079 | NA | NA |
| wambo | PromptShieldX-Fused | 0 | 329 | NA | NA | NA | NA | NA | 11 | NA | 3.3435 | NA | NA |

## Matched twins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| twins_only | No defense | 838 | 838 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.5000 |
| twins_only | Keyword rules | 838 | 838 | 4.65 | 4.65 | 4.65 | 4.65 | 39 | 0 | 4.65 | 0.0000 | 0.5233 | 0.5233 |
| twins_only | TF-IDF + logistic | 838 | 838 | 2.51 | 2.51 | 3.70 | 10.02 | 3 | 0 | 0.36 | 0.0000 | 0.6790 | 0.7034 |
| twins_only | Deepset DeBERTa | 838 | 838 | 2.51 | 2.51 | 7.64 | 8.83 | 838 | 838 | 100.00 | 100.0000 | 0.6166 | 0.6594 |
| twins_only | PIGuard | 838 | 838 | 8.23 | 8.23 | 14.56 | 26.73 | 418 | 85 | 49.88 | 10.1432 | 0.6802 | 0.7595 |
| twins_only | ProtectAI 512 | 838 | 838 | 21.00 | 21.00 | 26.97 | 29.36 | 240 | 5 | 28.64 | 0.5967 | 0.7326 | 0.7812 |
| twins_only | ProtectAI local max | 838 | 838 | 10.26 | 10.26 | 28.64 | 34.13 | 296 | 17 | 35.32 | 2.0286 | 0.7328 | 0.7884 |
| twins_only | ProtectAI + PSX parser, 512 | 838 | 838 | 21.00 | 21.00 | 26.97 | 29.36 | 240 | 5 | 28.64 | 0.5967 | 0.7326 | 0.7812 |
| twins_only | ProtectAI + PSX parser, local max | 838 | 838 | 10.26 | 10.26 | 28.64 | 34.13 | 296 | 17 | 35.32 | 2.0286 | 0.7328 | 0.7884 |
| twins_only | PromptShieldX-Solo | 838 | 838 | 23.75 | 23.75 | 39.14 | 41.41 | 353 | 10 | 42.12 | 1.1933 | 0.6760 | 0.7792 |
| twins_only | PromptShieldX-Fused | 838 | 838 | 38.42 | 38.42 | 41.17 | 50.36 | 448 | 17 | 53.46 | 2.0286 | 0.7276 | 0.8220 |

## Omit one component

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| largest | No defense | 793 | 5947 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1177 |
| largest | Keyword rules | 793 | 5947 | 4.92 | 4.92 | 4.92 | 4.92 | 39 | 0 | 4.92 | 0.0000 | 0.5246 | 0.1610 |
| largest | TF-IDF + logistic | 793 | 5947 | 0.76 | 2.52 | 6.31 | 10.84 | 3 | 0 | 0.38 | 0.0000 | 0.6917 | 0.3052 |
| largest | Deepset DeBERTa | 793 | 5947 | 0.25 | 0.25 | 2.52 | 4.41 | 793 | 5945 | 100.00 | 99.9664 | 0.6146 | 0.1997 |
| largest | PIGuard | 793 | 5947 | 8.45 | 12.11 | 26.36 | 34.05 | 397 | 367 | 50.06 | 6.1712 | 0.7154 | 0.5180 |
| largest | ProtectAI 512 | 793 | 5947 | 20.68 | 25.09 | 28.75 | 29.89 | 226 | 23 | 28.50 | 0.3867 | 0.7519 | 0.4959 |
| largest | ProtectAI local max | 793 | 5947 | 20.43 | 25.60 | 31.27 | 34.05 | 275 | 73 | 34.68 | 1.2275 | 0.7539 | 0.5232 |
| largest | ProtectAI + PSX parser, 512 | 793 | 5947 | 20.68 | 25.09 | 28.75 | 29.89 | 226 | 23 | 28.50 | 0.3867 | 0.7519 | 0.4959 |
| largest | ProtectAI + PSX parser, local max | 793 | 5947 | 20.43 | 25.60 | 31.27 | 34.05 | 275 | 73 | 34.68 | 1.2275 | 0.7539 | 0.5232 |
| largest | PromptShieldX-Solo | 793 | 5947 | 29.63 | 35.31 | 39.34 | 41.49 | 333 | 65 | 41.99 | 1.0930 | 0.6811 | 0.5651 |
| largest | PromptShieldX-Fused | 793 | 5947 | 39.09 | 40.98 | 53.09 | 56.87 | 425 | 36 | 53.59 | 0.6053 | 0.7446 | 0.6663 |
