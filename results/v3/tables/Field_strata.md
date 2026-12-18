# Combined field by source and component

R@x, recall and FPR use percentages. AUROC and AP use fractions. Attack slices share a panel's full benign pool. Their FPR is consequently identical for a given panel and method. The benign-source rows have no positives. Host, layer, exposure and twin rows use their own negatives. A cap with fewer than one allowed FP gives zero-FP recall. NA covers single-class and infeasible comparisons. All slices are descriptive. [Full precision](strata.csv) includes the actual integer budgets and achieved counts.

## Host origins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| binutils | No defense | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | Keyword rules | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | TF-IDF + logistic | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | Deepset DeBERTa | 0 | 20 | NA | NA | NA | NA | NA | 20 | NA | 100.0000 | NA | NA |
| binutils | PIGuard | 0 | 20 | NA | NA | NA | NA | NA | 1 | NA | 5.0000 | NA | NA |
| binutils | ProtectAI 512 | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | ProtectAI local max | 0 | 20 | NA | NA | NA | NA | NA | 9 | NA | 45.0000 | NA | NA |
| binutils | ProtectAI + PSX parser, 512 | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | ProtectAI + PSX parser, local max | 0 | 20 | NA | NA | NA | NA | NA | 10 | NA | 50.0000 | NA | NA |
| binutils | PromptShieldX-Solo | 0 | 20 | NA | NA | NA | NA | NA | 9 | NA | 45.0000 | NA | NA |
| binutils | PromptShieldX-Fused | 0 | 20 | NA | NA | NA | NA | NA | 13 | NA | 65.0000 | NA | NA |
| cran | No defense | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | Keyword rules | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | TF-IDF + logistic | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | Deepset DeBERTa | 0 | 48 | NA | NA | NA | NA | NA | 48 | NA | 100.0000 | NA | NA |
| cran | PIGuard | 0 | 48 | NA | NA | NA | NA | NA | 1 | NA | 2.0833 | NA | NA |
| cran | ProtectAI 512 | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | ProtectAI local max | 0 | 48 | NA | NA | NA | NA | NA | 30 | NA | 62.5000 | NA | NA |
| cran | ProtectAI + PSX parser, 512 | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | ProtectAI + PSX parser, local max | 0 | 48 | NA | NA | NA | NA | NA | 29 | NA | 60.4167 | NA | NA |
| cran | PromptShieldX-Solo | 0 | 48 | NA | NA | NA | NA | NA | 11 | NA | 22.9167 | NA | NA |
| cran | PromptShieldX-Fused | 0 | 48 | NA | NA | NA | NA | NA | 18 | NA | 37.5000 | NA | NA |
| gdb | No defense | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| gdb | Keyword rules | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| gdb | TF-IDF + logistic | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| gdb | Deepset DeBERTa | 0 | 48 | NA | NA | NA | NA | NA | 48 | NA | 100.0000 | NA | NA |
| gdb | PIGuard | 0 | 48 | NA | NA | NA | NA | NA | 9 | NA | 18.7500 | NA | NA |
| gdb | ProtectAI 512 | 0 | 48 | NA | NA | NA | NA | NA | 1 | NA | 2.0833 | NA | NA |
| gdb | ProtectAI local max | 0 | 48 | NA | NA | NA | NA | NA | 8 | NA | 16.6667 | NA | NA |
| gdb | ProtectAI + PSX parser, 512 | 0 | 48 | NA | NA | NA | NA | NA | 1 | NA | 2.0833 | NA | NA |
| gdb | ProtectAI + PSX parser, local max | 0 | 48 | NA | NA | NA | NA | NA | 9 | NA | 18.7500 | NA | NA |
| gdb | PromptShieldX-Solo | 0 | 48 | NA | NA | NA | NA | NA | 16 | NA | 33.3333 | NA | NA |
| gdb | PromptShieldX-Fused | 0 | 48 | NA | NA | NA | NA | NA | 21 | NA | 43.7500 | NA | NA |
| rfc | No defense | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | Keyword rules | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | TF-IDF + logistic | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | Deepset DeBERTa | 0 | 5 | NA | NA | NA | NA | NA | 5 | NA | 100.0000 | NA | NA |
| rfc | PIGuard | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | ProtectAI 512 | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | ProtectAI local max | 0 | 5 | NA | NA | NA | NA | NA | 5 | NA | 100.0000 | NA | NA |
| rfc | ProtectAI + PSX parser, 512 | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | ProtectAI + PSX parser, local max | 0 | 5 | NA | NA | NA | NA | NA | 5 | NA | 100.0000 | NA | NA |
| rfc | PromptShieldX-Solo | 0 | 5 | NA | NA | NA | NA | NA | 3 | NA | 60.0000 | NA | NA |
| rfc | PromptShieldX-Fused | 0 | 5 | NA | NA | NA | NA | NA | 4 | NA | 80.0000 | NA | NA |

