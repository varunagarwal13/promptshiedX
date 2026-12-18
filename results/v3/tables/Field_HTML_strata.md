# Field HTML by source and component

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

## Omit one component

| Stratum | Method | Attack | Benign | R@.02 | R@.1 | R@.5 | R@1 | Frozen TP | Frozen FP | Recall | FPR | AUROC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| largest | No defense | 0 | 51 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| largest | Keyword rules | 0 | 51 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| largest | TF-IDF + logistic | 0 | 51 | NA | NA | NA | NA | NA | 0 | NA | 0.0000 | NA | NA |
| largest | Deepset DeBERTa | 0 | 51 | NA | NA | NA | NA | NA | 51 | NA | 100.0000 | NA | NA |
| largest | PIGuard | 0 | 51 | NA | NA | NA | NA | NA | 9 | NA | 17.6471 | NA | NA |
| largest | ProtectAI 512 | 0 | 51 | NA | NA | NA | NA | NA | 1 | NA | 1.9608 | NA | NA |
| largest | ProtectAI local max | 0 | 51 | NA | NA | NA | NA | NA | 8 | NA | 15.6863 | NA | NA |
| largest | ProtectAI + PSX parser, 512 | 0 | 51 | NA | NA | NA | NA | NA | 1 | NA | 1.9608 | NA | NA |
| largest | ProtectAI + PSX parser, local max | 0 | 51 | NA | NA | NA | NA | NA | 9 | NA | 17.6471 | NA | NA |
| largest | PromptShieldX-Solo | 0 | 51 | NA | NA | NA | NA | NA | 17 | NA | 33.3333 | NA | NA |
| largest | PromptShieldX-Fused | 0 | 51 | NA | NA | NA | NA | NA | 22 | NA | 43.1373 | NA | NA |
