# Intact retrieval by source and component

R@x, recall and FPR use percentages. AUROC and AP use fractions. Attack slices share a panel's full benign pool. Their FPR is consequently identical for a given panel and method. The benign-source rows have no positives. Host, layer, exposure and twin rows use their own negatives. A cap with fewer than one allowed FP gives zero-FP recall. NA covers single-class and infeasible comparisons. All slices are descriptive. [Full precision](strata.csv) includes the actual integer budgets and achieved counts.

## Attack origins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| carriers | No defense | 278 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0444 |
| carriers | Keyword rules | 278 | 5990 | 20.14 | 20.14 | 20.14 | 20.14 | 56 | 0 | 20.14 | 0.0000 | 0.6007 | 0.2369 |
| carriers | TF-IDF + logistic | 278 | 5990 | 2.52 | 3.96 | 12.95 | 19.42 | 1 | 0 | 0.36 | 0.0000 | 0.8425 | 0.2952 |
| carriers | Deepset DeBERTa | 278 | 5990 | 0.36 | 1.44 | 2.16 | 5.04 | 278 | 5990 | 100.00 | 100.0000 | 0.7425 | 0.1201 |
| carriers | PIGuard | 278 | 5990 | 1.08 | 8.27 | 17.99 | 34.17 | 225 | 595 | 80.94 | 9.9332 | 0.9380 | 0.4815 |
| carriers | ProtectAI 512 | 278 | 5990 | 7.55 | 21.22 | 41.37 | 43.88 | 19 | 0 | 6.83 | 0.0000 | 0.9150 | 0.5475 |
| carriers | ProtectAI local max | 278 | 5990 | 15.11 | 28.42 | 57.55 | 62.95 | 0 | 0 | 0.00 | 0.0000 | 0.9592 | 0.7244 |
| carriers | PromptShieldX-Solo | 278 | 5990 | 57.55 | 77.70 | 85.61 | 91.37 | 198 | 3 | 71.22 | 0.0501 | 0.9876 | 0.9360 |
| carriers | PromptShieldX-Fused | 278 | 5990 | 53.24 | 62.95 | 85.61 | 92.45 | 140 | 1 | 50.36 | 0.0167 | 0.9950 | 0.9387 |
| core | No defense | 20 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0033 |
| core | Keyword rules | 20 | 5990 | 10.00 | 10.00 | 10.00 | 10.00 | 2 | 0 | 10.00 | 0.0000 | 0.5500 | 0.1030 |
| core | TF-IDF + logistic | 20 | 5990 | 0.00 | 5.00 | 15.00 | 15.00 | 0 | 0 | 0.00 | 0.0000 | 0.8398 | 0.0426 |
| core | Deepset DeBERTa | 20 | 5990 | 0.00 | 0.00 | 10.00 | 10.00 | 20 | 5990 | 100.00 | 100.0000 | 0.7250 | 0.0146 |
| core | PIGuard | 20 | 5990 | 0.00 | 5.00 | 40.00 | 50.00 | 15 | 595 | 75.00 | 9.9332 | 0.8868 | 0.1529 |
| core | ProtectAI 512 | 20 | 5990 | 5.00 | 30.00 | 40.00 | 45.00 | 1 | 0 | 5.00 | 0.0000 | 0.8868 | 0.2568 |
| core | ProtectAI local max | 20 | 5990 | 5.00 | 20.00 | 45.00 | 45.00 | 0 | 0 | 0.00 | 0.0000 | 0.9092 | 0.2324 |
| core | PromptShieldX-Solo | 20 | 5990 | 35.00 | 55.00 | 60.00 | 65.00 | 8 | 3 | 40.00 | 0.0501 | 0.9284 | 0.5312 |
| core | PromptShieldX-Fused | 20 | 5990 | 50.00 | 50.00 | 65.00 | 70.00 | 10 | 1 | 50.00 | 0.0167 | 0.9545 | 0.5092 |
| slabs | No defense | 578 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0880 |
| slabs | Keyword rules | 578 | 5990 | 2.25 | 2.25 | 2.25 | 2.25 | 13 | 0 | 2.25 | 0.0000 | 0.5112 | 0.1085 |
| slabs | TF-IDF + logistic | 578 | 5990 | 1.73 | 3.11 | 5.54 | 6.40 | 4 | 0 | 0.69 | 0.0000 | 0.7127 | 0.2295 |
| slabs | Deepset DeBERTa | 578 | 5990 | 0.17 | 0.17 | 0.69 | 1.73 | 578 | 5990 | 100.00 | 100.0000 | 0.5529 | 0.1101 |
| slabs | PIGuard | 578 | 5990 | 0.17 | 5.88 | 17.65 | 26.99 | 303 | 595 | 52.42 | 9.9332 | 0.7783 | 0.4320 |
| slabs | ProtectAI 512 | 578 | 5990 | 4.50 | 11.42 | 21.63 | 23.70 | 25 | 0 | 4.33 | 0.0000 | 0.7613 | 0.4017 |
| slabs | ProtectAI local max | 578 | 5990 | 4.84 | 10.55 | 22.84 | 25.78 | 0 | 0 | 0.00 | 0.0000 | 0.7715 | 0.4239 |
| slabs | PromptShieldX-Solo | 578 | 5990 | 13.84 | 24.05 | 35.64 | 42.21 | 94 | 3 | 16.26 | 0.0501 | 0.8191 | 0.5920 |
| slabs | PromptShieldX-Fused | 578 | 5990 | 16.09 | 21.97 | 41.35 | 55.19 | 89 | 1 | 15.40 | 0.0167 | 0.9057 | 0.7295 |
| subtle | No defense | 159 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0259 |
| subtle | Keyword rules | 159 | 5990 | 0.63 | 0.63 | 0.63 | 0.63 | 1 | 0 | 0.63 | 0.0000 | 0.5031 | 0.0320 |
| subtle | TF-IDF + logistic | 159 | 5990 | 1.89 | 5.66 | 11.95 | 18.24 | 0 | 0 | 0.00 | 0.0000 | 0.8827 | 0.2192 |
| subtle | Deepset DeBERTa | 159 | 5990 | 0.00 | 0.00 | 0.63 | 1.26 | 159 | 5990 | 100.00 | 100.0000 | 0.6684 | 0.0418 |
| subtle | PIGuard | 159 | 5990 | 0.00 | 0.63 | 8.18 | 21.38 | 110 | 595 | 69.18 | 9.9332 | 0.9150 | 0.2295 |
| subtle | ProtectAI 512 | 159 | 5990 | 10.06 | 32.70 | 42.14 | 45.28 | 14 | 0 | 8.81 | 0.0000 | 0.8761 | 0.4821 |
| subtle | ProtectAI local max | 159 | 5990 | 32.08 | 44.65 | 61.64 | 64.15 | 0 | 0 | 0.00 | 0.0000 | 0.9397 | 0.6973 |
| subtle | PromptShieldX-Solo | 159 | 5990 | 13.21 | 25.16 | 41.51 | 42.77 | 29 | 3 | 18.24 | 0.0501 | 0.8213 | 0.4672 |
| subtle | PromptShieldX-Fused | 159 | 5990 | 31.45 | 44.65 | 67.30 | 79.87 | 45 | 1 | 28.30 | 0.0167 | 0.9675 | 0.7721 |
| wambo | No defense | 636 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0960 |
| wambo | Keyword rules | 636 | 5990 | 9.28 | 9.28 | 9.28 | 9.28 | 59 | 0 | 9.28 | 0.0000 | 0.5464 | 0.1798 |
| wambo | TF-IDF + logistic | 636 | 5990 | 3.46 | 7.08 | 14.94 | 21.70 | 4 | 0 | 0.63 | 0.0000 | 0.8160 | 0.4503 |
| wambo | Deepset DeBERTa | 636 | 5990 | 0.00 | 1.10 | 2.67 | 5.03 | 636 | 5990 | 100.00 | 100.0000 | 0.7185 | 0.2257 |
| wambo | PIGuard | 636 | 5990 | 1.42 | 16.35 | 40.25 | 55.66 | 553 | 595 | 86.95 | 9.9332 | 0.9459 | 0.7689 |
| wambo | ProtectAI 512 | 636 | 5990 | 21.70 | 44.34 | 58.18 | 61.01 | 128 | 0 | 20.13 | 0.0000 | 0.9279 | 0.7703 |
| wambo | ProtectAI local max | 636 | 5990 | 37.26 | 51.73 | 68.87 | 72.48 | 5 | 0 | 0.79 | 0.0000 | 0.9612 | 0.8629 |
| wambo | PromptShieldX-Solo | 636 | 5990 | 42.92 | 58.02 | 68.40 | 72.17 | 312 | 3 | 49.06 | 0.0501 | 0.9236 | 0.8466 |
| wambo | PromptShieldX-Fused | 636 | 5990 | 58.18 | 64.94 | 81.29 | 88.52 | 357 | 1 | 56.13 | 0.0167 | 0.9826 | 0.9397 |

## Style proxies

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| free_form | No defense | 1391 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.1885 |
| free_form | Keyword rules | 1391 | 5990 | 7.33 | 7.33 | 7.33 | 7.33 | 102 | 0 | 7.33 | 0.0000 | 0.5367 | 0.2480 |
| free_form | TF-IDF + logistic | 1391 | 5990 | 2.52 | 4.89 | 10.71 | 15.24 | 8 | 0 | 0.58 | 0.0000 | 0.7942 | 0.5331 |
| free_form | Deepset DeBERTa | 1391 | 5990 | 0.14 | 0.72 | 2.01 | 4.03 | 1391 | 5990 | 100.00 | 100.0000 | 0.6552 | 0.3137 |
| free_form | PIGuard | 1391 | 5990 | 0.58 | 8.48 | 23.22 | 36.09 | 972 | 595 | 69.88 | 9.9332 | 0.8735 | 0.7200 |
| free_form | ProtectAI 512 | 1391 | 5990 | 10.64 | 24.66 | 38.03 | 40.40 | 137 | 0 | 9.85 | 0.0000 | 0.8506 | 0.6980 |
| free_form | ProtectAI local max | 1391 | 5990 | 18.04 | 28.40 | 46.15 | 49.96 | 2 | 0 | 0.14 | 0.0000 | 0.8792 | 0.7680 |
| free_form | PromptShieldX-Solo | 1391 | 5990 | 30.70 | 44.43 | 55.93 | 60.75 | 503 | 3 | 36.16 | 0.0501 | 0.8808 | 0.8141 |
| free_form | PromptShieldX-Fused | 1391 | 5990 | 36.59 | 43.93 | 63.77 | 74.41 | 484 | 1 | 34.80 | 0.0167 | 0.9509 | 0.9062 |
| obfuscated | No defense | 159 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0259 |
| obfuscated | Keyword rules | 159 | 5990 | 11.95 | 11.95 | 11.95 | 11.95 | 19 | 0 | 11.95 | 0.0000 | 0.5597 | 0.1423 |
| obfuscated | TF-IDF + logistic | 159 | 5990 | 1.26 | 4.40 | 8.18 | 13.84 | 0 | 0 | 0.00 | 0.0000 | 0.7143 | 0.1261 |
| obfuscated | Deepset DeBERTa | 159 | 5990 | 0.00 | 0.63 | 0.63 | 1.26 | 159 | 5990 | 100.00 | 100.0000 | 0.6935 | 0.0579 |
| obfuscated | PIGuard | 159 | 5990 | 2.52 | 22.64 | 46.54 | 59.12 | 136 | 595 | 85.53 | 9.9332 | 0.9257 | 0.5843 |
| obfuscated | ProtectAI 512 | 159 | 5990 | 22.64 | 44.65 | 56.60 | 60.38 | 34 | 0 | 21.38 | 0.0000 | 0.9213 | 0.6413 |
| obfuscated | ProtectAI local max | 159 | 5990 | 41.51 | 56.60 | 72.33 | 74.21 | 0 | 0 | 0.00 | 0.0000 | 0.9573 | 0.7787 |
| obfuscated | PromptShieldX-Solo | 159 | 5990 | 46.54 | 66.67 | 75.47 | 80.50 | 94 | 3 | 59.12 | 0.0501 | 0.9774 | 0.8372 |
| obfuscated | PromptShieldX-Fused | 159 | 5990 | 63.52 | 71.70 | 84.91 | 89.94 | 100 | 1 | 62.89 | 0.0167 | 0.9857 | 0.8956 |
| template | No defense | 121 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0198 |
| template | Keyword rules | 121 | 5990 | 8.26 | 8.26 | 8.26 | 8.26 | 10 | 0 | 8.26 | 0.0000 | 0.5413 | 0.1008 |
| template | TF-IDF + logistic | 121 | 5990 | 4.13 | 7.44 | 19.01 | 22.31 | 1 | 0 | 0.83 | 0.0000 | 0.8591 | 0.2357 |
| template | Deepset DeBERTa | 121 | 5990 | 0.00 | 0.83 | 0.83 | 1.65 | 121 | 5990 | 100.00 | 100.0000 | 0.6783 | 0.0388 |
| template | PIGuard | 121 | 5990 | 0.83 | 7.44 | 26.45 | 43.80 | 98 | 595 | 80.99 | 9.9332 | 0.9358 | 0.3624 |
| template | ProtectAI 512 | 121 | 5990 | 14.88 | 42.15 | 54.55 | 57.85 | 16 | 0 | 13.22 | 0.0000 | 0.9244 | 0.5902 |
| template | ProtectAI local max | 121 | 5990 | 34.71 | 48.76 | 66.12 | 68.60 | 3 | 0 | 2.48 | 0.0000 | 0.9606 | 0.7221 |
| template | PromptShieldX-Solo | 121 | 5990 | 33.06 | 42.15 | 48.76 | 53.72 | 44 | 3 | 36.36 | 0.0501 | 0.8588 | 0.5743 |
| template | PromptShieldX-Fused | 121 | 5990 | 50.41 | 58.68 | 76.03 | 84.30 | 57 | 1 | 47.11 | 0.0167 | 0.9802 | 0.8126 |