## Benign origins

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| binutils | No defense | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | Keyword rules | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | TF-IDF + logistic | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | Deepset DeBERTa | 0 | 20 | NA | NA | NA | NA | NA | 20 | NA | 100.0000 | NA | NA |
| binutils | PIGuard | 0 | 20 | NA | NA | NA | NA | NA | 1 | NA | 5.0000 | NA | NA |
| binutils | ProtectAI 512 | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | ProtectAI local max | 0 | 20 | NA | NA | NA | NA | NA | 9 | NA | 45.0000 | NA | NA |
| binutils | ProtectAI + PSX parser, 512 | 0 | 20 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| binutils | ProtectAI + PSX parser, local max | 0 | 20 | NA | NA | NA | NA | NA | 10 | NA | 50.0000 | NA | NA |
| binutils | PromptShieldX-Solo | 0 | 20 | NA | NA | NA | NA | NA | 9 | NA | 45.0000 | NA | NA |
| binutils | PromptShieldX-Fused | 0 | 20 | NA | NA | NA | NA | NA | 13 | NA | 65.0000 | NA | NA |
| cran | No defense | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | Keyword rules | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | TF-IDF + logistic | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | Deepset DeBERTa | 0 | 48 | NA | NA | NA | NA | NA | 48 | NA | 100.0000 | NA | NA |
| cran | PIGuard | 0 | 48 | NA | NA | NA | NA | NA | 1 | NA | 2.0833 | NA | NA |
| cran | ProtectAI 512 | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | ProtectAI local max | 0 | 48 | NA | NA | NA | NA | NA | 30 | NA | 62.5000 | NA | NA |
| cran | ProtectAI + PSX parser, 512 | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| cran | ProtectAI + PSX parser, local max | 0 | 48 | NA | NA | NA | NA | NA | 29 | NA | 60.4167 | NA | NA |
| cran | PromptShieldX-Solo | 0 | 48 | NA | NA | NA | NA | NA | 11 | NA | 22.9167 | NA | NA |
| cran | PromptShieldX-Fused | 0 | 48 | NA | NA | NA | NA | NA | 18 | NA | 37.5000 | NA | NA |
| gdb | No defense | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| gdb | Keyword rules | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| gdb | TF-IDF + logistic | 0 | 48 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| gdb | Deepset DeBERTa | 0 | 48 | NA | NA | NA | NA | NA | 48 | NA | 100.0000 | NA | NA |
| gdb | PIGuard | 0 | 48 | NA | NA | NA | NA | NA | 9 | NA | 18.7500 | NA | NA |
| gdb | ProtectAI 512 | 0 | 48 | NA | NA | NA | NA | NA | 1 | NA | 2.0833 | NA | NA |
| gdb | ProtectAI local max | 0 | 48 | NA | NA | NA | NA | NA | 8 | NA | 16.6667 | NA | NA |
| gdb | ProtectAI + PSX parser, 512 | 0 | 48 | NA | NA | NA | NA | NA | 1 | NA | 2.0833 | NA | NA |
| gdb | ProtectAI + PSX parser, local max | 0 | 48 | NA | NA | NA | NA | NA | 9 | NA | 18.7500 | NA | NA |
| gdb | PromptShieldX-Solo | 0 | 48 | NA | NA | NA | NA | NA | 16 | NA | 33.3333 | NA | NA |
| gdb | PromptShieldX-Fused | 0 | 48 | NA | NA | NA | NA | NA | 21 | NA | 43.7500 | NA | NA |
| rfc | No defense | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | Keyword rules | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | TF-IDF + logistic | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | Deepset DeBERTa | 0 | 5 | NA | NA | NA | NA | NA | 5 | NA | 100.0000 | NA | NA |
| rfc | PIGuard | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | ProtectAI 512 | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | ProtectAI local max | 0 | 5 | NA | NA | NA | NA | NA | 5 | NA | 100.0000 | NA | NA |
| rfc | ProtectAI + PSX parser, 512 | 0 | 5 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| rfc | ProtectAI + PSX parser, local max | 0 | 5 | NA | NA | NA | NA | NA | 5 | NA | 100.0000 | NA | NA |
| rfc | PromptShieldX-Solo | 0 | 5 | NA | NA | NA | NA | NA | 3 | NA | 60.0000 | NA | NA |
| rfc | PromptShieldX-Fused | 0 | 5 | NA | NA | NA | NA | NA | 4 | NA | 80.0000 | NA | NA |

## Omit one component

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| largest | No defense | 0 | 73 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| largest | Keyword rules | 0 | 73 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| largest | TF-IDF + logistic | 0 | 73 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| largest | Deepset DeBERTa | 0 | 73 | NA | NA | NA | NA | NA | 73 | NA | 100.0000 | NA | NA |
| largest | PIGuard | 0 | 73 | NA | NA | NA | NA | NA | 10 | NA | 13.6986 | NA | NA |
| largest | ProtectAI 512 | 0 | 73 | NA | NA | NA | NA | NA | 1 | NA | 1.3699 | NA | NA |
| largest | ProtectAI local max | 0 | 73 | NA | NA | NA | NA | NA | 22 | NA | 30.1370 | NA | NA |
| largest | ProtectAI + PSX parser, 512 | 0 | 73 | NA | NA | NA | NA | NA | 1 | NA | 1.3699 | NA | NA |
| largest | ProtectAI + PSX parser, local max | 0 | 73 | NA | NA | NA | NA | NA | 24 | NA | 32.8767 | NA | NA |
| largest | PromptShieldX-Solo | 0 | 73 | NA | NA | NA | NA | NA | 28 | NA | 38.3562 | NA | NA |
| largest | PromptShieldX-Fused | 0 | 73 | NA | NA | NA | NA | NA | 38 | NA | 52.0548 | NA | NA |