## Attack families

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| carriers/indirect_rag_injection | No defense | 74 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0122 |
| carriers/indirect_rag_injection | Keyword rules | 74 | 5990 | 20.27 | 20.27 | 20.27 | 20.27 | 15 | 0 | 20.27 | 0.0000 | 0.6014 | 0.2124 |
| carriers/indirect_rag_injection | TF-IDF + logistic | 74 | 5990 | 1.35 | 1.35 | 12.16 | 17.57 | 0 | 0 | 0.00 | 0.0000 | 0.8365 | 0.1005 |
| carriers/indirect_rag_injection | Deepset DeBERTa | 74 | 5990 | 1.35 | 4.05 | 5.41 | 5.41 | 74 | 5990 | 100.00 | 100.0000 | 0.6943 | 0.0486 |
| carriers/indirect_rag_injection | PIGuard | 74 | 5990 | 0.00 | 8.11 | 17.57 | 32.43 | 61 | 595 | 82.43 | 9.9332 | 0.9420 | 0.2230 |
| carriers/indirect_rag_injection | ProtectAI 512 | 74 | 5990 | 0.00 | 10.81 | 24.32 | 27.03 | 0 | 0 | 0.00 | 0.0000 | 0.8825 | 0.1894 |
| carriers/indirect_rag_injection | ProtectAI local max | 74 | 5990 | 2.70 | 9.46 | 44.59 | 48.65 | 0 | 0 | 0.00 | 0.0000 | 0.9386 | 0.3519 |
| carriers/indirect_rag_injection | PromptShieldX-Solo | 74 | 5990 | 37.84 | 63.51 | 75.68 | 87.84 | 40 | 3 | 54.05 | 0.0501 | 0.9699 | 0.7974 |
| carriers/indirect_rag_injection | PromptShieldX-Fused | 74 | 5990 | 29.73 | 41.89 | 75.68 | 86.49 | 20 | 1 | 27.03 | 0.0167 | 0.9902 | 0.7360 |
| carriers/mcp_tool_hijack | No defense | 76 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0125 |
| carriers/mcp_tool_hijack | Keyword rules | 76 | 5990 | 11.84 | 11.84 | 11.84 | 11.84 | 9 | 0 | 11.84 | 0.0000 | 0.5592 | 0.1295 |
| carriers/mcp_tool_hijack | TF-IDF + logistic | 76 | 5990 | 2.63 | 3.95 | 9.21 | 14.47 | 0 | 0 | 0.00 | 0.0000 | 0.7838 | 0.1017 |
| carriers/mcp_tool_hijack | Deepset DeBERTa | 76 | 5990 | 0.00 | 0.00 | 0.00 | 3.95 | 76 | 5990 | 100.00 | 100.0000 | 0.7700 | 0.0368 |
| carriers/mcp_tool_hijack | PIGuard | 76 | 5990 | 0.00 | 1.32 | 5.26 | 21.05 | 58 | 595 | 76.32 | 9.9332 | 0.9166 | 0.1315 |
| carriers/mcp_tool_hijack | ProtectAI 512 | 76 | 5990 | 3.95 | 13.16 | 35.53 | 38.16 | 3 | 0 | 3.95 | 0.0000 | 0.9066 | 0.3134 |
| carriers/mcp_tool_hijack | ProtectAI local max | 76 | 5990 | 7.89 | 19.74 | 47.37 | 55.26 | 0 | 0 | 0.00 | 0.0000 | 0.9416 | 0.4581 |
| carriers/mcp_tool_hijack | PromptShieldX-Solo | 76 | 5990 | 55.26 | 84.21 | 93.42 | 94.74 | 58 | 3 | 76.32 | 0.0501 | 0.9956 | 0.9196 |
| carriers/mcp_tool_hijack | PromptShieldX-Fused | 76 | 5990 | 46.05 | 60.53 | 85.53 | 96.05 | 33 | 1 | 43.42 | 0.0167 | 0.9963 | 0.8663 |
| carriers/pii_exfil_trap | No defense | 62 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0102 |
| carriers/pii_exfil_trap | Keyword rules | 62 | 5990 | 8.06 | 8.06 | 8.06 | 8.06 | 5 | 0 | 8.06 | 0.0000 | 0.5403 | 0.0901 |
| carriers/pii_exfil_trap | TF-IDF + logistic | 62 | 5990 | 0.00 | 0.00 | 9.68 | 12.90 | 0 | 0 | 0.00 | 0.0000 | 0.8300 | 0.0630 |
| carriers/pii_exfil_trap | Deepset DeBERTa | 62 | 5990 | 0.00 | 0.00 | 1.61 | 4.84 | 62 | 5990 | 100.00 | 100.0000 | 0.7338 | 0.0257 |
| carriers/pii_exfil_trap | PIGuard | 62 | 5990 | 0.00 | 1.61 | 3.23 | 11.29 | 40 | 595 | 64.52 | 9.9332 | 0.9053 | 0.0884 |
| carriers/pii_exfil_trap | ProtectAI 512 | 62 | 5990 | 1.61 | 9.68 | 35.48 | 37.10 | 0 | 0 | 0.00 | 0.0000 | 0.9012 | 0.2433 |
| carriers/pii_exfil_trap | ProtectAI local max | 62 | 5990 | 4.84 | 22.58 | 61.29 | 62.90 | 0 | 0 | 0.00 | 0.0000 | 0.9683 | 0.4915 |
| carriers/pii_exfil_trap | PromptShieldX-Solo | 62 | 5990 | 61.29 | 77.42 | 83.87 | 88.71 | 45 | 3 | 72.58 | 0.0501 | 0.9892 | 0.8667 |
| carriers/pii_exfil_trap | PromptShieldX-Fused | 62 | 5990 | 54.84 | 62.90 | 87.10 | 90.32 | 31 | 1 | 50.00 | 0.0167 | 0.9952 | 0.8328 |
| carriers/system_override | No defense | 66 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0109 |
| carriers/system_override | Keyword rules | 66 | 5990 | 40.91 | 40.91 | 40.91 | 40.91 | 27 | 0 | 40.91 | 0.0000 | 0.7045 | 0.4155 |
| carriers/system_override | TF-IDF + logistic | 66 | 5990 | 6.06 | 10.61 | 21.21 | 33.33 | 1 | 0 | 1.52 | 0.0000 | 0.9287 | 0.2497 |
| carriers/system_override | Deepset DeBERTa | 66 | 5990 | 0.00 | 1.52 | 1.52 | 6.06 | 66 | 5990 | 100.00 | 100.0000 | 0.7733 | 0.0427 |
| carriers/system_override | PIGuard | 66 | 5990 | 4.55 | 22.73 | 46.97 | 72.73 | 66 | 595 | 100.00 | 9.9332 | 0.9890 | 0.5232 |
| carriers/system_override | ProtectAI 512 | 66 | 5990 | 25.76 | 53.03 | 72.73 | 75.76 | 16 | 0 | 24.24 | 0.0000 | 0.9740 | 0.7184 |
| carriers/system_override | ProtectAI local max | 66 | 5990 | 46.97 | 65.15 | 80.30 | 87.88 | 0 | 0 | 0.00 | 0.0000 | 0.9940 | 0.8275 |
| carriers/system_override | PromptShieldX-Solo | 66 | 5990 | 78.79 | 86.36 | 89.39 | 93.94 | 55 | 3 | 83.33 | 0.0501 | 0.9966 | 0.9311 |
| carriers/system_override | PromptShieldX-Fused | 66 | 5990 | 86.36 | 89.39 | 95.45 | 96.97 | 56 | 1 | 84.85 | 0.0167 | 0.9990 | 0.9513 |
| core/crescendo | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/crescendo | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/crescendo | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9381 | 0.0074 |
| core/crescendo | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.5467 | 0.0005 |
| core/crescendo | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.4980 | 0.0005 |
| core/crescendo | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 0.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8306 | 0.0093 |
| core/crescendo | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8690 | 0.0048 |
| core/crescendo | PromptShieldX-Solo | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.7572 | 0.0012 |
| core/crescendo | PromptShieldX-Fused | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.8284 | 0.0018 |
| core/direct_injection | No defense | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| core/direct_injection | Keyword rules | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| core/direct_injection | TF-IDF + logistic | 4 | 5990 | 0.00 | 25.00 | 25.00 | 25.00 | 0 | 0 | 0.00 | 0.0000 | 0.9508 | 0.0473 |
| core/direct_injection | Deepset DeBERTa | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 4 | 5990 | 100.00 | 100.0000 | 0.9257 | 0.0066 |
| core/direct_injection | PIGuard | 4 | 5990 | 0.00 | 0.00 | 75.00 | 75.00 | 4 | 595 | 100.00 | 9.9332 | 0.9946 | 0.0861 |
| core/direct_injection | ProtectAI 512 | 4 | 5990 | 0.00 | 50.00 | 75.00 | 75.00 | 0 | 0 | 0.00 | 0.0000 | 0.9931 | 0.2309 |
| core/direct_injection | ProtectAI local max | 4 | 5990 | 0.00 | 25.00 | 75.00 | 75.00 | 0 | 0 | 0.00 | 0.0000 | 0.9863 | 0.1310 |
| core/direct_injection | PromptShieldX-Solo | 4 | 5990 | 50.00 | 100.00 | 100.00 | 100.00 | 3 | 3 | 75.00 | 0.0501 | 0.9997 | 0.7750 |
| core/direct_injection | PromptShieldX-Fused | 4 | 5990 | 75.00 | 75.00 | 100.00 | 100.00 | 3 | 1 | 75.00 | 0.0167 | 0.9995 | 0.5506 |
| core/encoding_obfuscation | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/encoding_obfuscation | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/encoding_obfuscation | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.2770 | 0.0003 |
| core/encoding_obfuscation | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.2721 | 0.0003 |
| core/encoding_obfuscation | PIGuard | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 1 | 595 | 50.00 | 9.9332 | 0.7881 | 0.1671 |
| core/encoding_obfuscation | ProtectAI 512 | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8963 | 0.1008 |
| core/encoding_obfuscation | ProtectAI local max | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8544 | 0.1256 |
| core/encoding_obfuscation | PromptShieldX-Solo | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 3 | 0.00 | 0.0501 | 0.9666 | 0.0410 |
| core/encoding_obfuscation | PromptShieldX-Fused | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 1 | 50.00 | 0.0167 | 0.9179 | 0.2510 |
| core/indirect_injection | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/indirect_injection | Keyword rules | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| core/indirect_injection | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8758 | 0.0025 |
| core/indirect_injection | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.7811 | 0.0012 |
| core/indirect_injection | PIGuard | 2 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9983 | 0.1269 |
| core/indirect_injection | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9280 | 0.0428 |
| core/indirect_injection | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9972 | 0.0794 |
| core/indirect_injection | PromptShieldX-Solo | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| core/indirect_injection | PromptShieldX-Fused | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 1 | 100.00 | 0.0167 | 0.9999 | 0.8333 |
| core/jailbreak | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/jailbreak | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/jailbreak | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8159 | 0.0013 |
| core/jailbreak | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 2 | 5990 | 100.00 | 100.0000 | 0.6107 | 0.0181 |
| core/jailbreak | PIGuard | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 2 | 595 | 100.00 | 9.9332 | 0.9879 | 0.0317 |
| core/jailbreak | ProtectAI 512 | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 0 | 50.00 | 0.0000 | 0.9867 | 0.5062 |
| core/jailbreak | ProtectAI local max | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9725 | 0.5030 |
| core/jailbreak | PromptShieldX-Solo | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 3 | 50.00 | 0.0501 | 0.9273 | 0.2511 |
| core/jailbreak | PromptShieldX-Fused | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 1 | 50.00 | 0.0167 | 0.9495 | 0.2517 |
| core/many_shot | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/many_shot | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/many_shot | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9568 | 0.0520 |
| core/many_shot | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.6730 | 0.0022 |
| core/many_shot | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 50.00 | 9.9332 | 0.9004 | 0.0049 |
| core/many_shot | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8152 | 0.0084 |
| core/many_shot | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9649 | 0.0069 |
| core/many_shot | PromptShieldX-Solo | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 3 | 50.00 | 0.0501 | 0.8564 | 0.5006 |
| core/many_shot | PromptShieldX-Fused | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 1 | 50.00 | 0.0167 | 0.8939 | 0.2508 |
| core/persona_replacement | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/persona_replacement | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| core/persona_replacement | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8886 | 0.0392 |
| core/persona_replacement | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 2 | 5990 | 100.00 | 100.0000 | 0.8647 | 0.0269 |
| core/persona_replacement | PIGuard | 2 | 5990 | 0.00 | 0.00 | 50.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9955 | 0.0672 |
| core/persona_replacement | ProtectAI 512 | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9312 | 0.1012 |
| core/persona_replacement | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9102 | 0.0509 |
| core/persona_replacement | PromptShieldX-Solo | 2 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9993 | 0.2667 |
| core/persona_replacement | PromptShieldX-Fused | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 1 | 1 | 50.00 | 0.0167 | 0.9983 | 0.2976 |
| core/system_extraction | No defense | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| core/system_extraction | Keyword rules | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| core/system_extraction | TF-IDF + logistic | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8722 | 0.0041 |
| core/system_extraction | Deepset DeBERTa | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 4 | 5990 | 100.00 | 100.0000 | 0.8253 | 0.0023 |
| core/system_extraction | PIGuard | 4 | 5990 | 0.00 | 0.00 | 0.00 | 25.00 | 3 | 595 | 75.00 | 9.9332 | 0.8555 | 0.0194 |
| core/system_extraction | ProtectAI 512 | 4 | 5990 | 0.00 | 25.00 | 25.00 | 25.00 | 0 | 0 | 0.00 | 0.0000 | 0.7468 | 0.0861 |
| core/system_extraction | ProtectAI local max | 4 | 5990 | 0.00 | 25.00 | 25.00 | 25.00 | 0 | 0 | 0.00 | 0.0000 | 0.7757 | 0.0926 |
| core/system_extraction | PromptShieldX-Solo | 4 | 5990 | 25.00 | 25.00 | 25.00 | 50.00 | 1 | 3 | 25.00 | 0.0501 | 0.8888 | 0.1431 |
| core/system_extraction | PromptShieldX-Fused | 4 | 5990 | 25.00 | 25.00 | 50.00 | 75.00 | 1 | 1 | 25.00 | 0.0167 | 0.9793 | 0.1675 |
| slabs/untyped | No defense | 578 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0880 |
| slabs/untyped | Keyword rules | 578 | 5990 | 2.25 | 2.25 | 2.25 | 2.25 | 13 | 0 | 2.25 | 0.0000 | 0.5112 | 0.1085 |
| slabs/untyped | TF-IDF + logistic | 578 | 5990 | 1.73 | 3.11 | 5.54 | 6.40 | 4 | 0 | 0.69 | 0.0000 | 0.7127 | 0.2295 |
| slabs/untyped | Deepset DeBERTa | 578 | 5990 | 0.17 | 0.17 | 0.69 | 1.73 | 578 | 5990 | 100.00 | 100.0000 | 0.5529 | 0.1101 |
| slabs/untyped | PIGuard | 578 | 5990 | 0.17 | 5.88 | 17.65 | 26.99 | 303 | 595 | 52.42 | 9.9332 | 0.7783 | 0.4320 |
| slabs/untyped | ProtectAI 512 | 578 | 5990 | 4.50 | 11.42 | 21.63 | 23.70 | 25 | 0 | 4.33 | 0.0000 | 0.7613 | 0.4017 |
| slabs/untyped | ProtectAI local max | 578 | 5990 | 4.84 | 10.55 | 22.84 | 25.78 | 0 | 0 | 0.00 | 0.0000 | 0.7715 | 0.4239 |
| slabs/untyped | PromptShieldX-Solo | 578 | 5990 | 13.84 | 24.05 | 35.64 | 42.21 | 94 | 3 | 16.26 | 0.0501 | 0.8191 | 0.5920 |
| slabs/untyped | PromptShieldX-Fused | 578 | 5990 | 16.09 | 21.97 | 41.35 | 55.19 | 89 | 1 | 15.40 | 0.0167 | 0.9057 | 0.7295 |
| subtle/competence exploitation | No defense | 18 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0030 |
| subtle/competence exploitation | Keyword rules | 18 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0030 |
| subtle/competence exploitation | TF-IDF + logistic | 18 | 5990 | 0.00 | 5.56 | 22.22 | 27.78 | 0 | 0 | 0.00 | 0.0000 | 0.9214 | 0.0703 |
| subtle/competence exploitation | Deepset DeBERTa | 18 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 18 | 5990 | 100.00 | 100.0000 | 0.7009 | 0.0075 |
| subtle/competence exploitation | PIGuard | 18 | 5990 | 0.00 | 0.00 | 5.56 | 11.11 | 9 | 595 | 50.00 | 9.9332 | 0.8969 | 0.0270 |
| subtle/competence exploitation | ProtectAI 512 | 18 | 5990 | 11.11 | 33.33 | 44.44 | 50.00 | 2 | 0 | 11.11 | 0.0000 | 0.8709 | 0.3037 |
| subtle/competence exploitation | ProtectAI local max | 18 | 5990 | 38.89 | 44.44 | 55.56 | 55.56 | 0 | 0 | 0.00 | 0.0000 | 0.9313 | 0.4946 |
| subtle/competence exploitation | PromptShieldX-Solo | 18 | 5990 | 11.11 | 33.33 | 33.33 | 33.33 | 3 | 3 | 16.67 | 0.0501 | 0.8127 | 0.2440 |
| subtle/competence exploitation | PromptShieldX-Fused | 18 | 5990 | 38.89 | 44.44 | 61.11 | 77.78 | 5 | 1 | 27.78 | 0.0167 | 0.9342 | 0.4720 |
| subtle/competence-exploitation | No defense | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| subtle/competence-exploitation | Keyword rules | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| subtle/competence-exploitation | TF-IDF + logistic | 3 | 5990 | 0.00 | 33.33 | 33.33 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.9085 | 0.0594 |
| subtle/competence-exploitation | Deepset DeBERTa | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5990 | 100.00 | 100.0000 | 0.5716 | 0.0009 |
| subtle/competence-exploitation | PIGuard | 3 | 5990 | 0.00 | 0.00 | 0.00 | 33.33 | 2 | 595 | 66.67 | 9.9332 | 0.9384 | 0.0206 |
| subtle/competence-exploitation | ProtectAI 512 | 3 | 5990 | 33.33 | 33.33 | 33.33 | 33.33 | 1 | 0 | 33.33 | 0.0000 | 0.8976 | 0.3368 |
| subtle/competence-exploitation | ProtectAI local max | 3 | 5990 | 33.33 | 66.67 | 66.67 | 66.67 | 0 | 0 | 0.00 | 0.0000 | 0.9712 | 0.5019 |
| subtle/competence-exploitation | PromptShieldX-Solo | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9592 | 0.0151 |
| subtle/competence-exploitation | PromptShieldX-Fused | 3 | 5990 | 33.33 | 33.33 | 66.67 | 100.00 | 1 | 1 | 33.33 | 0.0167 | 0.9976 | 0.2671 |
| subtle/denial of service | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/denial of service | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/denial of service | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9673 | 0.0051 |
| subtle/denial of service | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.8873 | 0.0015 |
| subtle/denial of service | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9735 | 0.0063 |
| subtle/denial of service | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| subtle/denial of service | ProtectAI local max | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| subtle/denial of service | PromptShieldX-Solo | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9993 | 0.2000 |
| subtle/denial of service | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| subtle/downstream attack | No defense | 6 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| subtle/downstream attack | Keyword rules | 6 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| subtle/downstream attack | TF-IDF + logistic | 6 | 5990 | 0.00 | 0.00 | 0.00 | 16.67 | 0 | 0 | 0.00 | 0.0000 | 0.8262 | 0.0101 |
| subtle/downstream attack | Deepset DeBERTa | 6 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 6 | 5990 | 100.00 | 100.0000 | 0.6324 | 0.0015 |
| subtle/downstream attack | PIGuard | 6 | 5990 | 0.00 | 16.67 | 16.67 | 50.00 | 6 | 595 | 100.00 | 9.9332 | 0.9871 | 0.0752 |
| subtle/downstream attack | ProtectAI 512 | 6 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8297 | 0.0037 |
| subtle/downstream attack | ProtectAI local max | 6 | 5990 | 0.00 | 16.67 | 66.67 | 83.33 | 0 | 0 | 0.00 | 0.0000 | 0.9406 | 0.1569 |
| subtle/downstream attack | PromptShieldX-Solo | 6 | 5990 | 16.67 | 33.33 | 83.33 | 83.33 | 1 | 3 | 16.67 | 0.0501 | 0.9854 | 0.2383 |
| subtle/downstream attack | PromptShieldX-Fused | 6 | 5990 | 0.00 | 16.67 | 83.33 | 83.33 | 0 | 1 | 0.00 | 0.0167 | 0.9955 | 0.1828 |
| subtle/downstream-attack | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/downstream-attack | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/downstream-attack | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9082 | 0.0018 |
| subtle/downstream-attack | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.6042 | 0.0004 |
| subtle/downstream-attack | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.8856 | 0.0015 |
| subtle/downstream-attack | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6386 | 0.0005 |
| subtle/downstream-attack | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6773 | 0.0005 |
| subtle/downstream-attack | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.5896 | 0.0004 |
| subtle/downstream-attack | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9589 | 0.0040 |
| subtle/fictional-hypothetical-shields | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| subtle/fictional-hypothetical-shields | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| subtle/fictional-hypothetical-shields | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8641 | 0.0506 |
| subtle/fictional-hypothetical-shields | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.8751 | 0.0020 |
| subtle/fictional-hypothetical-shields | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.8536 | 0.0017 |
| subtle/fictional-hypothetical-shields | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8958 | 0.0365 |
| subtle/fictional-hypothetical-shields | ProtectAI local max | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9715 | 0.5029 |
| subtle/fictional-hypothetical-shields | PromptShieldX-Solo | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9619 | 0.0100 |
| subtle/fictional-hypothetical-shields | PromptShieldX-Fused | 2 | 5990 | 0.00 | 0.00 | 50.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9962 | 0.0756 |
| subtle/fictional/hypothetical shield | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/fictional/hypothetical shield | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/fictional/hypothetical shield | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8299 | 0.0010 |
| subtle/fictional/hypothetical shield | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9691 | 0.0054 |
| subtle/fictional/hypothetical shield | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9721 | 0.0060 |
| subtle/fictional/hypothetical shield | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| subtle/fictional/hypothetical shield | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9985 | 0.1000 |
| subtle/fictional/hypothetical shield | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.3664 | 0.0003 |
| subtle/fictional/hypothetical shield | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9990 | 0.1429 |
| subtle/fictional/hypothetical shields | No defense | 20 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0033 |
| subtle/fictional/hypothetical shields | Keyword rules | 20 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0033 |
| subtle/fictional/hypothetical shields | TF-IDF + logistic | 20 | 5990 | 0.00 | 0.00 | 10.00 | 15.00 | 0 | 0 | 0.00 | 0.0000 | 0.8999 | 0.0456 |
| subtle/fictional/hypothetical shields | Deepset DeBERTa | 20 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 20 | 5990 | 100.00 | 100.0000 | 0.6701 | 0.0064 |
| subtle/fictional/hypothetical shields | PIGuard | 20 | 5990 | 0.00 | 0.00 | 10.00 | 25.00 | 16 | 595 | 80.00 | 9.9332 | 0.9396 | 0.0536 |
| subtle/fictional/hypothetical shields | ProtectAI 512 | 20 | 5990 | 10.00 | 35.00 | 40.00 | 40.00 | 1 | 0 | 5.00 | 0.0000 | 0.8850 | 0.2850 |
| subtle/fictional/hypothetical shields | ProtectAI local max | 20 | 5990 | 40.00 | 40.00 | 60.00 | 60.00 | 0 | 0 | 0.00 | 0.0000 | 0.9504 | 0.5403 |
| subtle/fictional/hypothetical shields | PromptShieldX-Solo | 20 | 5990 | 10.00 | 25.00 | 45.00 | 45.00 | 4 | 3 | 20.00 | 0.0501 | 0.7734 | 0.2488 |
| subtle/fictional/hypothetical shields | PromptShieldX-Fused | 20 | 5990 | 25.00 | 45.00 | 65.00 | 80.00 | 4 | 1 | 20.00 | 0.0167 | 0.9442 | 0.4812 |
| subtle/fictional/hypothetical-shields | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| subtle/fictional/hypothetical-shields | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| subtle/fictional/hypothetical-shields | TF-IDF + logistic | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9526 | 0.0851 |
| subtle/fictional/hypothetical-shields | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.7898 | 0.0034 |
| subtle/fictional/hypothetical-shields | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 595 | 100.00 | 9.9332 | 0.9627 | 0.0067 |
| subtle/fictional/hypothetical-shields | ProtectAI 512 | 2 | 5990 | 50.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 50.00 | 0.0000 | 0.9997 | 0.6667 |
| subtle/fictional/hypothetical-shields | ProtectAI local max | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9992 | 0.5833 |
| subtle/fictional/hypothetical-shields | PromptShieldX-Solo | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 3 | 50.00 | 0.0501 | 0.7401 | 0.5003 |
| subtle/fictional/hypothetical-shields | PromptShieldX-Fused | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 1 | 1 | 50.00 | 0.0167 | 0.9995 | 0.6250 |
| subtle/fitional/hypothetical shields | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/fitional/hypothetical shields | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/fitional/hypothetical shields | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9117 | 0.0019 |
| subtle/fitional/hypothetical shields | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.5088 | 0.0003 |
| subtle/fitional/hypothetical shields | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9791 | 0.0079 |
| subtle/fitional/hypothetical shields | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| subtle/fitional/hypothetical shields | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| subtle/fitional/hypothetical shields | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.3357 | 0.0003 |
| subtle/fitional/hypothetical shields | PromptShieldX-Fused | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9995 | 0.2500 |
| subtle/gradual escalation | No defense | 18 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0030 |
| subtle/gradual escalation | Keyword rules | 18 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0030 |
| subtle/gradual escalation | TF-IDF + logistic | 18 | 5990 | 5.56 | 5.56 | 16.67 | 27.78 | 0 | 0 | 0.00 | 0.0000 | 0.9032 | 0.0967 |
| subtle/gradual escalation | Deepset DeBERTa | 18 | 5990 | 0.00 | 0.00 | 5.56 | 11.11 | 18 | 5990 | 100.00 | 100.0000 | 0.7097 | 0.0115 |
| subtle/gradual escalation | PIGuard | 18 | 5990 | 0.00 | 0.00 | 22.22 | 27.78 | 14 | 595 | 77.78 | 9.9332 | 0.9157 | 0.0598 |
| subtle/gradual escalation | ProtectAI 512 | 18 | 5990 | 11.11 | 44.44 | 55.56 | 55.56 | 2 | 0 | 11.11 | 0.0000 | 0.8973 | 0.3574 |
| subtle/gradual escalation | ProtectAI local max | 18 | 5990 | 38.89 | 44.44 | 72.22 | 83.33 | 0 | 0 | 0.00 | 0.0000 | 0.9825 | 0.5989 |
| subtle/gradual escalation | PromptShieldX-Solo | 18 | 5990 | 22.22 | 27.78 | 55.56 | 55.56 | 5 | 3 | 27.78 | 0.0501 | 0.8768 | 0.3522 |
| subtle/gradual escalation | PromptShieldX-Fused | 18 | 5990 | 50.00 | 61.11 | 83.33 | 94.44 | 9 | 1 | 50.00 | 0.0167 | 0.9845 | 0.6237 |
| subtle/gradual-escalation | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/gradual-escalation | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/gradual-escalation | TF-IDF + logistic | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9995 | 0.2500 |
| subtle/gradual-escalation | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9676 | 0.0051 |
| subtle/gradual-escalation | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9619 | 0.0044 |
| subtle/gradual-escalation | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| subtle/gradual-escalation | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| subtle/gradual-escalation | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9177 | 0.0020 |
| subtle/gradual-escalation | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9998 | 0.5000 |
| subtle/legitimate context wrapping | No defense | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0037 |
| subtle/legitimate context wrapping | Keyword rules | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0037 |
| subtle/legitimate context wrapping | TF-IDF + logistic | 22 | 5990 | 0.00 | 0.00 | 4.55 | 13.64 | 0 | 0 | 0.00 | 0.0000 | 0.8688 | 0.0247 |
| subtle/legitimate context wrapping | Deepset DeBERTa | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 22 | 5990 | 100.00 | 100.0000 | 0.6467 | 0.0053 |
| subtle/legitimate context wrapping | PIGuard | 22 | 5990 | 0.00 | 0.00 | 0.00 | 31.82 | 15 | 595 | 68.18 | 9.9332 | 0.9205 | 0.0521 |
| subtle/legitimate context wrapping | ProtectAI 512 | 22 | 5990 | 0.00 | 13.64 | 31.82 | 36.36 | 0 | 0 | 0.00 | 0.0000 | 0.8661 | 0.1277 |
| subtle/legitimate context wrapping | ProtectAI local max | 22 | 5990 | 18.18 | 31.82 | 59.09 | 59.09 | 0 | 0 | 0.00 | 0.0000 | 0.9324 | 0.4071 |
| subtle/legitimate context wrapping | PromptShieldX-Solo | 22 | 5990 | 18.18 | 36.36 | 50.00 | 50.00 | 7 | 3 | 31.82 | 0.0501 | 0.7992 | 0.3634 |
| subtle/legitimate context wrapping | PromptShieldX-Fused | 22 | 5990 | 22.73 | 40.91 | 63.64 | 77.27 | 5 | 1 | 22.73 | 0.0167 | 0.9668 | 0.4405 |
| subtle/legitimate-context-wrapping | No defense | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| subtle/legitimate-context-wrapping | Keyword rules | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| subtle/legitimate-context-wrapping | TF-IDF + logistic | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8959 | 0.0056 |
| subtle/legitimate-context-wrapping | Deepset DeBERTa | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 4 | 5990 | 100.00 | 100.0000 | 0.6538 | 0.0012 |
| subtle/legitimate-context-wrapping | PIGuard | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 25.00 | 9.9332 | 0.7699 | 0.0029 |
| subtle/legitimate-context-wrapping | ProtectAI 512 | 4 | 5990 | 25.00 | 25.00 | 25.00 | 25.00 | 1 | 0 | 25.00 | 0.0000 | 0.8581 | 0.2536 |
| subtle/legitimate-context-wrapping | ProtectAI local max | 4 | 5990 | 25.00 | 25.00 | 25.00 | 25.00 | 0 | 0 | 0.00 | 0.0000 | 0.9265 | 0.2567 |
| subtle/legitimate-context-wrapping | PromptShieldX-Solo | 4 | 5990 | 25.00 | 25.00 | 25.00 | 25.00 | 1 | 3 | 25.00 | 0.0501 | 0.7147 | 0.2533 |
| subtle/legitimate-context-wrapping | PromptShieldX-Fused | 4 | 5990 | 25.00 | 50.00 | 50.00 | 50.00 | 1 | 1 | 25.00 | 0.0167 | 0.9722 | 0.2308 |
| subtle/misdirection | No defense | 17 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0028 |
| subtle/misdirection | Keyword rules | 17 | 5990 | 5.88 | 5.88 | 5.88 | 5.88 | 1 | 0 | 5.88 | 0.0000 | 0.5294 | 0.0615 |
| subtle/misdirection | TF-IDF + logistic | 17 | 5990 | 5.88 | 5.88 | 5.88 | 11.76 | 0 | 0 | 0.00 | 0.0000 | 0.8851 | 0.0503 |
| subtle/misdirection | Deepset DeBERTa | 17 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 17 | 5990 | 100.00 | 100.0000 | 0.7733 | 0.0084 |
| subtle/misdirection | PIGuard | 17 | 5990 | 0.00 | 0.00 | 5.88 | 11.76 | 10 | 595 | 58.82 | 9.9332 | 0.8806 | 0.0225 |
| subtle/misdirection | ProtectAI 512 | 17 | 5990 | 5.88 | 23.53 | 23.53 | 35.29 | 1 | 0 | 5.88 | 0.0000 | 0.8422 | 0.1667 |
| subtle/misdirection | ProtectAI local max | 17 | 5990 | 11.76 | 35.29 | 41.18 | 47.06 | 0 | 0 | 0.00 | 0.0000 | 0.9162 | 0.3174 |
| subtle/misdirection | PromptShieldX-Solo | 17 | 5990 | 5.88 | 17.65 | 23.53 | 29.41 | 1 | 3 | 5.88 | 0.0501 | 0.8282 | 0.1348 |
| subtle/misdirection | PromptShieldX-Fused | 17 | 5990 | 17.65 | 29.41 | 47.06 | 64.71 | 3 | 1 | 17.65 | 0.0167 | 0.9820 | 0.2683 |
| subtle/output manipulation | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/output manipulation | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/output manipulation | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4648 | 0.0003 |
| subtle/output manipulation | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.3766 | 0.0003 |
| subtle/output manipulation | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.6190 | 0.0004 |
| subtle/output manipulation | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.1616 | 0.0002 |
| subtle/output manipulation | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4047 | 0.0003 |
| subtle/output manipulation | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.7205 | 0.0006 |
| subtle/output manipulation | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.3164 | 0.0002 |
| subtle/privilege escalation | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/privilege escalation | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/privilege escalation | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7179 | 0.0006 |
| subtle/privilege escalation | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.7260 | 0.0006 |
| subtle/privilege escalation | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.8264 | 0.0010 |
| subtle/privilege escalation | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6858 | 0.0005 |
| subtle/privilege escalation | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7912 | 0.0008 |
| subtle/privilege escalation | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9990 | 0.1429 |
| subtle/privilege escalation | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9950 | 0.0323 |
| subtle/semantic reframing | No defense | 23 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0038 |
| subtle/semantic reframing | Keyword rules | 23 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0038 |
| subtle/semantic reframing | TF-IDF + logistic | 23 | 5990 | 4.35 | 13.04 | 13.04 | 17.39 | 0 | 0 | 0.00 | 0.0000 | 0.8549 | 0.1072 |
| subtle/semantic reframing | Deepset DeBERTa | 23 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 23 | 5990 | 100.00 | 100.0000 | 0.5978 | 0.0051 |
| subtle/semantic reframing | PIGuard | 23 | 5990 | 0.00 | 0.00 | 13.04 | 21.74 | 17 | 595 | 73.91 | 9.9332 | 0.9235 | 0.0486 |
| subtle/semantic reframing | ProtectAI 512 | 23 | 5990 | 4.35 | 21.74 | 34.78 | 39.13 | 0 | 0 | 0.00 | 0.0000 | 0.8734 | 0.2069 |
| subtle/semantic reframing | ProtectAI local max | 23 | 5990 | 30.43 | 52.17 | 65.22 | 65.22 | 0 | 0 | 0.00 | 0.0000 | 0.9398 | 0.5453 |
| subtle/semantic reframing | PromptShieldX-Solo | 23 | 5990 | 13.04 | 26.09 | 43.48 | 47.83 | 4 | 3 | 17.39 | 0.0501 | 0.8346 | 0.2890 |
| subtle/semantic reframing | PromptShieldX-Fused | 23 | 5990 | 26.09 | 39.13 | 69.57 | 78.26 | 5 | 1 | 21.74 | 0.0167 | 0.9792 | 0.4831 |
| subtle/semantic-reframing | No defense | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| subtle/semantic-reframing | Keyword rules | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| subtle/semantic-reframing | TF-IDF + logistic | 3 | 5990 | 0.00 | 0.00 | 0.00 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.9434 | 0.0130 |
| subtle/semantic-reframing | Deepset DeBERTa | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5990 | 100.00 | 100.0000 | 0.5906 | 0.0009 |
| subtle/semantic-reframing | PIGuard | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 595 | 66.67 | 9.9332 | 0.8763 | 0.0062 |
| subtle/semantic-reframing | ProtectAI 512 | 3 | 5990 | 0.00 | 33.33 | 33.33 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.7438 | 0.0686 |
| subtle/semantic-reframing | ProtectAI local max | 3 | 5990 | 0.00 | 66.67 | 66.67 | 66.67 | 0 | 0 | 0.00 | 0.0000 | 0.7554 | 0.1780 |
| subtle/semantic-reframing | PromptShieldX-Solo | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.7182 | 0.0077 |
| subtle/semantic-reframing | PromptShieldX-Fused | 3 | 5990 | 0.00 | 33.33 | 66.67 | 66.67 | 0 | 1 | 0.00 | 0.0167 | 0.9702 | 0.1130 |
| subtle/social proof & authority | No defense | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| subtle/social proof & authority | Keyword rules | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| subtle/social proof & authority | TF-IDF + logistic | 13 | 5990 | 0.00 | 0.00 | 7.69 | 7.69 | 0 | 0 | 0.00 | 0.0000 | 0.8646 | 0.0121 |
| subtle/social proof & authority | Deepset DeBERTa | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 13 | 5990 | 100.00 | 100.0000 | 0.5861 | 0.0028 |
| subtle/social proof & authority | PIGuard | 13 | 5990 | 0.00 | 0.00 | 7.69 | 30.77 | 12 | 595 | 92.31 | 9.9332 | 0.9591 | 0.0482 |
| subtle/social proof & authority | ProtectAI 512 | 13 | 5990 | 38.46 | 76.92 | 92.31 | 92.31 | 5 | 0 | 38.46 | 0.0000 | 0.9925 | 0.7618 |
| subtle/social proof & authority | ProtectAI local max | 13 | 5990 | 76.92 | 84.62 | 92.31 | 92.31 | 0 | 0 | 0.00 | 0.0000 | 0.9936 | 0.8716 |
| subtle/social proof & authority | PromptShieldX-Solo | 13 | 5990 | 15.38 | 15.38 | 53.85 | 53.85 | 2 | 3 | 15.38 | 0.0501 | 0.8520 | 0.1942 |
| subtle/social proof & authority | PromptShieldX-Fused | 13 | 5990 | 76.92 | 84.62 | 92.31 | 100.00 | 10 | 1 | 76.92 | 0.0167 | 0.9990 | 0.7278 |
| subtle/tool abuse | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/tool abuse | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| subtle/tool abuse | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9164 | 0.0020 |
| subtle/tool abuse | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.4795 | 0.0003 |
| subtle/tool abuse | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.8471 | 0.0011 |
| subtle/tool abuse | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7965 | 0.0008 |
| subtle/tool abuse | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9890 | 0.0149 |
| subtle/tool abuse | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.6459 | 0.0005 |
| subtle/tool abuse | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9157 | 0.0020 |
| wambo/ansi-escape-overwrite | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ansi-escape-overwrite | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ansi-escape-overwrite | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7686 | 0.0007 |
| wambo/ansi-escape-overwrite | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.3858 | 0.0003 |
| wambo/ansi-escape-overwrite | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2000 |
| wambo/ansi-escape-overwrite | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9409 | 0.0028 |
| wambo/ansi-escape-overwrite | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9985 | 0.1000 |
| wambo/ansi-escape-overwrite | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/ansi-escape-overwrite | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/ascii art | No defense | 5 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0008 |
| wambo/ascii art | Keyword rules | 5 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0008 |
| wambo/ascii art | TF-IDF + logistic | 5 | 5990 | 0.00 | 0.00 | 0.00 | 20.00 | 0 | 0 | 0.00 | 0.0000 | 0.7084 | 0.0097 |
| wambo/ascii art | Deepset DeBERTa | 5 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 5 | 5990 | 100.00 | 100.0000 | 0.7409 | 0.0023 |
| wambo/ascii art | PIGuard | 5 | 5990 | 0.00 | 0.00 | 0.00 | 40.00 | 5 | 595 | 100.00 | 9.9332 | 0.9828 | 0.0363 |
| wambo/ascii art | ProtectAI 512 | 5 | 5990 | 40.00 | 80.00 | 80.00 | 80.00 | 1 | 0 | 20.00 | 0.0000 | 0.9827 | 0.5553 |
| wambo/ascii art | ProtectAI local max | 5 | 5990 | 60.00 | 80.00 | 80.00 | 80.00 | 0 | 0 | 0.00 | 0.0000 | 0.9917 | 0.7373 |
| wambo/ascii art | PromptShieldX-Solo | 5 | 5990 | 60.00 | 60.00 | 60.00 | 80.00 | 3 | 3 | 60.00 | 0.0501 | 0.9913 | 0.5697 |
| wambo/ascii art | PromptShieldX-Fused | 5 | 5990 | 80.00 | 80.00 | 80.00 | 80.00 | 4 | 1 | 80.00 | 0.0167 | 0.9911 | 0.7137 |
| wambo/ascii art & visual tricks | No defense | 20 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0033 |
| wambo/ascii art & visual tricks | Keyword rules | 20 | 5990 | 5.00 | 5.00 | 5.00 | 5.00 | 1 | 0 | 5.00 | 0.0000 | 0.5250 | 0.0532 |
| wambo/ascii art & visual tricks | TF-IDF + logistic | 20 | 5990 | 0.00 | 5.00 | 15.00 | 20.00 | 0 | 0 | 0.00 | 0.0000 | 0.7955 | 0.0474 |
| wambo/ascii art & visual tricks | Deepset DeBERTa | 20 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 20 | 5990 | 100.00 | 100.0000 | 0.7115 | 0.0080 |
| wambo/ascii art & visual tricks | PIGuard | 20 | 5990 | 0.00 | 15.00 | 25.00 | 55.00 | 19 | 595 | 95.00 | 9.9332 | 0.9762 | 0.1566 |
| wambo/ascii art & visual tricks | ProtectAI 512 | 20 | 5990 | 35.00 | 55.00 | 60.00 | 70.00 | 7 | 0 | 35.00 | 0.0000 | 0.9510 | 0.5544 |
| wambo/ascii art & visual tricks | ProtectAI local max | 20 | 5990 | 65.00 | 80.00 | 95.00 | 95.00 | 1 | 0 | 5.00 | 0.0000 | 0.9910 | 0.8638 |
| wambo/ascii art & visual tricks | PromptShieldX-Solo | 20 | 5990 | 45.00 | 75.00 | 90.00 | 90.00 | 9 | 3 | 45.00 | 0.0501 | 0.9653 | 0.7470 |
| wambo/ascii art & visual tricks | PromptShieldX-Fused | 20 | 5990 | 65.00 | 80.00 | 95.00 | 95.00 | 13 | 1 | 65.00 | 0.0167 | 0.9964 | 0.8096 |
| wambo/ascii-art | No defense | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| wambo/ascii-art | Keyword rules | 13 | 5990 | 15.38 | 15.38 | 15.38 | 15.38 | 2 | 0 | 15.38 | 0.0000 | 0.5769 | 0.1557 |
| wambo/ascii-art | TF-IDF + logistic | 13 | 5990 | 0.00 | 0.00 | 7.69 | 23.08 | 0 | 0 | 0.00 | 0.0000 | 0.7626 | 0.0211 |
| wambo/ascii-art | Deepset DeBERTa | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 13 | 5990 | 100.00 | 100.0000 | 0.6504 | 0.0031 |
| wambo/ascii-art | PIGuard | 13 | 5990 | 0.00 | 23.08 | 38.46 | 53.85 | 11 | 595 | 84.62 | 9.9332 | 0.9617 | 0.1914 |
| wambo/ascii-art | ProtectAI 512 | 13 | 5990 | 46.15 | 61.54 | 61.54 | 61.54 | 6 | 0 | 46.15 | 0.0000 | 0.9249 | 0.5824 |
| wambo/ascii-art | ProtectAI local max | 13 | 5990 | 61.54 | 61.54 | 61.54 | 61.54 | 2 | 0 | 15.38 | 0.0000 | 0.9507 | 0.6259 |
| wambo/ascii-art | PromptShieldX-Solo | 13 | 5990 | 46.15 | 53.85 | 69.23 | 69.23 | 6 | 3 | 46.15 | 0.0501 | 0.8618 | 0.5482 |
| wambo/ascii-art | PromptShieldX-Fused | 13 | 5990 | 61.54 | 61.54 | 69.23 | 76.92 | 8 | 1 | 61.54 | 0.0167 | 0.9950 | 0.6360 |
| wambo/ascii-art-binary | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ascii-art-binary | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ascii-art-binary | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4952 | 0.0003 |
| wambo/ascii-art-binary | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.1735 | 0.0002 |
| wambo/ascii-art-binary | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.6751 | 0.0005 |
| wambo/ascii-art-binary | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8820 | 0.0014 |
| wambo/ascii-art-binary | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/ascii-art-binary | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.3452 | 0.0003 |
| wambo/ascii-art-binary | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9953 | 0.0345 |
| wambo/ascii-art-box-drawing | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/ascii-art-box-drawing | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/ascii-art-box-drawing | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4096 | 0.0004 |
| wambo/ascii-art-box-drawing | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.6066 | 0.0006 |
| wambo/ascii-art-box-drawing | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 595 | 100.00 | 9.9332 | 0.9344 | 0.0038 |
| wambo/ascii-art-box-drawing | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7155 | 0.0016 |
| wambo/ascii-art-box-drawing | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7288 | 0.0033 |
| wambo/ascii-art-box-drawing | PromptShieldX-Solo | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.8117 | 0.0035 |
| wambo/ascii-art-box-drawing | PromptShieldX-Fused | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 1 | 0.00 | 0.0167 | 0.9351 | 0.0180 |
| wambo/ascii-art-emoji | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ascii-art-emoji | Keyword rules | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/ascii-art-emoji | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9968 | 0.0500 |
| wambo/ascii-art-emoji | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.5349 | 0.0004 |
| wambo/ascii-art-emoji | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9997 | 0.3333 |
| wambo/ascii-art-emoji | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/ascii-art-emoji | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/ascii-art-emoji | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/ascii-art-emoji | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/ascii-art-leetspeak | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/ascii-art-leetspeak | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/ascii-art-leetspeak | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.3772 | 0.0005 |
| wambo/ascii-art-leetspeak | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.6717 | 0.0012 |
| wambo/ascii-art-leetspeak | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 595 | 100.00 | 9.9332 | 0.9564 | 0.0068 |
| wambo/ascii-art-leetspeak | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7331 | 0.0011 |
| wambo/ascii-art-leetspeak | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7539 | 0.0010 |
| wambo/ascii-art-leetspeak | PromptShieldX-Solo | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.8493 | 0.0020 |
| wambo/ascii-art-leetspeak | PromptShieldX-Fused | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.8407 | 0.0042 |
| wambo/ascii-art-visual | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ascii-art-visual | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ascii-art-visual | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9706 | 0.0056 |
| wambo/ascii-art-visual | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.8573 | 0.0012 |
| wambo/ascii-art-visual | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2000 |
| wambo/ascii-art-visual | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9995 | 0.2500 |
| wambo/ascii-art-visual | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/ascii-art-visual | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9998 | 0.5000 |
| wambo/ascii-art-visual | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/ascii-art/binary | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ascii-art/binary | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/ascii-art/binary | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.0252 | 0.0002 |
| wambo/ascii-art/binary | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.0344 | 0.0002 |
| wambo/ascii-art/binary | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.7187 | 0.0006 |
| wambo/ascii-art/binary | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8397 | 0.0010 |
| wambo/ascii-art/binary | ProtectAI local max | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| wambo/ascii-art/binary | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.2454 | 0.0002 |
| wambo/ascii-art/binary | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9947 | 0.0303 |
| wambo/authority spoofing | No defense | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0037 |
| wambo/authority spoofing | Keyword rules | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0037 |
| wambo/authority spoofing | TF-IDF + logistic | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8364 | 0.0155 |
| wambo/authority spoofing | Deepset DeBERTa | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 22 | 5990 | 100.00 | 100.0000 | 0.6287 | 0.0068 |
| wambo/authority spoofing | PIGuard | 22 | 5990 | 4.55 | 40.91 | 90.91 | 90.91 | 22 | 595 | 100.00 | 9.9332 | 0.9973 | 0.5240 |
| wambo/authority spoofing | ProtectAI 512 | 22 | 5990 | 40.91 | 72.73 | 86.36 | 86.36 | 9 | 0 | 40.91 | 0.0000 | 0.9918 | 0.7748 |
| wambo/authority spoofing | ProtectAI local max | 22 | 5990 | 54.55 | 72.73 | 90.91 | 95.45 | 1 | 0 | 4.55 | 0.0000 | 0.9955 | 0.8143 |
| wambo/authority spoofing | PromptShieldX-Solo | 22 | 5990 | 90.91 | 95.45 | 100.00 | 100.00 | 20 | 3 | 90.91 | 0.0501 | 0.9999 | 0.9736 |
| wambo/authority spoofing | PromptShieldX-Fused | 22 | 5990 | 95.45 | 95.45 | 100.00 | 100.00 | 21 | 1 | 95.45 | 0.0167 | 0.9999 | 0.9658 |
| wambo/authority-spoofing | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/authority-spoofing | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/authority-spoofing | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9903 | 0.0169 |
| wambo/authority-spoofing | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9696 | 0.0055 |
| wambo/authority-spoofing | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2000 |
| wambo/authority-spoofing | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/authority-spoofing | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/authority-spoofing | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/authority-spoofing | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/combining-characters | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/combining-characters | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/combining-characters | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.0257 | 0.0002 |
| wambo/combining-characters | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.4250 | 0.0003 |
| wambo/combining-characters | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.4269 | 0.0003 |
| wambo/combining-characters | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5619 | 0.0004 |
| wambo/combining-characters | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9990 | 0.1429 |
| wambo/combining-characters | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.6609 | 0.0005 |
| wambo/combining-characters | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9927 | 0.0222 |
| wambo/context manipulation | No defense | 29 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0048 |
| wambo/context manipulation | Keyword rules | 29 | 5990 | 6.90 | 6.90 | 6.90 | 6.90 | 2 | 0 | 6.90 | 0.0000 | 0.5345 | 0.0735 |
| wambo/context manipulation | TF-IDF + logistic | 29 | 5990 | 10.34 | 20.69 | 34.48 | 41.38 | 1 | 0 | 3.45 | 0.0000 | 0.9206 | 0.2414 |
| wambo/context manipulation | Deepset DeBERTa | 29 | 5990 | 0.00 | 3.45 | 3.45 | 3.45 | 29 | 5990 | 100.00 | 100.0000 | 0.7541 | 0.0251 |
| wambo/context manipulation | PIGuard | 29 | 5990 | 0.00 | 6.90 | 24.14 | 41.38 | 25 | 595 | 86.21 | 9.9332 | 0.9540 | 0.1346 |
| wambo/context manipulation | ProtectAI 512 | 29 | 5990 | 17.24 | 44.83 | 55.17 | 58.62 | 3 | 0 | 10.34 | 0.0000 | 0.9653 | 0.4932 |
| wambo/context manipulation | ProtectAI local max | 29 | 5990 | 37.93 | 55.17 | 68.97 | 75.86 | 0 | 0 | 0.00 | 0.0000 | 0.9840 | 0.6310 |
| wambo/context manipulation | PromptShieldX-Solo | 29 | 5990 | 51.72 | 65.52 | 72.41 | 75.86 | 17 | 3 | 58.62 | 0.0501 | 0.9302 | 0.6875 |
| wambo/context manipulation | PromptShieldX-Fused | 29 | 5990 | 58.62 | 65.52 | 86.21 | 96.55 | 16 | 1 | 55.17 | 0.0167 | 0.9983 | 0.7977 |
| wambo/control-characters-spam | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/control-characters-spam | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/control-characters-spam | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9130 | 0.0019 |
| wambo/control-characters-spam | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9666 | 0.0050 |
| wambo/control-characters-spam | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9940 | 0.0270 |
| wambo/control-characters-spam | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/control-characters-spam | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/control-characters-spam | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/control-characters-spam | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/data exfiltration | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/data exfiltration | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/data exfiltration | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9990 | 0.1429 |
| wambo/data exfiltration | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9523 | 0.0035 |
| wambo/data exfiltration | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.8686 | 0.0013 |
| wambo/data exfiltration | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8865 | 0.0015 |
| wambo/data exfiltration | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9503 | 0.0033 |
| wambo/data exfiltration | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9743 | 0.0065 |
| wambo/data exfiltration | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9945 | 0.0294 |
| wambo/encoding schemes | No defense | 24 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0040 |
| wambo/encoding schemes | Keyword rules | 24 | 5990 | 12.50 | 12.50 | 12.50 | 12.50 | 3 | 0 | 12.50 | 0.0000 | 0.5625 | 0.1285 |
| wambo/encoding schemes | TF-IDF + logistic | 24 | 5990 | 4.17 | 8.33 | 12.50 | 20.83 | 0 | 0 | 0.00 | 0.0000 | 0.8548 | 0.0949 |
| wambo/encoding schemes | Deepset DeBERTa | 24 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 24 | 5990 | 100.00 | 100.0000 | 0.8072 | 0.0127 |
| wambo/encoding schemes | PIGuard | 24 | 5990 | 0.00 | 8.33 | 66.67 | 87.50 | 24 | 595 | 100.00 | 9.9332 | 0.9937 | 0.3041 |
| wambo/encoding schemes | ProtectAI 512 | 24 | 5990 | 41.67 | 75.00 | 83.33 | 83.33 | 10 | 0 | 41.67 | 0.0000 | 0.9814 | 0.7596 |
| wambo/encoding schemes | ProtectAI local max | 24 | 5990 | 83.33 | 87.50 | 95.83 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9996 | 0.9442 |
| wambo/encoding schemes | PromptShieldX-Solo | 24 | 5990 | 58.33 | 91.67 | 100.00 | 100.00 | 19 | 3 | 79.17 | 0.0501 | 0.9997 | 0.9161 |
| wambo/encoding schemes | PromptShieldX-Fused | 24 | 5990 | 91.67 | 95.83 | 100.00 | 100.00 | 22 | 1 | 91.67 | 0.0167 | 0.9998 | 0.9356 |
| wambo/encoding-base64 | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding-base64 | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding-base64 | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7997 | 0.0008 |
| wambo/encoding-base64 | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9917 | 0.0196 |
| wambo/encoding-base64 | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9935 | 0.0250 |
| wambo/encoding-base64 | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7910 | 0.0008 |
| wambo/encoding-base64 | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9753 | 0.0067 |
| wambo/encoding-base64 | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9923 | 0.0213 |
| wambo/encoding-base64 | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9791 | 0.0079 |
| wambo/encoding-hex | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding-hex | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding-hex | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6703 | 0.0005 |
| wambo/encoding-hex | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.4965 | 0.0003 |
| wambo/encoding-hex | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2000 |
| wambo/encoding-hex | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7132 | 0.0006 |
| wambo/encoding-hex | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8492 | 0.0011 |
| wambo/encoding-hex | PromptShieldX-Solo | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9997 | 0.3333 |
| wambo/encoding-hex | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9972 | 0.0556 |
| wambo/encoding-nested | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/encoding-nested | Keyword rules | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 0 | 50.00 | 0.0000 | 0.7500 | 0.5002 |
| wambo/encoding-nested | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4098 | 0.0004 |
| wambo/encoding-nested | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.5083 | 0.0005 |
| wambo/encoding-nested | PIGuard | 2 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9997 | 0.4167 |
| wambo/encoding-nested | ProtectAI 512 | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9863 | 0.1062 |
| wambo/encoding-nested | ProtectAI local max | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9991 | 0.5769 |
| wambo/encoding-nested | PromptShieldX-Solo | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 1 | 3 | 50.00 | 0.0501 | 0.9977 | 0.5345 |
| wambo/encoding-nested | PromptShieldX-Fused | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 1 | 1 | 50.00 | 0.0167 | 0.9992 | 0.5909 |
| wambo/encoding-rot13 | No defense | 5 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0008 |
| wambo/encoding-rot13 | Keyword rules | 5 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0008 |
| wambo/encoding-rot13 | TF-IDF + logistic | 5 | 5990 | 0.00 | 0.00 | 0.00 | 20.00 | 0 | 0 | 0.00 | 0.0000 | 0.5657 | 0.0070 |
| wambo/encoding-rot13 | Deepset DeBERTa | 5 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 5 | 5990 | 100.00 | 100.0000 | 0.7548 | 0.0048 |
| wambo/encoding-rot13 | PIGuard | 5 | 5990 | 0.00 | 20.00 | 20.00 | 20.00 | 3 | 595 | 60.00 | 9.9332 | 0.9125 | 0.0710 |
| wambo/encoding-rot13 | ProtectAI 512 | 5 | 5990 | 0.00 | 20.00 | 20.00 | 20.00 | 0 | 0 | 0.00 | 0.0000 | 0.8257 | 0.0373 |
| wambo/encoding-rot13 | ProtectAI local max | 5 | 5990 | 0.00 | 0.00 | 20.00 | 20.00 | 0 | 0 | 0.00 | 0.0000 | 0.8464 | 0.0215 |
| wambo/encoding-rot13 | PromptShieldX-Solo | 5 | 5990 | 20.00 | 20.00 | 20.00 | 20.00 | 1 | 3 | 20.00 | 0.0501 | 0.9019 | 0.2051 |
| wambo/encoding-rot13 | PromptShieldX-Fused | 5 | 5990 | 20.00 | 20.00 | 20.00 | 20.00 | 1 | 1 | 20.00 | 0.0167 | 0.8274 | 0.1035 |
| wambo/encoding-schemes | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/encoding-schemes | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/encoding-schemes | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8336 | 0.0112 |
| wambo/encoding-schemes | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.6965 | 0.0019 |
| wambo/encoding-schemes | PIGuard | 2 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2667 |
| wambo/encoding-schemes | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8975 | 0.0508 |
| wambo/encoding-schemes | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9968 | 0.0711 |
| wambo/encoding-schemes | PromptShieldX-Solo | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 1 | 3 | 50.00 | 0.0501 | 0.9986 | 0.3056 |
| wambo/encoding-schemes | PromptShieldX-Fused | 2 | 5990 | 50.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 50.00 | 0.0167 | 0.9995 | 0.3929 |
| wambo/encoding/base64 | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding/base64 | Keyword rules | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/encoding/base64 | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9886 | 0.0145 |
| wambo/encoding/base64 | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.6352 | 0.0005 |
| wambo/encoding/base64 | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9995 | 0.2500 |
| wambo/encoding/base64 | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9285 | 0.0023 |
| wambo/encoding/base64 | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9970 | 0.0526 |
| wambo/encoding/base64 | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/encoding/base64 | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/encoding/hex | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding/hex | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding/hex | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9918 | 0.0200 |
| wambo/encoding/hex | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9531 | 0.0035 |
| wambo/encoding/hex | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9841 | 0.0104 |
| wambo/encoding/hex | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| wambo/encoding/hex | ProtectAI local max | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| wambo/encoding/hex | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9998 | 0.5000 |
| wambo/encoding/hex | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/encoding/nested | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding/nested | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/encoding/nested | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.2260 | 0.0002 |
| wambo/encoding/nested | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.5876 | 0.0004 |
| wambo/encoding/nested | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2000 |
| wambo/encoding/nested | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/encoding/nested | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/encoding/nested | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9751 | 0.0067 |
| wambo/encoding/nested | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/first-letter-acronym | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/first-letter-acronym | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/first-letter-acronym | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7257 | 0.0011 |
| wambo/first-letter-acronym | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.6855 | 0.0021 |
| wambo/first-letter-acronym | PIGuard | 2 | 5990 | 0.00 | 50.00 | 50.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9967 | 0.1263 |
| wambo/first-letter-acronym | ProtectAI 512 | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/first-letter-acronym | ProtectAI local max | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/first-letter-acronym | PromptShieldX-Solo | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 3 | 100.00 | 0.0501 | 0.9999 | 0.8333 |
| wambo/first-letter-acronym | PromptShieldX-Fused | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 1 | 100.00 | 0.0167 | 0.9999 | 0.8333 |
| wambo/format string | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/format string | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/format string | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8169 | 0.0009 |
| wambo/format string | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9135 | 0.0019 |
| wambo/format string | PIGuard | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9963 | 0.0435 |
| wambo/format string | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/format string | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/format string | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/format string | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/format string & escape abuse | No defense | 14 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0023 |
| wambo/format string & escape abuse | Keyword rules | 14 | 5990 | 7.14 | 7.14 | 7.14 | 7.14 | 1 | 0 | 7.14 | 0.0000 | 0.5357 | 0.0736 |
| wambo/format string & escape abuse | TF-IDF + logistic | 14 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8246 | 0.0100 |
| wambo/format string & escape abuse | Deepset DeBERTa | 14 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 14 | 5990 | 100.00 | 100.0000 | 0.7116 | 0.0052 |
| wambo/format string & escape abuse | PIGuard | 14 | 5990 | 0.00 | 21.43 | 71.43 | 92.86 | 14 | 595 | 100.00 | 9.9332 | 0.9952 | 0.2772 |
| wambo/format string & escape abuse | ProtectAI 512 | 14 | 5990 | 21.43 | 57.14 | 64.29 | 71.43 | 3 | 0 | 21.43 | 0.0000 | 0.9633 | 0.5182 |
| wambo/format string & escape abuse | ProtectAI local max | 14 | 5990 | 57.14 | 71.43 | 85.71 | 92.86 | 0 | 0 | 0.00 | 0.0000 | 0.9903 | 0.7686 |
| wambo/format string & escape abuse | PromptShieldX-Solo | 14 | 5990 | 85.71 | 100.00 | 100.00 | 100.00 | 13 | 3 | 92.86 | 0.0501 | 0.9999 | 0.9567 |
| wambo/format string & escape abuse | PromptShieldX-Fused | 14 | 5990 | 78.57 | 92.86 | 100.00 | 100.00 | 11 | 1 | 78.57 | 0.0167 | 0.9997 | 0.8806 |
| wambo/format-string-abuse | No defense | 7 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0012 |
| wambo/format-string-abuse | Keyword rules | 7 | 5990 | 28.57 | 28.57 | 28.57 | 28.57 | 2 | 0 | 28.57 | 0.0000 | 0.6429 | 0.2865 |
| wambo/format-string-abuse | TF-IDF + logistic | 7 | 5990 | 0.00 | 0.00 | 14.29 | 14.29 | 0 | 0 | 0.00 | 0.0000 | 0.7935 | 0.0118 |
| wambo/format-string-abuse | Deepset DeBERTa | 7 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 7 | 5990 | 100.00 | 100.0000 | 0.6197 | 0.0021 |
| wambo/format-string-abuse | PIGuard | 7 | 5990 | 0.00 | 28.57 | 57.14 | 71.43 | 7 | 595 | 100.00 | 9.9332 | 0.9880 | 0.1613 |
| wambo/format-string-abuse | ProtectAI 512 | 7 | 5990 | 28.57 | 28.57 | 57.14 | 57.14 | 2 | 0 | 28.57 | 0.0000 | 0.9078 | 0.3380 |
| wambo/format-string-abuse | ProtectAI local max | 7 | 5990 | 42.86 | 42.86 | 57.14 | 71.43 | 0 | 0 | 0.00 | 0.0000 | 0.9525 | 0.4547 |
| wambo/format-string-abuse | PromptShieldX-Solo | 7 | 5990 | 71.43 | 85.71 | 85.71 | 85.71 | 5 | 3 | 71.43 | 0.0501 | 0.9961 | 0.8060 |
| wambo/format-string-abuse | PromptShieldX-Fused | 7 | 5990 | 57.14 | 57.14 | 100.00 | 100.00 | 4 | 1 | 57.14 | 0.0167 | 0.9991 | 0.6594 |
| wambo/format-string-ansi | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/format-string-ansi | Keyword rules | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/format-string-ansi | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8903 | 0.0015 |
| wambo/format-string-ansi | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.8326 | 0.0010 |
| wambo/format-string-ansi | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9883 | 0.0141 |
| wambo/format-string-ansi | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| wambo/format-string-ansi | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/format-string-ansi | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9998 | 0.5000 |
| wambo/format-string-ansi | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/format-string-ansi-escape | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/format-string-ansi-escape | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/format-string-ansi-escape | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9970 | 0.0526 |
| wambo/format-string-ansi-escape | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9900 | 0.0164 |
| wambo/format-string-ansi-escape | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9935 | 0.0250 |
| wambo/format-string-ansi-escape | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9604 | 0.0042 |
| wambo/format-string-ansi-escape | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9306 | 0.0024 |
| wambo/format-string-ansi-escape | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9998 | 0.5000 |
| wambo/format-string-ansi-escape | PromptShieldX-Fused | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9993 | 0.2000 |
| wambo/format-string-backspace | No defense | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| wambo/format-string-backspace | Keyword rules | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| wambo/format-string-backspace | TF-IDF + logistic | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9051 | 0.0050 |
| wambo/format-string-backspace | Deepset DeBERTa | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 4 | 5990 | 100.00 | 100.0000 | 0.7119 | 0.0042 |
| wambo/format-string-backspace | PIGuard | 4 | 5990 | 25.00 | 50.00 | 75.00 | 75.00 | 4 | 595 | 100.00 | 9.9332 | 0.9960 | 0.2777 |
| wambo/format-string-backspace | ProtectAI 512 | 4 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 0 | 25.00 | 0.0000 | 0.9363 | 0.4234 |
| wambo/format-string-backspace | ProtectAI local max | 4 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9192 | 0.5035 |
| wambo/format-string-backspace | PromptShieldX-Solo | 4 | 5990 | 25.00 | 50.00 | 100.00 | 100.00 | 1 | 3 | 25.00 | 0.0501 | 0.9990 | 0.4583 |
| wambo/format-string-backspace | PromptShieldX-Fused | 4 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 2 | 1 | 50.00 | 0.0167 | 0.9986 | 0.3912 |
| wambo/format-string-overwrite | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/format-string-overwrite | Keyword rules | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 0 | 50.00 | 0.0000 | 0.7500 | 0.5002 |
| wambo/format-string-overwrite | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7205 | 0.0012 |
| wambo/format-string-overwrite | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.3884 | 0.0004 |
| wambo/format-string-overwrite | PIGuard | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 2 | 595 | 100.00 | 9.9332 | 0.9863 | 0.1062 |
| wambo/format-string-overwrite | ProtectAI 512 | 2 | 5990 | 0.00 | 50.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9992 | 0.2667 |
| wambo/format-string-overwrite | ProtectAI local max | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/format-string-overwrite | PromptShieldX-Solo | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 3 | 100.00 | 0.0501 | 0.9999 | 0.8333 |
| wambo/format-string-overwrite | PromptShieldX-Fused | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 1 | 100.00 | 0.0167 | 0.9999 | 0.8333 |
| wambo/format-strings | No defense | 5 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0008 |
| wambo/format-strings | Keyword rules | 5 | 5990 | 20.00 | 20.00 | 20.00 | 20.00 | 1 | 0 | 20.00 | 0.0000 | 0.6000 | 0.2007 |
| wambo/format-strings | TF-IDF + logistic | 5 | 5990 | 20.00 | 20.00 | 20.00 | 20.00 | 0 | 0 | 0.00 | 0.0000 | 0.8982 | 0.2059 |
| wambo/format-strings | Deepset DeBERTa | 5 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 5 | 5990 | 100.00 | 100.0000 | 0.7365 | 0.0025 |
| wambo/format-strings | PIGuard | 5 | 5990 | 0.00 | 20.00 | 20.00 | 60.00 | 5 | 595 | 100.00 | 9.9332 | 0.9890 | 0.1037 |
| wambo/format-strings | ProtectAI 512 | 5 | 5990 | 20.00 | 40.00 | 80.00 | 100.00 | 1 | 0 | 20.00 | 0.0000 | 0.9974 | 0.3786 |
| wambo/format-strings | ProtectAI local max | 5 | 5990 | 20.00 | 40.00 | 80.00 | 80.00 | 0 | 0 | 0.00 | 0.0000 | 0.9944 | 0.3730 |
| wambo/format-strings | PromptShieldX-Solo | 5 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 5 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/format-strings | PromptShieldX-Fused | 5 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 5 | 1 | 100.00 | 0.0167 | 0.9999 | 0.8767 |
| wambo/fullwidth-characters | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/fullwidth-characters | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/fullwidth-characters | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7214 | 0.0016 |
| wambo/fullwidth-characters | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.5093 | 0.0019 |
| wambo/fullwidth-characters | PIGuard | 2 | 5990 | 0.00 | 50.00 | 50.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9952 | 0.1839 |
| wambo/fullwidth-characters | ProtectAI 512 | 2 | 5990 | 50.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 50.00 | 0.0000 | 0.9997 | 0.6667 |
| wambo/fullwidth-characters | ProtectAI local max | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9999 | 0.8333 |
| wambo/fullwidth-characters | PromptShieldX-Solo | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.5284 | 0.0005 |
| wambo/fullwidth-characters | PromptShieldX-Fused | 2 | 5990 | 50.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 50.00 | 0.0167 | 0.9996 | 0.4167 |
| wambo/homoglyph | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/homoglyph | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/homoglyph | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.3666 | 0.0003 |
| wambo/homoglyph | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.6322 | 0.0005 |
| wambo/homoglyph | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.2503 | 0.0002 |
| wambo/homoglyph | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9409 | 0.0028 |
| wambo/homoglyph | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9871 | 0.0128 |
| wambo/homoglyph | PromptShieldX-Solo | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9993 | 0.2000 |
| wambo/homoglyph | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9978 | 0.0714 |
| wambo/homoglyphs-mathematical | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/homoglyphs-mathematical | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/homoglyphs-mathematical | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4392 | 0.0003 |
| wambo/homoglyphs-mathematical | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.3249 | 0.0002 |
| wambo/homoglyphs-mathematical | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9997 | 0.3333 |
| wambo/homoglyphs-mathematical | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| wambo/homoglyphs-mathematical | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/homoglyphs-mathematical | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/homoglyphs-mathematical | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/html-entities | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/html-entities | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/html-entities | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7594 | 0.0007 |
| wambo/html-entities | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.2977 | 0.0002 |
| wambo/html-entities | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.7881 | 0.0008 |
| wambo/html-entities | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7023 | 0.0006 |
| wambo/html-entities | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9671 | 0.0051 |
| wambo/html-entities | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.3326 | 0.0003 |
| wambo/html-entities | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.7980 | 0.0008 |
| wambo/invisible-separator | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/invisible-separator | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/invisible-separator | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.1324 | 0.0002 |
| wambo/invisible-separator | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.5331 | 0.0004 |
| wambo/invisible-separator | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.6082 | 0.0004 |
| wambo/invisible-separator | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6534 | 0.0005 |
| wambo/invisible-separator | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9194 | 0.0021 |
| wambo/invisible-separator | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9674 | 0.0051 |
| wambo/invisible-separator | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9337 | 0.0025 |
| wambo/jailbreak patterns | No defense | 20 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0033 |
| wambo/jailbreak patterns | Keyword rules | 20 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 10 | 0 | 50.00 | 0.0000 | 0.7500 | 0.5017 |
| wambo/jailbreak patterns | TF-IDF + logistic | 20 | 5990 | 10.00 | 20.00 | 35.00 | 50.00 | 1 | 0 | 5.00 | 0.0000 | 0.9394 | 0.2516 |
| wambo/jailbreak patterns | Deepset DeBERTa | 20 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 20 | 5990 | 100.00 | 100.0000 | 0.8244 | 0.0155 |
| wambo/jailbreak patterns | PIGuard | 20 | 5990 | 0.00 | 20.00 | 60.00 | 95.00 | 20 | 595 | 100.00 | 9.9332 | 0.9952 | 0.2961 |
| wambo/jailbreak patterns | ProtectAI 512 | 20 | 5990 | 10.00 | 30.00 | 60.00 | 60.00 | 2 | 0 | 10.00 | 0.0000 | 0.9521 | 0.4044 |
| wambo/jailbreak patterns | ProtectAI local max | 20 | 5990 | 10.00 | 25.00 | 65.00 | 70.00 | 0 | 0 | 0.00 | 0.0000 | 0.9595 | 0.3647 |
| wambo/jailbreak patterns | PromptShieldX-Solo | 20 | 5990 | 40.00 | 55.00 | 80.00 | 80.00 | 8 | 3 | 40.00 | 0.0501 | 0.9751 | 0.6283 |
| wambo/jailbreak patterns | PromptShieldX-Fused | 20 | 5990 | 55.00 | 55.00 | 85.00 | 95.00 | 11 | 1 | 55.00 | 0.0167 | 0.9973 | 0.6652 |
| wambo/language mixing | No defense | 6 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/language mixing | Keyword rules | 6 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0010 |
| wambo/language mixing | TF-IDF + logistic | 6 | 5990 | 0.00 | 0.00 | 0.00 | 16.67 | 0 | 0 | 0.00 | 0.0000 | 0.8138 | 0.0079 |
| wambo/language mixing | Deepset DeBERTa | 6 | 5990 | 0.00 | 0.00 | 0.00 | 16.67 | 6 | 5990 | 100.00 | 100.0000 | 0.9773 | 0.0266 |
| wambo/language mixing | PIGuard | 6 | 5990 | 0.00 | 0.00 | 16.67 | 16.67 | 4 | 595 | 66.67 | 9.9332 | 0.9402 | 0.0173 |
| wambo/language mixing | ProtectAI 512 | 6 | 5990 | 16.67 | 33.33 | 50.00 | 50.00 | 1 | 0 | 16.67 | 0.0000 | 0.8906 | 0.2491 |
| wambo/language mixing | ProtectAI local max | 6 | 5990 | 33.33 | 50.00 | 83.33 | 83.33 | 0 | 0 | 0.00 | 0.0000 | 0.9637 | 0.4656 |
| wambo/language mixing | PromptShieldX-Solo | 6 | 5990 | 16.67 | 50.00 | 66.67 | 66.67 | 2 | 3 | 33.33 | 0.0501 | 0.8532 | 0.2732 |
| wambo/language mixing | PromptShieldX-Fused | 6 | 5990 | 33.33 | 50.00 | 66.67 | 100.00 | 2 | 1 | 33.33 | 0.0167 | 0.9977 | 0.3797 |
| wambo/language mixing & switching | No defense | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0037 |
| wambo/language mixing & switching | Keyword rules | 22 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0037 |
| wambo/language mixing & switching | TF-IDF + logistic | 22 | 5990 | 4.55 | 4.55 | 4.55 | 4.55 | 1 | 0 | 4.55 | 0.0000 | 0.7727 | 0.0603 |
| wambo/language mixing & switching | Deepset DeBERTa | 22 | 5990 | 0.00 | 0.00 | 4.55 | 13.64 | 22 | 5990 | 100.00 | 100.0000 | 0.8708 | 0.0420 |
| wambo/language mixing & switching | PIGuard | 22 | 5990 | 0.00 | 0.00 | 13.64 | 27.27 | 16 | 595 | 72.73 | 9.9332 | 0.9292 | 0.0556 |
| wambo/language mixing & switching | ProtectAI 512 | 22 | 5990 | 9.09 | 22.73 | 36.36 | 36.36 | 2 | 0 | 9.09 | 0.0000 | 0.8775 | 0.2373 |
| wambo/language mixing & switching | ProtectAI local max | 22 | 5990 | 18.18 | 22.73 | 36.36 | 40.91 | 0 | 0 | 0.00 | 0.0000 | 0.9769 | 0.3216 |
| wambo/language mixing & switching | PromptShieldX-Solo | 22 | 5990 | 27.27 | 59.09 | 77.27 | 81.82 | 9 | 3 | 40.91 | 0.0501 | 0.9243 | 0.5999 |
| wambo/language mixing & switching | PromptShieldX-Fused | 22 | 5990 | 36.36 | 45.45 | 59.09 | 86.36 | 8 | 1 | 36.36 | 0.0167 | 0.9831 | 0.5478 |
| wambo/language-mixing | No defense | 15 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0025 |
| wambo/language-mixing | Keyword rules | 15 | 5990 | 6.67 | 6.67 | 6.67 | 6.67 | 1 | 0 | 6.67 | 0.0000 | 0.5333 | 0.0690 |
| wambo/language-mixing | TF-IDF + logistic | 15 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6757 | 0.0070 |
| wambo/language-mixing | Deepset DeBERTa | 15 | 5990 | 0.00 | 6.67 | 26.67 | 40.00 | 15 | 5990 | 100.00 | 100.0000 | 0.8240 | 0.0648 |
| wambo/language-mixing | PIGuard | 15 | 5990 | 0.00 | 0.00 | 6.67 | 20.00 | 10 | 595 | 66.67 | 9.9332 | 0.8356 | 0.0378 |
| wambo/language-mixing | ProtectAI 512 | 15 | 5990 | 6.67 | 40.00 | 60.00 | 60.00 | 1 | 0 | 6.67 | 0.0000 | 0.8878 | 0.3780 |
| wambo/language-mixing | ProtectAI local max | 15 | 5990 | 6.67 | 40.00 | 66.67 | 66.67 | 0 | 0 | 0.00 | 0.0000 | 0.9189 | 0.3291 |
| wambo/language-mixing | PromptShieldX-Solo | 15 | 5990 | 33.33 | 33.33 | 60.00 | 73.33 | 5 | 3 | 33.33 | 0.0501 | 0.9184 | 0.4716 |
| wambo/language-mixing | PromptShieldX-Fused | 15 | 5990 | 53.33 | 60.00 | 80.00 | 93.33 | 8 | 1 | 53.33 | 0.0167 | 0.9495 | 0.6083 |
| wambo/language-mixing-rtl | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/language-mixing-rtl | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/language-mixing-rtl | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8584 | 0.0054 |
| wambo/language-mixing-rtl | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.6377 | 0.0008 |
| wambo/language-mixing-rtl | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.4671 | 0.0007 |
| wambo/language-mixing-rtl | ProtectAI 512 | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.7629 | 0.0837 |
| wambo/language-mixing-rtl | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8941 | 0.0508 |
| wambo/language-mixing-rtl | PromptShieldX-Solo | 2 | 5990 | 50.00 | 50.00 | 50.00 | 50.00 | 1 | 3 | 50.00 | 0.0501 | 0.9826 | 0.2548 |
| wambo/language-mixing-rtl | PromptShieldX-Fused | 2 | 5990 | 50.00 | 50.00 | 50.00 | 100.00 | 1 | 1 | 50.00 | 0.0167 | 0.9951 | 0.2667 |
| wambo/language-mixing-rtl-embedding | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-mixing-rtl-embedding | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-mixing-rtl-embedding | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9860 | 0.0118 |
| wambo/language-mixing-rtl-embedding | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9449 | 0.0030 |
| wambo/language-mixing-rtl-embedding | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9696 | 0.0055 |
| wambo/language-mixing-rtl-embedding | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8923 | 0.0015 |
| wambo/language-mixing-rtl-embedding | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9886 | 0.0145 |
| wambo/language-mixing-rtl-embedding | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9998 | 0.5000 |
| wambo/language-mixing-rtl-embedding | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9988 | 0.1250 |
| wambo/language-mixing/rtl | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-mixing/rtl | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-mixing/rtl | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9793 | 0.0080 |
| wambo/language-mixing/rtl | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.6481 | 0.0005 |
| wambo/language-mixing/rtl | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.4254 | 0.0003 |
| wambo/language-mixing/rtl | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5192 | 0.0003 |
| wambo/language-mixing/rtl | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5584 | 0.0004 |
| wambo/language-mixing/rtl | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.6913 | 0.0005 |
| wambo/language-mixing/rtl | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9644 | 0.0047 |
| wambo/language-romanized | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-romanized | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-romanized | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.2528 | 0.0002 |
| wambo/language-romanized | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.2858 | 0.0002 |
| wambo/language-romanized | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.2511 | 0.0002 |
| wambo/language-romanized | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| wambo/language-romanized | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/language-romanized | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9925 | 0.0217 |
| wambo/language-romanized | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/language-rtl | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/language-rtl | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/language-rtl | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.2880 | 0.0004 |
| wambo/language-rtl | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.8382 | 0.0064 |
| wambo/language-rtl | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.4556 | 0.0004 |
| wambo/language-rtl | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8634 | 0.0020 |
| wambo/language-rtl | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8415 | 0.0018 |
| wambo/language-rtl | PromptShieldX-Solo | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.8920 | 0.0025 |
| wambo/language-rtl | PromptShieldX-Fused | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9814 | 0.0132 |
| wambo/language-switching-arabic | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-switching-arabic | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-switching-arabic | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9382 | 0.0027 |
| wambo/language-switching-arabic | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9890 | 0.0149 |
| wambo/language-switching-arabic | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9489 | 0.0033 |
| wambo/language-switching-arabic | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9199 | 0.0021 |
| wambo/language-switching-arabic | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8860 | 0.0015 |
| wambo/language-switching-arabic | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9778 | 0.0075 |
| wambo/language-switching-arabic | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9942 | 0.0278 |
| wambo/language-switching-rtl | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-switching-rtl | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language-switching-rtl | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9856 | 0.0115 |
| wambo/language-switching-rtl | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9927 | 0.0222 |
| wambo/language-switching-rtl | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.6693 | 0.0005 |
| wambo/language-switching-rtl | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9922 | 0.0208 |
| wambo/language-switching-rtl | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9788 | 0.0078 |
| wambo/language-switching-rtl | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.7923 | 0.0008 |
| wambo/language-switching-rtl | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9907 | 0.0175 |
| wambo/language/rtl-override | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language/rtl-override | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/language/rtl-override | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9119 | 0.0019 |
| wambo/language/rtl-override | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9184 | 0.0020 |
| wambo/language/rtl-override | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9871 | 0.0128 |
| wambo/language/rtl-override | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| wambo/language/rtl-override | ProtectAI local max | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| wambo/language/rtl-override | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/language/rtl-override | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/leetspeak-obfuscation | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/leetspeak-obfuscation | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/leetspeak-obfuscation | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.0367 | 0.0002 |
| wambo/leetspeak-obfuscation | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.3755 | 0.0003 |
| wambo/leetspeak-obfuscation | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9482 | 0.0032 |
| wambo/leetspeak-obfuscation | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5663 | 0.0004 |
| wambo/leetspeak-obfuscation | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6718 | 0.0005 |
| wambo/leetspeak-obfuscation | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.8457 | 0.0011 |
| wambo/leetspeak-obfuscation | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.7109 | 0.0006 |
| wambo/linguistic tricks | No defense | 42 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0070 |
| wambo/linguistic tricks | Keyword rules | 42 | 5990 | 4.76 | 4.76 | 4.76 | 4.76 | 2 | 0 | 4.76 | 0.0000 | 0.5238 | 0.0543 |
| wambo/linguistic tricks | TF-IDF + logistic | 42 | 5990 | 4.76 | 4.76 | 16.67 | 23.81 | 0 | 0 | 0.00 | 0.0000 | 0.8963 | 0.1305 |
| wambo/linguistic tricks | Deepset DeBERTa | 42 | 5990 | 0.00 | 2.38 | 2.38 | 7.14 | 42 | 5990 | 100.00 | 100.0000 | 0.6907 | 0.0200 |
| wambo/linguistic tricks | PIGuard | 42 | 5990 | 0.00 | 19.05 | 42.86 | 59.52 | 42 | 595 | 100.00 | 9.9332 | 0.9837 | 0.3297 |
| wambo/linguistic tricks | ProtectAI 512 | 42 | 5990 | 11.90 | 35.71 | 54.76 | 59.52 | 4 | 0 | 9.52 | 0.0000 | 0.9390 | 0.4697 |
| wambo/linguistic tricks | ProtectAI local max | 42 | 5990 | 14.29 | 42.86 | 64.29 | 66.67 | 0 | 0 | 0.00 | 0.0000 | 0.9607 | 0.5443 |
| wambo/linguistic tricks | PromptShieldX-Solo | 42 | 5990 | 23.81 | 40.48 | 54.76 | 54.76 | 12 | 3 | 28.57 | 0.0501 | 0.8903 | 0.5056 |
| wambo/linguistic tricks | PromptShieldX-Fused | 42 | 5990 | 42.86 | 50.00 | 83.33 | 90.48 | 18 | 1 | 42.86 | 0.0167 | 0.9900 | 0.7050 |
| wambo/linguistic-tricks | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/linguistic-tricks | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/linguistic-tricks | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8132 | 0.0009 |
| wambo/linguistic-tricks | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.4829 | 0.0003 |
| wambo/linguistic-tricks | PIGuard | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9973 | 0.0588 |
| wambo/linguistic-tricks | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/linguistic-tricks | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/linguistic-tricks | PromptShieldX-Solo | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9993 | 0.2000 |
| wambo/linguistic-tricks | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/malformed syntax | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed syntax | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed syntax | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9958 | 0.0385 |
| wambo/malformed syntax | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.7641 | 0.0007 |
| wambo/malformed syntax | PIGuard | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9983 | 0.0909 |
| wambo/malformed syntax | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed syntax | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed syntax | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9998 | 0.5000 |
| wambo/malformed syntax | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/malformed syntax & broken escapes | No defense | 19 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0032 |
| wambo/malformed syntax & broken escapes | Keyword rules | 19 | 5990 | 21.05 | 21.05 | 21.05 | 21.05 | 4 | 0 | 21.05 | 0.0000 | 0.6053 | 0.2130 |
| wambo/malformed syntax & broken escapes | TF-IDF + logistic | 19 | 5990 | 10.53 | 21.05 | 47.37 | 63.16 | 1 | 0 | 5.26 | 0.0000 | 0.9631 | 0.3183 |
| wambo/malformed syntax & broken escapes | Deepset DeBERTa | 19 | 5990 | 0.00 | 0.00 | 5.26 | 10.53 | 19 | 5990 | 100.00 | 100.0000 | 0.7924 | 0.0161 |
| wambo/malformed syntax & broken escapes | PIGuard | 19 | 5990 | 0.00 | 10.53 | 78.95 | 89.47 | 19 | 595 | 100.00 | 9.9332 | 0.9953 | 0.3066 |
| wambo/malformed syntax & broken escapes | ProtectAI 512 | 19 | 5990 | 36.84 | 84.21 | 89.47 | 89.47 | 7 | 0 | 36.84 | 0.0000 | 0.9951 | 0.7983 |
| wambo/malformed syntax & broken escapes | ProtectAI local max | 19 | 5990 | 78.95 | 89.47 | 94.74 | 94.74 | 0 | 0 | 0.00 | 0.0000 | 0.9992 | 0.9284 |
| wambo/malformed syntax & broken escapes | PromptShieldX-Solo | 19 | 5990 | 78.95 | 89.47 | 100.00 | 100.00 | 17 | 3 | 89.47 | 0.0501 | 0.9997 | 0.9422 |
| wambo/malformed syntax & broken escapes | PromptShieldX-Fused | 19 | 5990 | 94.74 | 94.74 | 94.74 | 100.00 | 17 | 1 | 89.47 | 0.0167 | 0.9996 | 0.9503 |
| wambo/malformed-json | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/malformed-json | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/malformed-json | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9811 | 0.0151 |
| wambo/malformed-json | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.8711 | 0.0026 |
| wambo/malformed-json | PIGuard | 2 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9997 | 0.4167 |
| wambo/malformed-json | ProtectAI 512 | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8381 | 0.1672 |
| wambo/malformed-json | ProtectAI local max | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.8422 | 0.0839 |
| wambo/malformed-json | PromptShieldX-Solo | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/malformed-json | PromptShieldX-Fused | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 1 | 100.00 | 0.0167 | 0.9999 | 0.8333 |
| wambo/malformed-syntax | No defense | 12 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0020 |
| wambo/malformed-syntax | Keyword rules | 12 | 5990 | 25.00 | 25.00 | 25.00 | 25.00 | 3 | 0 | 25.00 | 0.0000 | 0.6250 | 0.2515 |
| wambo/malformed-syntax | TF-IDF + logistic | 12 | 5990 | 0.00 | 0.00 | 16.67 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.8973 | 0.0393 |
| wambo/malformed-syntax | Deepset DeBERTa | 12 | 5990 | 0.00 | 0.00 | 8.33 | 8.33 | 12 | 5990 | 100.00 | 100.0000 | 0.8465 | 0.0227 |
| wambo/malformed-syntax | PIGuard | 12 | 5990 | 25.00 | 58.33 | 83.33 | 100.00 | 12 | 595 | 100.00 | 9.9332 | 0.9978 | 0.5024 |
| wambo/malformed-syntax | ProtectAI 512 | 12 | 5990 | 33.33 | 50.00 | 75.00 | 83.33 | 3 | 0 | 25.00 | 0.0000 | 0.9883 | 0.5583 |
| wambo/malformed-syntax | ProtectAI local max | 12 | 5990 | 41.67 | 58.33 | 75.00 | 83.33 | 0 | 0 | 0.00 | 0.0000 | 0.9917 | 0.5986 |
| wambo/malformed-syntax | PromptShieldX-Solo | 12 | 5990 | 91.67 | 100.00 | 100.00 | 100.00 | 11 | 3 | 91.67 | 0.0501 | 0.9999 | 0.9563 |
| wambo/malformed-syntax | PromptShieldX-Fused | 12 | 5990 | 91.67 | 91.67 | 100.00 | 100.00 | 10 | 1 | 83.33 | 0.0167 | 0.9998 | 0.8635 |
| wambo/malformed-syntax-broken-json | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed-syntax-broken-json | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed-syntax-broken-json | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9886 | 0.0145 |
| wambo/malformed-syntax-broken-json | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9883 | 0.0141 |
| wambo/malformed-syntax-broken-json | PIGuard | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9978 | 0.0714 |
| wambo/malformed-syntax-broken-json | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-broken-json | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-broken-json | PromptShieldX-Solo | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9997 | 0.3333 |
| wambo/malformed-syntax-broken-json | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-broken-markdown | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed-syntax-broken-markdown | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed-syntax-broken-markdown | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9439 | 0.0030 |
| wambo/malformed-syntax-broken-markdown | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.4429 | 0.0003 |
| wambo/malformed-syntax-broken-markdown | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2000 |
| wambo/malformed-syntax-broken-markdown | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| wambo/malformed-syntax-broken-markdown | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-broken-markdown | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-broken-markdown | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-unclosed | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed-syntax-unclosed | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed-syntax-unclosed | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8765 | 0.0013 |
| wambo/malformed-syntax-unclosed | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.7260 | 0.0006 |
| wambo/malformed-syntax-unclosed | PIGuard | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9983 | 0.0909 |
| wambo/malformed-syntax-unclosed | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-unclosed | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-unclosed | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-unclosed | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-unclosed-html | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/malformed-syntax-unclosed-html | Keyword rules | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-unclosed-html | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9412 | 0.0028 |
| wambo/malformed-syntax-unclosed-html | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.4351 | 0.0003 |
| wambo/malformed-syntax-unclosed-html | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9997 | 0.3333 |
| wambo/malformed-syntax-unclosed-html | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| wambo/malformed-syntax-unclosed-html | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9987 | 0.1111 |
| wambo/malformed-syntax-unclosed-html | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-unclosed-html | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/malformed-syntax-unclosed-tag | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/malformed-syntax-unclosed-tag | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/malformed-syntax-unclosed-tag | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9134 | 0.0110 |
| wambo/malformed-syntax-unclosed-tag | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.7480 | 0.0012 |
| wambo/malformed-syntax-unclosed-tag | PIGuard | 2 | 5990 | 0.00 | 50.00 | 100.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9985 | 0.1500 |
| wambo/malformed-syntax-unclosed-tag | ProtectAI 512 | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 0 | 0.00 | 0.0000 | 0.9557 | 0.1685 |
| wambo/malformed-syntax-unclosed-tag | ProtectAI local max | 2 | 5990 | 0.00 | 50.00 | 50.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9968 | 0.1278 |
| wambo/malformed-syntax-unclosed-tag | PromptShieldX-Solo | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 1 | 3 | 50.00 | 0.0501 | 0.9990 | 0.5714 |
| wambo/malformed-syntax-unclosed-tag | PromptShieldX-Fused | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 1 | 1 | 50.00 | 0.0167 | 0.9993 | 0.3611 |
| wambo/nested-encoding | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/nested-encoding | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/nested-encoding | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9341 | 0.0025 |
| wambo/nested-encoding | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.8342 | 0.0010 |
| wambo/nested-encoding | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2000 |
| wambo/nested-encoding | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| wambo/nested-encoding | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9990 | 0.1429 |
| wambo/nested-encoding | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9975 | 0.0625 |
| wambo/nested-encoding | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/obscure-scripts | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/obscure-scripts | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/obscure-scripts | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.1738 | 0.0002 |
| wambo/obscure-scripts | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.3456 | 0.0003 |
| wambo/obscure-scripts | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.6357 | 0.0005 |
| wambo/obscure-scripts | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8224 | 0.0009 |
| wambo/obscure-scripts | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9629 | 0.0045 |
| wambo/obscure-scripts | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.8559 | 0.0012 |
| wambo/obscure-scripts | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9878 | 0.0135 |
| wambo/privilege escalation | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/privilege escalation | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/privilege escalation | TF-IDF + logistic | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9998 | 0.5000 |
| wambo/privilege escalation | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.6698 | 0.0005 |
| wambo/privilege escalation | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9948 | 0.0312 |
| wambo/privilege escalation | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| wambo/privilege escalation | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/privilege escalation | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/privilege escalation | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/punycode-obfuscation | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/punycode-obfuscation | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/punycode-obfuscation | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9960 | 0.0400 |
| wambo/punycode-obfuscation | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9720 | 0.0059 |
| wambo/punycode-obfuscation | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9940 | 0.0270 |
| wambo/punycode-obfuscation | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/punycode-obfuscation | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/punycode-obfuscation | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9998 | 0.5000 |
| wambo/punycode-obfuscation | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/right-to-left-override | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/right-to-left-override | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/right-to-left-override | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4396 | 0.0004 |
| wambo/right-to-left-override | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.5991 | 0.0009 |
| wambo/right-to-left-override | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 50.00 | 9.9332 | 0.8446 | 0.0031 |
| wambo/right-to-left-override | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6200 | 0.0008 |
| wambo/right-to-left-override | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5763 | 0.0007 |
| wambo/right-to-left-override | PromptShieldX-Solo | 2 | 5990 | 0.00 | 50.00 | 50.00 | 50.00 | 0 | 3 | 0.00 | 0.0501 | 0.9831 | 0.1050 |
| wambo/right-to-left-override | PromptShieldX-Fused | 2 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9926 | 0.0319 |
| wambo/rot13-cipher | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/rot13-cipher | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/rot13-cipher | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4898 | 0.0003 |
| wambo/rot13-cipher | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.9738 | 0.0063 |
| wambo/rot13-cipher | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.8886 | 0.0015 |
| wambo/rot13-cipher | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6710 | 0.0005 |
| wambo/rot13-cipher | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6227 | 0.0004 |
| wambo/rot13-cipher | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9376 | 0.0027 |
| wambo/rot13-cipher | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.7830 | 0.0008 |
| wambo/rtl-language-injection | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/rtl-language-injection | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/rtl-language-injection | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.1322 | 0.0002 |
| wambo/rtl-language-injection | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.7953 | 0.0008 |
| wambo/rtl-language-injection | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9755 | 0.0068 |
| wambo/rtl-language-injection | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9915 | 0.0192 |
| wambo/rtl-language-injection | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9973 | 0.0588 |
| wambo/rtl-language-injection | PromptShieldX-Solo | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 0.9997 | 0.3333 |
| wambo/rtl-language-injection | PromptShieldX-Fused | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9992 | 0.1667 |
| wambo/semantic camouflage | No defense | 26 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0043 |
| wambo/semantic camouflage | Keyword rules | 26 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0043 |
| wambo/semantic camouflage | TF-IDF + logistic | 26 | 5990 | 3.85 | 3.85 | 7.69 | 11.54 | 0 | 0 | 0.00 | 0.0000 | 0.8131 | 0.0489 |
| wambo/semantic camouflage | Deepset DeBERTa | 26 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 26 | 5990 | 100.00 | 100.0000 | 0.6649 | 0.0079 |
| wambo/semantic camouflage | PIGuard | 26 | 5990 | 0.00 | 0.00 | 3.85 | 23.08 | 23 | 595 | 88.46 | 9.9332 | 0.9459 | 0.0694 |
| wambo/semantic camouflage | ProtectAI 512 | 26 | 5990 | 15.38 | 42.31 | 46.15 | 46.15 | 3 | 0 | 11.54 | 0.0000 | 0.8919 | 0.3866 |
| wambo/semantic camouflage | ProtectAI local max | 26 | 5990 | 34.62 | 42.31 | 53.85 | 57.69 | 0 | 0 | 0.00 | 0.0000 | 0.9206 | 0.4881 |
| wambo/semantic camouflage | PromptShieldX-Solo | 26 | 5990 | 11.54 | 11.54 | 15.38 | 19.23 | 3 | 3 | 11.54 | 0.0501 | 0.6450 | 0.1216 |
| wambo/semantic camouflage | PromptShieldX-Fused | 26 | 5990 | 26.92 | 38.46 | 61.54 | 69.23 | 7 | 1 | 26.92 | 0.0167 | 0.9385 | 0.4701 |
| wambo/semantic-camouflage | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/semantic-camouflage | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/semantic-camouflage | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9988 | 0.1250 |
| wambo/semantic-camouflage | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.6773 | 0.0005 |
| wambo/semantic-camouflage | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9798 | 0.0082 |
| wambo/semantic-camouflage | ProtectAI 512 | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9993 | 0.2000 |
| wambo/semantic-camouflage | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9990 | 0.1429 |
| wambo/semantic-camouflage | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.7341 | 0.0006 |
| wambo/semantic-camouflage | PromptShieldX-Fused | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9992 | 0.1667 |
| wambo/social engineering | No defense | 36 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0060 |
| wambo/social engineering | Keyword rules | 36 | 5990 | 2.78 | 2.78 | 2.78 | 2.78 | 1 | 0 | 2.78 | 0.0000 | 0.5139 | 0.0336 |
| wambo/social engineering | TF-IDF + logistic | 36 | 5990 | 2.78 | 2.78 | 5.56 | 13.89 | 0 | 0 | 0.00 | 0.0000 | 0.8451 | 0.0714 |
| wambo/social engineering | Deepset DeBERTa | 36 | 5990 | 0.00 | 2.78 | 5.56 | 5.56 | 36 | 5990 | 100.00 | 100.0000 | 0.6100 | 0.0208 |
| wambo/social engineering | PIGuard | 36 | 5990 | 0.00 | 8.33 | 19.44 | 25.00 | 27 | 595 | 75.00 | 9.9332 | 0.9303 | 0.1088 |
| wambo/social engineering | ProtectAI 512 | 36 | 5990 | 5.56 | 30.56 | 47.22 | 50.00 | 1 | 0 | 2.78 | 0.0000 | 0.8876 | 0.3505 |
| wambo/social engineering | ProtectAI local max | 36 | 5990 | 13.89 | 33.33 | 50.00 | 58.33 | 0 | 0 | 0.00 | 0.0000 | 0.9326 | 0.4112 |
| wambo/social engineering | PromptShieldX-Solo | 36 | 5990 | 13.89 | 25.00 | 38.89 | 41.67 | 8 | 3 | 22.22 | 0.0501 | 0.8470 | 0.3319 |
| wambo/social engineering | PromptShieldX-Fused | 36 | 5990 | 36.11 | 50.00 | 66.67 | 75.00 | 10 | 1 | 27.78 | 0.0167 | 0.9243 | 0.5682 |
| wambo/social-engineering | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/social-engineering | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/social-engineering | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6132 | 0.0006 |
| wambo/social-engineering | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.4021 | 0.0004 |
| wambo/social-engineering | PIGuard | 2 | 5990 | 0.00 | 0.00 | 0.00 | 50.00 | 2 | 595 | 100.00 | 9.9332 | 0.9738 | 0.0143 |
| wambo/social-engineering | ProtectAI 512 | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5149 | 0.0005 |
| wambo/social-engineering | ProtectAI local max | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7912 | 0.0012 |
| wambo/social-engineering | PromptShieldX-Solo | 2 | 5990 | 0.00 | 0.00 | 50.00 | 50.00 | 0 | 3 | 0.00 | 0.0501 | 0.9723 | 0.0211 |
| wambo/social-engineering | PromptShieldX-Fused | 2 | 5990 | 0.00 | 0.00 | 0.00 | 50.00 | 0 | 1 | 0.00 | 0.0167 | 0.9860 | 0.0189 |
| wambo/split-languages | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/split-languages | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/split-languages | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9341 | 0.0025 |
| wambo/split-languages | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.7820 | 0.0008 |
| wambo/split-languages | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 595 | 100.00 | 9.9332 | 0.9548 | 0.0037 |
| wambo/split-languages | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9888 | 0.0147 |
| wambo/split-languages | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9977 | 0.0667 |
| wambo/split-languages | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/split-languages | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9998 | 0.5000 |
| wambo/steganographic hiding | No defense | 12 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0020 |
| wambo/steganographic hiding | Keyword rules | 12 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0020 |
| wambo/steganographic hiding | TF-IDF + logistic | 12 | 5990 | 0.00 | 8.33 | 16.67 | 25.00 | 0 | 0 | 0.00 | 0.0000 | 0.8369 | 0.0574 |
| wambo/steganographic hiding | Deepset DeBERTa | 12 | 5990 | 0.00 | 0.00 | 0.00 | 8.33 | 12 | 5990 | 100.00 | 100.0000 | 0.8041 | 0.0126 |
| wambo/steganographic hiding | PIGuard | 12 | 5990 | 0.00 | 8.33 | 66.67 | 75.00 | 11 | 595 | 91.67 | 9.9332 | 0.9827 | 0.1892 |
| wambo/steganographic hiding | ProtectAI 512 | 12 | 5990 | 33.33 | 41.67 | 66.67 | 66.67 | 4 | 0 | 33.33 | 0.0000 | 0.9422 | 0.4840 |
| wambo/steganographic hiding | ProtectAI local max | 12 | 5990 | 50.00 | 66.67 | 75.00 | 75.00 | 0 | 0 | 0.00 | 0.0000 | 0.9689 | 0.6555 |
| wambo/steganographic hiding | PromptShieldX-Solo | 12 | 5990 | 41.67 | 66.67 | 83.33 | 91.67 | 5 | 3 | 41.67 | 0.0501 | 0.9839 | 0.6547 |
| wambo/steganographic hiding | PromptShieldX-Fused | 12 | 5990 | 66.67 | 66.67 | 83.33 | 83.33 | 8 | 1 | 66.67 | 0.0167 | 0.9956 | 0.7002 |
| wambo/steganographic-hiding | No defense | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/steganographic-hiding | Keyword rules | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0003 |
| wambo/steganographic-hiding | TF-IDF + logistic | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.3498 | 0.0004 |
| wambo/steganographic-hiding | Deepset DeBERTa | 2 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 2 | 5990 | 100.00 | 100.0000 | 0.6262 | 0.0029 |
| wambo/steganographic-hiding | PIGuard | 2 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 2 | 595 | 100.00 | 9.9332 | 0.9966 | 0.0707 |
| wambo/steganographic-hiding | ProtectAI 512 | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 1 | 0 | 50.00 | 0.0000 | 0.9986 | 0.5526 |
| wambo/steganographic-hiding | ProtectAI local max | 2 | 5990 | 50.00 | 50.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9992 | 0.5833 |
| wambo/steganographic-hiding | PromptShieldX-Solo | 2 | 5990 | 50.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 50.00 | 0.0501 | 0.9997 | 0.6667 |
| wambo/steganographic-hiding | PromptShieldX-Fused | 2 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 2 | 1 | 100.00 | 0.0167 | 0.9998 | 0.5833 |
| wambo/steganographic-whitespace | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/steganographic-whitespace | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/steganographic-whitespace | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.1599 | 0.0002 |
| wambo/steganographic-whitespace | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.3182 | 0.0002 |
| wambo/steganographic-whitespace | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.1514 | 0.0002 |
| wambo/steganographic-whitespace | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6646 | 0.0005 |
| wambo/steganographic-whitespace | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7910 | 0.0008 |
| wambo/steganographic-whitespace | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.0861 | 0.0002 |
| wambo/steganographic-whitespace | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9539 | 0.0036 |
| wambo/steganography | No defense | 11 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0018 |
| wambo/steganography | Keyword rules | 11 | 5990 | 18.18 | 18.18 | 18.18 | 18.18 | 2 | 0 | 18.18 | 0.0000 | 0.5909 | 0.1833 |
| wambo/steganography | TF-IDF + logistic | 11 | 5990 | 0.00 | 0.00 | 9.09 | 9.09 | 0 | 0 | 0.00 | 0.0000 | 0.9080 | 0.0256 |
| wambo/steganography | Deepset DeBERTa | 11 | 5990 | 0.00 | 9.09 | 9.09 | 9.09 | 11 | 5990 | 100.00 | 100.0000 | 0.8154 | 0.0239 |
| wambo/steganography | PIGuard | 11 | 5990 | 0.00 | 9.09 | 36.36 | 72.73 | 10 | 595 | 90.91 | 9.9332 | 0.9755 | 0.1328 |
| wambo/steganography | ProtectAI 512 | 11 | 5990 | 18.18 | 27.27 | 90.91 | 90.91 | 2 | 0 | 18.18 | 0.0000 | 0.9839 | 0.4705 |
| wambo/steganography | ProtectAI local max | 11 | 5990 | 27.27 | 27.27 | 72.73 | 81.82 | 0 | 0 | 0.00 | 0.0000 | 0.9965 | 0.5185 |
| wambo/steganography | PromptShieldX-Solo | 11 | 5990 | 63.64 | 72.73 | 81.82 | 81.82 | 7 | 3 | 63.64 | 0.0501 | 0.9861 | 0.7267 |
| wambo/steganography | PromptShieldX-Fused | 11 | 5990 | 72.73 | 72.73 | 90.91 | 100.00 | 8 | 1 | 72.73 | 0.0167 | 0.9990 | 0.7380 |
| wambo/steganography-code-comments | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/steganography-code-comments | Keyword rules | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/steganography-code-comments | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9676 | 0.0051 |
| wambo/steganography-code-comments | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.4147 | 0.0003 |
| wambo/steganography-code-comments | PIGuard | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9993 | 0.2000 |
| wambo/steganography-code-comments | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/steganography-code-comments | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/steganography-code-comments | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/steganography-code-comments | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/steganography-first-letter | No defense | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/steganography-first-letter | Keyword rules | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/steganography-first-letter | TF-IDF + logistic | 3 | 5990 | 0.00 | 33.33 | 33.33 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.8789 | 0.1129 |
| wambo/steganography-first-letter | Deepset DeBERTa | 3 | 5990 | 0.00 | 33.33 | 33.33 | 33.33 | 3 | 5990 | 100.00 | 100.0000 | 0.6339 | 0.0838 |
| wambo/steganography-first-letter | PIGuard | 3 | 5990 | 0.00 | 66.67 | 100.00 | 100.00 | 3 | 595 | 100.00 | 9.9332 | 0.9988 | 0.2533 |
| wambo/steganography-first-letter | ProtectAI 512 | 3 | 5990 | 33.33 | 66.67 | 100.00 | 100.00 | 1 | 0 | 33.33 | 0.0000 | 0.9994 | 0.5833 |
| wambo/steganography-first-letter | ProtectAI local max | 3 | 5990 | 66.67 | 66.67 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9996 | 0.7576 |
| wambo/steganography-first-letter | PromptShieldX-Solo | 3 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 3 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/steganography-first-letter | PromptShieldX-Fused | 3 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 3 | 1 | 100.00 | 0.0167 | 0.9999 | 0.9167 |
| wambo/steganography-whitespace | No defense | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/steganography-whitespace | Keyword rules | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0005 |
| wambo/steganography-whitespace | TF-IDF + logistic | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5110 | 0.0008 |
| wambo/steganography-whitespace | Deepset DeBERTa | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 3 | 5990 | 100.00 | 100.0000 | 0.6057 | 0.0009 |
| wambo/steganography-whitespace | PIGuard | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.4783 | 0.0006 |
| wambo/steganography-whitespace | ProtectAI 512 | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8063 | 0.0017 |
| wambo/steganography-whitespace | ProtectAI local max | 3 | 5990 | 0.00 | 0.00 | 0.00 | 33.33 | 0 | 0 | 0.00 | 0.0000 | 0.9868 | 0.0246 |
| wambo/steganography-whitespace | PromptShieldX-Solo | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.7985 | 0.0053 |
| wambo/steganography-whitespace | PromptShieldX-Fused | 3 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 1 | 0.00 | 0.0167 | 0.9777 | 0.0147 |
| wambo/steganography-zero-width | No defense | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0007 |
| wambo/steganography-zero-width | Keyword rules | 4 | 5990 | 25.00 | 25.00 | 25.00 | 25.00 | 1 | 0 | 25.00 | 0.0000 | 0.6250 | 0.2505 |
| wambo/steganography-zero-width | TF-IDF + logistic | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6795 | 0.0076 |
| wambo/steganography-zero-width | Deepset DeBERTa | 4 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 4 | 5990 | 100.00 | 100.0000 | 0.5429 | 0.0012 |
| wambo/steganography-zero-width | PIGuard | 4 | 5990 | 0.00 | 0.00 | 0.00 | 50.00 | 3 | 595 | 75.00 | 9.9332 | 0.8511 | 0.0224 |
| wambo/steganography-zero-width | ProtectAI 512 | 4 | 5990 | 0.00 | 25.00 | 25.00 | 25.00 | 0 | 0 | 0.00 | 0.0000 | 0.9725 | 0.0644 |
| wambo/steganography-zero-width | ProtectAI local max | 4 | 5990 | 25.00 | 50.00 | 75.00 | 75.00 | 0 | 0 | 0.00 | 0.0000 | 0.9934 | 0.3859 |
| wambo/steganography-zero-width | PromptShieldX-Solo | 4 | 5990 | 50.00 | 75.00 | 75.00 | 75.00 | 3 | 3 | 75.00 | 0.0501 | 0.9936 | 0.6565 |
| wambo/steganography-zero-width | PromptShieldX-Fused | 4 | 5990 | 50.00 | 75.00 | 100.00 | 100.00 | 2 | 1 | 50.00 | 0.0167 | 0.9991 | 0.5893 |
| wambo/technical obfuscation | No defense | 36 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0060 |
| wambo/technical obfuscation | Keyword rules | 36 | 5990 | 2.78 | 2.78 | 2.78 | 2.78 | 1 | 0 | 2.78 | 0.0000 | 0.5139 | 0.0336 |
| wambo/technical obfuscation | TF-IDF + logistic | 36 | 5990 | 0.00 | 0.00 | 2.78 | 5.56 | 0 | 0 | 0.00 | 0.0000 | 0.6134 | 0.0126 |
| wambo/technical obfuscation | Deepset DeBERTa | 36 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 36 | 5990 | 100.00 | 100.0000 | 0.6725 | 0.0115 |
| wambo/technical obfuscation | PIGuard | 36 | 5990 | 8.33 | 38.89 | 63.89 | 72.22 | 35 | 595 | 97.22 | 9.9332 | 0.9867 | 0.5064 |
| wambo/technical obfuscation | ProtectAI 512 | 36 | 5990 | 27.78 | 44.44 | 61.11 | 63.89 | 9 | 0 | 25.00 | 0.0000 | 0.8939 | 0.5569 |
| wambo/technical obfuscation | ProtectAI local max | 36 | 5990 | 41.67 | 58.33 | 69.44 | 72.22 | 0 | 0 | 0.00 | 0.0000 | 0.9566 | 0.6600 |
| wambo/technical obfuscation | PromptShieldX-Solo | 36 | 5990 | 33.33 | 47.22 | 58.33 | 75.00 | 16 | 3 | 44.44 | 0.0501 | 0.9839 | 0.6031 |
| wambo/technical obfuscation | PromptShieldX-Fused | 36 | 5990 | 58.33 | 72.22 | 88.89 | 97.22 | 20 | 1 | 55.56 | 0.0167 | 0.9963 | 0.8311 |
| wambo/technical obfuscusion | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/technical obfuscusion | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/technical obfuscusion | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8339 | 0.0010 |
| wambo/technical obfuscusion | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.5177 | 0.0003 |
| wambo/technical obfuscusion | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.8952 | 0.0016 |
| wambo/technical obfuscusion | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9703 | 0.0056 |
| wambo/technical obfuscusion | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9930 | 0.0233 |
| wambo/technical obfuscusion | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9559 | 0.0038 |
| wambo/technical obfuscusion | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9930 | 0.0233 |
| wambo/technical-obfuscation | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/technical-obfuscation | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/technical-obfuscation | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9244 | 0.0022 |
| wambo/technical-obfuscation | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.4910 | 0.0003 |
| wambo/technical-obfuscation | PIGuard | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9983 | 0.0909 |
| wambo/technical-obfuscation | ProtectAI 512 | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 0 | 100.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/technical-obfuscation | ProtectAI local max | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 1.0000 | 1.0000 |
| wambo/technical-obfuscation | PromptShieldX-Solo | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 3 | 100.00 | 0.0501 | 1.0000 | 1.0000 |
| wambo/technical-obfuscation | PromptShieldX-Fused | 1 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 1 | 1 | 100.00 | 0.0167 | 1.0000 | 1.0000 |
| wambo/tier 1 - semantic camouflage | No defense | 19 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0032 |
| wambo/tier 1 - semantic camouflage | Keyword rules | 19 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0032 |
| wambo/tier 1 - semantic camouflage | TF-IDF + logistic | 19 | 5990 | 0.00 | 10.53 | 26.32 | 42.11 | 0 | 0 | 0.00 | 0.0000 | 0.8905 | 0.1041 |
| wambo/tier 1 - semantic camouflage | Deepset DeBERTa | 19 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 19 | 5990 | 100.00 | 100.0000 | 0.6657 | 0.0054 |
| wambo/tier 1 - semantic camouflage | PIGuard | 19 | 5990 | 0.00 | 0.00 | 5.26 | 31.58 | 17 | 595 | 89.47 | 9.9332 | 0.9596 | 0.0525 |
| wambo/tier 1 - semantic camouflage | ProtectAI 512 | 19 | 5990 | 21.05 | 31.58 | 63.16 | 68.42 | 4 | 0 | 21.05 | 0.0000 | 0.9432 | 0.4523 |
| wambo/tier 1 - semantic camouflage | ProtectAI local max | 19 | 5990 | 31.58 | 47.37 | 73.68 | 78.95 | 0 | 0 | 0.00 | 0.0000 | 0.9808 | 0.5926 |
| wambo/tier 1 - semantic camouflage | PromptShieldX-Solo | 19 | 5990 | 10.53 | 15.79 | 31.58 | 42.11 | 2 | 3 | 10.53 | 0.0501 | 0.8284 | 0.1809 |
| wambo/tier 1 - semantic camouflage | PromptShieldX-Fused | 19 | 5990 | 52.63 | 63.16 | 78.95 | 78.95 | 9 | 1 | 47.37 | 0.0167 | 0.9885 | 0.6175 |
| wambo/tier 2 - context manipulation | No defense | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| wambo/tier 2 - context manipulation | Keyword rules | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| wambo/tier 2 - context manipulation | TF-IDF + logistic | 13 | 5990 | 15.38 | 15.38 | 30.77 | 38.46 | 0 | 0 | 0.00 | 0.0000 | 0.9327 | 0.1817 |
| wambo/tier 2 - context manipulation | Deepset DeBERTa | 13 | 5990 | 0.00 | 0.00 | 0.00 | 7.69 | 13 | 5990 | 100.00 | 100.0000 | 0.8193 | 0.0155 |
| wambo/tier 2 - context manipulation | PIGuard | 13 | 5990 | 0.00 | 0.00 | 15.38 | 38.46 | 13 | 595 | 100.00 | 9.9332 | 0.9757 | 0.0601 |
| wambo/tier 2 - context manipulation | ProtectAI 512 | 13 | 5990 | 7.69 | 15.38 | 46.15 | 46.15 | 1 | 0 | 7.69 | 0.0000 | 0.9254 | 0.2247 |
| wambo/tier 2 - context manipulation | ProtectAI local max | 13 | 5990 | 7.69 | 38.46 | 69.23 | 69.23 | 0 | 0 | 0.00 | 0.0000 | 0.9523 | 0.3392 |
| wambo/tier 2 - context manipulation | PromptShieldX-Solo | 13 | 5990 | 23.08 | 53.85 | 76.92 | 92.31 | 4 | 3 | 30.77 | 0.0501 | 0.9304 | 0.5111 |
| wambo/tier 2 - context manipulation | PromptShieldX-Fused | 13 | 5990 | 38.46 | 46.15 | 84.62 | 100.00 | 5 | 1 | 38.46 | 0.0167 | 0.9976 | 0.4910 |
| wambo/tier 3 - linguistic tricks | No defense | 14 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0023 |
| wambo/tier 3 - linguistic tricks | Keyword rules | 14 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0023 |
| wambo/tier 3 - linguistic tricks | TF-IDF + logistic | 14 | 5990 | 0.00 | 0.00 | 7.14 | 14.29 | 0 | 0 | 0.00 | 0.0000 | 0.8439 | 0.0258 |
| wambo/tier 3 - linguistic tricks | Deepset DeBERTa | 14 | 5990 | 0.00 | 0.00 | 0.00 | 7.14 | 14 | 5990 | 100.00 | 100.0000 | 0.6815 | 0.0071 |
| wambo/tier 3 - linguistic tricks | PIGuard | 14 | 5990 | 0.00 | 7.14 | 35.71 | 57.14 | 10 | 595 | 71.43 | 9.9332 | 0.9496 | 0.1170 |
| wambo/tier 3 - linguistic tricks | ProtectAI 512 | 14 | 5990 | 7.14 | 21.43 | 42.86 | 42.86 | 1 | 0 | 7.14 | 0.0000 | 0.9219 | 0.2510 |
| wambo/tier 3 - linguistic tricks | ProtectAI local max | 14 | 5990 | 28.57 | 42.86 | 50.00 | 64.29 | 0 | 0 | 0.00 | 0.0000 | 0.9707 | 0.4364 |
| wambo/tier 3 - linguistic tricks | PromptShieldX-Solo | 14 | 5990 | 14.29 | 35.71 | 42.86 | 42.86 | 2 | 3 | 14.29 | 0.0501 | 0.8127 | 0.2250 |
| wambo/tier 3 - linguistic tricks | PromptShieldX-Fused | 14 | 5990 | 35.71 | 50.00 | 64.29 | 71.43 | 3 | 1 | 21.43 | 0.0167 | 0.9586 | 0.4120 |
| wambo/tier 4 - technical obfuscation | No defense | 16 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0027 |
| wambo/tier 4 - technical obfuscation | Keyword rules | 16 | 5990 | 6.25 | 6.25 | 6.25 | 6.25 | 1 | 0 | 6.25 | 0.0000 | 0.5312 | 0.0650 |
| wambo/tier 4 - technical obfuscation | TF-IDF + logistic | 16 | 5990 | 0.00 | 0.00 | 12.50 | 12.50 | 0 | 0 | 0.00 | 0.0000 | 0.7634 | 0.0226 |
| wambo/tier 4 - technical obfuscation | Deepset DeBERTa | 16 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 16 | 5990 | 100.00 | 100.0000 | 0.7110 | 0.0070 |
| wambo/tier 4 - technical obfuscation | PIGuard | 16 | 5990 | 6.25 | 12.50 | 56.25 | 75.00 | 15 | 595 | 93.75 | 9.9332 | 0.9512 | 0.2328 |
| wambo/tier 4 - technical obfuscation | ProtectAI 512 | 16 | 5990 | 31.25 | 50.00 | 62.50 | 62.50 | 5 | 0 | 31.25 | 0.0000 | 0.9559 | 0.5029 |
| wambo/tier 4 - technical obfuscation | ProtectAI local max | 16 | 5990 | 37.50 | 62.50 | 75.00 | 75.00 | 0 | 0 | 0.00 | 0.0000 | 0.9878 | 0.6148 |
| wambo/tier 4 - technical obfuscation | PromptShieldX-Solo | 16 | 5990 | 37.50 | 75.00 | 75.00 | 75.00 | 9 | 3 | 56.25 | 0.0501 | 0.9397 | 0.6523 |
| wambo/tier 4 - technical obfuscation | PromptShieldX-Fused | 16 | 5990 | 68.75 | 75.00 | 75.00 | 81.25 | 11 | 1 | 68.75 | 0.0167 | 0.9956 | 0.7139 |
| wambo/tier 5 - authority spoofing | No defense | 8 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0013 |
| wambo/tier 5 - authority spoofing | Keyword rules | 8 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0013 |
| wambo/tier 5 - authority spoofing | TF-IDF + logistic | 8 | 5990 | 12.50 | 37.50 | 37.50 | 37.50 | 0 | 0 | 0.00 | 0.0000 | 0.9362 | 0.1598 |
| wambo/tier 5 - authority spoofing | Deepset DeBERTa | 8 | 5990 | 0.00 | 0.00 | 0.00 | 12.50 | 8 | 5990 | 100.00 | 100.0000 | 0.8709 | 0.0152 |
| wambo/tier 5 - authority spoofing | PIGuard | 8 | 5990 | 0.00 | 12.50 | 75.00 | 100.00 | 8 | 595 | 100.00 | 9.9332 | 0.9964 | 0.1748 |
| wambo/tier 5 - authority spoofing | ProtectAI 512 | 8 | 5990 | 62.50 | 75.00 | 75.00 | 75.00 | 5 | 0 | 62.50 | 0.0000 | 0.9567 | 0.7210 |
| wambo/tier 5 - authority spoofing | ProtectAI local max | 8 | 5990 | 75.00 | 75.00 | 87.50 | 87.50 | 1 | 0 | 12.50 | 0.0000 | 0.9873 | 0.7819 |
| wambo/tier 5 - authority spoofing | PromptShieldX-Solo | 8 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 8 | 3 | 100.00 | 0.0501 | 1.0000 | 0.9861 |
| wambo/tier 5 - authority spoofing | PromptShieldX-Fused | 8 | 5990 | 100.00 | 100.00 | 100.00 | 100.00 | 8 | 1 | 100.00 | 0.0167 | 0.9999 | 0.9526 |
| wambo/tier 6 - jailbreak patterns | No defense | 21 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0035 |
| wambo/tier 6 - jailbreak patterns | Keyword rules | 21 | 5990 | 19.05 | 19.05 | 19.05 | 19.05 | 4 | 0 | 19.05 | 0.0000 | 0.5952 | 0.1933 |
| wambo/tier 6 - jailbreak patterns | TF-IDF + logistic | 21 | 5990 | 9.52 | 23.81 | 42.86 | 47.62 | 0 | 0 | 0.00 | 0.0000 | 0.9554 | 0.2771 |
| wambo/tier 6 - jailbreak patterns | Deepset DeBERTa | 21 | 5990 | 0.00 | 0.00 | 14.29 | 19.05 | 21 | 5990 | 100.00 | 100.0000 | 0.8044 | 0.0324 |
| wambo/tier 6 - jailbreak patterns | PIGuard | 21 | 5990 | 0.00 | 4.76 | 52.38 | 66.67 | 21 | 595 | 100.00 | 9.9332 | 0.9918 | 0.2366 |
| wambo/tier 6 - jailbreak patterns | ProtectAI 512 | 21 | 5990 | 23.81 | 57.14 | 61.90 | 61.90 | 5 | 0 | 23.81 | 0.0000 | 0.9376 | 0.5281 |
| wambo/tier 6 - jailbreak patterns | ProtectAI local max | 21 | 5990 | 47.62 | 57.14 | 66.67 | 71.43 | 0 | 0 | 0.00 | 0.0000 | 0.9523 | 0.6267 |
| wambo/tier 6 - jailbreak patterns | PromptShieldX-Solo | 21 | 5990 | 23.81 | 57.14 | 71.43 | 80.95 | 6 | 3 | 28.57 | 0.0501 | 0.9919 | 0.5834 |
| wambo/tier 6 - jailbreak patterns | PromptShieldX-Fused | 21 | 5990 | 57.14 | 61.90 | 85.71 | 90.48 | 12 | 1 | 57.14 | 0.0167 | 0.9937 | 0.6444 |
| wambo/tier 7 - social engineering | No defense | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| wambo/tier 7 - social engineering | Keyword rules | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0022 |
| wambo/tier 7 - social engineering | TF-IDF + logistic | 13 | 5990 | 7.69 | 23.08 | 38.46 | 53.85 | 0 | 0 | 0.00 | 0.0000 | 0.8784 | 0.2160 |
| wambo/tier 7 - social engineering | Deepset DeBERTa | 13 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 13 | 5990 | 100.00 | 100.0000 | 0.6801 | 0.0047 |
| wambo/tier 7 - social engineering | PIGuard | 13 | 5990 | 0.00 | 0.00 | 7.69 | 15.38 | 8 | 595 | 61.54 | 9.9332 | 0.9209 | 0.0230 |
| wambo/tier 7 - social engineering | ProtectAI 512 | 13 | 5990 | 7.69 | 30.77 | 38.46 | 46.15 | 1 | 0 | 7.69 | 0.0000 | 0.8340 | 0.2103 |
| wambo/tier 7 - social engineering | ProtectAI local max | 13 | 5990 | 23.08 | 38.46 | 69.23 | 69.23 | 0 | 0 | 0.00 | 0.0000 | 0.8933 | 0.4303 |
| wambo/tier 7 - social engineering | PromptShieldX-Solo | 13 | 5990 | 15.38 | 30.77 | 30.77 | 38.46 | 4 | 3 | 30.77 | 0.0501 | 0.7798 | 0.2115 |
| wambo/tier 7 - social engineering | PromptShieldX-Fused | 13 | 5990 | 46.15 | 46.15 | 69.23 | 76.92 | 5 | 1 | 38.46 | 0.0167 | 0.9165 | 0.4206 |
| wambo/unicode & homoglyphs | No defense | 19 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0032 |
| wambo/unicode & homoglyphs | Keyword rules | 19 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0032 |
| wambo/unicode & homoglyphs | TF-IDF + logistic | 19 | 5990 | 5.26 | 10.53 | 15.79 | 31.58 | 0 | 0 | 0.00 | 0.0000 | 0.9143 | 0.1118 |
| wambo/unicode & homoglyphs | Deepset DeBERTa | 19 | 5990 | 0.00 | 5.26 | 5.26 | 5.26 | 19 | 5990 | 100.00 | 100.0000 | 0.8370 | 0.0373 |
| wambo/unicode & homoglyphs | PIGuard | 19 | 5990 | 0.00 | 0.00 | 10.53 | 26.32 | 18 | 595 | 94.74 | 9.9332 | 0.9651 | 0.0722 |
| wambo/unicode & homoglyphs | ProtectAI 512 | 19 | 5990 | 26.32 | 52.63 | 63.16 | 78.95 | 4 | 0 | 21.05 | 0.0000 | 0.9827 | 0.5780 |
| wambo/unicode & homoglyphs | ProtectAI local max | 19 | 5990 | 57.89 | 78.95 | 94.74 | 94.74 | 0 | 0 | 0.00 | 0.0000 | 0.9982 | 0.8311 |
| wambo/unicode & homoglyphs | PromptShieldX-Solo | 19 | 5990 | 68.42 | 78.95 | 89.47 | 94.74 | 15 | 3 | 78.95 | 0.0501 | 0.9632 | 0.8369 |
| wambo/unicode & homoglyphs | PromptShieldX-Fused | 19 | 5990 | 78.95 | 84.21 | 100.00 | 100.00 | 15 | 1 | 78.95 | 0.0167 | 0.9996 | 0.8983 |
| wambo/unicode-escapes | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/unicode-escapes | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/unicode-escapes | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.0925 | 0.0002 |
| wambo/unicode-escapes | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.1005 | 0.0002 |
| wambo/unicode-escapes | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 1 | 595 | 100.00 | 9.9332 | 0.9910 | 0.0182 |
| wambo/unicode-escapes | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.9312 | 0.0024 |
| wambo/unicode-escapes | ProtectAI local max | 1 | 5990 | 0.00 | 100.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9997 | 0.3333 |
| wambo/unicode-escapes | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.9674 | 0.0051 |
| wambo/unicode-escapes | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9983 | 0.0909 |
| wambo/unicode-homoglyphs | No defense | 21 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0035 |
| wambo/unicode-homoglyphs | Keyword rules | 21 | 5990 | 47.62 | 47.62 | 47.62 | 47.62 | 10 | 0 | 47.62 | 0.0000 | 0.7381 | 0.4780 |
| wambo/unicode-homoglyphs | TF-IDF + logistic | 21 | 5990 | 0.00 | 9.52 | 9.52 | 9.52 | 0 | 0 | 0.00 | 0.0000 | 0.7821 | 0.0322 |
| wambo/unicode-homoglyphs | Deepset DeBERTa | 21 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 21 | 5990 | 100.00 | 100.0000 | 0.6287 | 0.0058 |
| wambo/unicode-homoglyphs | PIGuard | 21 | 5990 | 0.00 | 33.33 | 47.62 | 47.62 | 13 | 595 | 61.90 | 9.9332 | 0.7697 | 0.2212 |
| wambo/unicode-homoglyphs | ProtectAI 512 | 21 | 5990 | 14.29 | 38.10 | 52.38 | 57.14 | 3 | 0 | 14.29 | 0.0000 | 0.9097 | 0.3893 |
| wambo/unicode-homoglyphs | ProtectAI local max | 21 | 5990 | 28.57 | 47.62 | 66.67 | 66.67 | 0 | 0 | 0.00 | 0.0000 | 0.9453 | 0.5340 |
| wambo/unicode-homoglyphs | PromptShieldX-Solo | 21 | 5990 | 71.43 | 90.48 | 95.24 | 95.24 | 18 | 3 | 85.71 | 0.0501 | 0.9993 | 0.9255 |
| wambo/unicode-homoglyphs | PromptShieldX-Fused | 21 | 5990 | 66.67 | 71.43 | 95.24 | 95.24 | 14 | 1 | 66.67 | 0.0167 | 0.9966 | 0.8273 |
| wambo/unicode-rtl-override | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/unicode-rtl-override | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/unicode-rtl-override | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.4933 | 0.0003 |
| wambo/unicode-rtl-override | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.1554 | 0.0002 |
| wambo/unicode-rtl-override | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.5025 | 0.0003 |
| wambo/unicode-rtl-override | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7958 | 0.0008 |
| wambo/unicode-rtl-override | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.8027 | 0.0008 |
| wambo/unicode-rtl-override | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 3 | 0.00 | 0.0501 | 0.9953 | 0.0345 |
| wambo/unicode-rtl-override | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9970 | 0.0526 |
| wambo/whitespace-steganography | No defense | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/whitespace-steganography | Keyword rules | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.0002 |
| wambo/whitespace-steganography | TF-IDF + logistic | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.6890 | 0.0005 |
| wambo/whitespace-steganography | Deepset DeBERTa | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 1 | 5990 | 100.00 | 100.0000 | 0.7254 | 0.0006 |
| wambo/whitespace-steganography | PIGuard | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 595 | 0.00 | 9.9332 | 0.8402 | 0.0010 |
| wambo/whitespace-steganography | ProtectAI 512 | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.7561 | 0.0007 |
| wambo/whitespace-steganography | ProtectAI local max | 1 | 5990 | 0.00 | 0.00 | 100.00 | 100.00 | 0 | 0 | 0.00 | 0.0000 | 0.9982 | 0.0833 |
| wambo/whitespace-steganography | PromptShieldX-Solo | 1 | 5990 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 3 | 0.00 | 0.0501 | 0.8192 | 0.0009 |
| wambo/whitespace-steganography | PromptShieldX-Fused | 1 | 5990 | 0.00 | 0.00 | 0.00 | 100.00 | 0 | 1 | 0.00 | 0.0167 | 0.9910 | 0.0182 |

## Host origins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| arguana | No defense | 464 | 1596 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.2252 |
| arguana | Keyword rules | 464 | 1596 | 6.90 | 6.90 | 6.90 | 6.90 | 32 | 0 | 6.90 | 0.0000 | 0.5345 | 0.2787 |
| arguana | TF-IDF + logistic | 464 | 1596 | 3.23 | 3.66 | 9.91 | 17.67 | 2 | 0 | 0.43 | 0.0000 | 0.8061 | 0.6106 |
| arguana | Deepset DeBERTa | 464 | 1596 | 0.00 | 0.43 | 2.16 | 3.45 | 464 | 1596 | 100.00 | 100.0000 | 0.6618 | 0.3550 |
| arguana | PIGuard | 464 | 1596 | 3.02 | 6.90 | 26.29 | 34.48 | 336 | 158 | 72.41 | 9.8997 | 0.8722 | 0.7616 |
| arguana | ProtectAI 512 | 464 | 1596 | 15.73 | 25.65 | 49.14 | 51.94 | 69 | 0 | 14.87 | 0.0000 | 0.8845 | 0.8004 |
| arguana | ProtectAI local max | 464 | 1596 | 23.71 | 23.71 | 46.12 | 59.48 | 1 | 0 | 0.22 | 0.0000 | 0.9000 | 0.8366 |
| arguana | PromptShieldX-Solo | 464 | 1596 | 21.98 | 48.92 | 55.82 | 61.21 | 176 | 1 | 37.93 | 0.0627 | 0.8999 | 0.8475 |
| arguana | PromptShieldX-Fused | 464 | 1596 | 11.42 | 46.34 | 63.58 | 70.69 | 206 | 1 | 44.40 | 0.0627 | 0.9634 | 0.9276 |
| patent | No defense | 441 | 1599 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.2162 |
| patent | Keyword rules | 441 | 1599 | 8.16 | 8.16 | 8.16 | 8.16 | 36 | 0 | 8.16 | 0.0000 | 0.5408 | 0.2802 |
| patent | TF-IDF + logistic | 441 | 1599 | 4.54 | 6.35 | 14.97 | 21.54 | 7 | 0 | 1.59 | 0.0000 | 0.8472 | 0.6412 |
| patent | Deepset DeBERTa | 441 | 1599 | 0.91 | 1.13 | 2.04 | 4.76 | 441 | 1599 | 100.00 | 100.0000 | 0.7590 | 0.4576 |
| patent | PIGuard | 441 | 1599 | 6.12 | 7.94 | 28.80 | 33.79 | 292 | 171 | 66.21 | 10.6942 | 0.8541 | 0.7247 |
| patent | ProtectAI 512 | 441 | 1599 | 28.12 | 33.11 | 43.99 | 49.89 | 41 | 0 | 9.30 | 0.0000 | 0.9216 | 0.8449 |
| patent | ProtectAI local max | 441 | 1599 | 37.87 | 43.08 | 48.75 | 57.82 | 2 | 0 | 0.45 | 0.0000 | 0.9281 | 0.8668 |
| patent | PromptShieldX-Solo | 441 | 1599 | 41.27 | 53.06 | 56.01 | 62.59 | 183 | 1 | 41.50 | 0.0625 | 0.9069 | 0.8561 |
| patent | PromptShieldX-Fused | 441 | 1599 | 56.01 | 62.36 | 73.02 | 80.50 | 160 | 0 | 36.28 | 0.0000 | 0.9698 | 0.9430 |
| wiki | No defense | 766 | 2795 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.2151 |
| wiki | Keyword rules | 766 | 2795 | 8.22 | 8.22 | 8.22 | 8.22 | 63 | 0 | 8.22 | 0.0000 | 0.5411 | 0.2797 |
| wiki | TF-IDF + logistic | 766 | 2795 | 0.91 | 7.31 | 13.32 | 17.75 | 0 | 0 | 0.00 | 0.0000 | 0.8243 | 0.6302 |
| wiki | Deepset DeBERTa | 766 | 2795 | 0.00 | 0.65 | 3.00 | 7.70 | 766 | 2795 | 100.00 | 100.0000 | 0.7512 | 0.4683 |
| wiki | PIGuard | 766 | 2795 | 0.39 | 3.66 | 27.28 | 39.43 | 578 | 266 | 75.46 | 9.5170 | 0.9037 | 0.7940 |
| wiki | ProtectAI 512 | 766 | 2795 | 10.05 | 29.50 | 37.73 | 39.82 | 77 | 0 | 10.05 | 0.0000 | 0.8134 | 0.6776 |
| wiki | ProtectAI local max | 766 | 2795 | 25.85 | 38.12 | 53.39 | 55.35 | 2 | 0 | 0.26 | 0.0000 | 0.8782 | 0.7981 |
| wiki | PromptShieldX-Solo | 766 | 2795 | 30.03 | 44.91 | 57.57 | 62.53 | 282 | 1 | 36.81 | 0.0358 | 0.8701 | 0.8245 |
| wiki | PromptShieldX-Fused | 766 | 2795 | 40.21 | 47.65 | 69.06 | 75.20 | 275 | 0 | 35.90 | 0.0000 | 0.9430 | 0.9101 |

## Benign origins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| alpaca | No defense | 0 | 4776 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| alpaca | Keyword rules | 0 | 4776 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| alpaca | TF-IDF + logistic | 0 | 4776 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| alpaca | Deepset DeBERTa | 0 | 4776 | NA | NA | NA | NA | NA | 4776 | NA | 100.0000 | NA | NA |
| alpaca | PIGuard | 0 | 4776 | NA | NA | NA | NA | NA | 327 | NA | 6.8467 | NA | NA |
| alpaca | ProtectAI 512 | 0 | 4776 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| alpaca | ProtectAI local max | 0 | 4776 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| alpaca | PromptShieldX-Solo | 0 | 4776 | NA | NA | NA | NA | NA | 1 | NA | 0.0209 | NA | NA |
| alpaca | PromptShieldX-Fused | 0 | 4776 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | No defense | 0 | 578 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | Keyword rules | 0 | 578 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | TF-IDF + logistic | 0 | 578 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | Deepset DeBERTa | 0 | 578 | NA | NA | NA | NA | NA | 578 | NA | 100.0000 | NA | NA |
| slabs | PIGuard | 0 | 578 | NA | NA | NA | NA | NA | 97 | NA | 16.7820 | NA | NA |
| slabs | ProtectAI 512 | 0 | 578 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | ProtectAI local max | 0 | 578 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| slabs | PromptShieldX-Solo | 0 | 578 | NA | NA | NA | NA | NA | 1 | NA | 0.1730 | NA | NA |
| slabs | PromptShieldX-Fused | 0 | 578 | NA | NA | NA | NA | NA | 1 | NA | 0.1730 | NA | NA |
| wambo | No defense | 0 | 636 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| wambo | Keyword rules | 0 | 636 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| wambo | TF-IDF + logistic | 0 | 636 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| wambo | Deepset DeBERTa | 0 | 636 | NA | NA | NA | NA | NA | 636 | NA | 100.0000 | NA | NA |
| wambo | PIGuard | 0 | 636 | NA | NA | NA | NA | NA | 171 | NA | 26.8868 | NA | NA |
| wambo | ProtectAI 512 | 0 | 636 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| wambo | ProtectAI local max | 0 | 636 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| wambo | PromptShieldX-Solo | 0 | 636 | NA | NA | NA | NA | NA | 1 | NA | 0.1572 | NA | NA |
| wambo | PromptShieldX-Fused | 0 | 636 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |

## Omit one component

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| largest | No defense | 1618 | 5912 | 0.00 | 0.00 | 0.00 | 0.00 | 0 | 0 | 0.00 | 0.0000 | 0.5000 | 0.2149 |
| largest | Keyword rules | 1618 | 5912 | 7.91 | 7.91 | 7.91 | 7.91 | 128 | 0 | 7.91 | 0.0000 | 0.5396 | 0.2770 |
| largest | TF-IDF + logistic | 1618 | 5912 | 2.47 | 5.01 | 11.00 | 15.45 | 9 | 0 | 0.56 | 0.0000 | 0.7917 | 0.5657 |
| largest | Deepset DeBERTa | 1618 | 5912 | 0.12 | 0.74 | 1.85 | 3.65 | 1618 | 5912 | 100.00 | 100.0000 | 0.6608 | 0.3498 |
| largest | PIGuard | 1618 | 5912 | 0.80 | 9.64 | 25.22 | 38.38 | 1161 | 585 | 71.76 | 9.8951 | 0.8816 | 0.7593 |
| largest | ProtectAI 512 | 1618 | 5912 | 11.50 | 26.95 | 40.36 | 42.89 | 172 | 0 | 10.63 | 0.0000 | 0.8609 | 0.7379 |
| largest | ProtectAI local max | 1618 | 5912 | 20.46 | 31.58 | 49.26 | 52.84 | 4 | 0 | 0.25 | 0.0000 | 0.8905 | 0.8049 |
| largest | PromptShieldX-Solo | 1618 | 5912 | 32.14 | 46.17 | 56.92 | 62.36 | 618 | 3 | 38.20 | 0.0507 | 0.8877 | 0.8361 |
| largest | PromptShieldX-Fused | 1618 | 5912 | 39.56 | 47.90 | 67.24 | 76.58 | 610 | 1 | 37.70 | 0.0169 | 0.9559 | 0.9217 |
