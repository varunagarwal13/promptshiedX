# Phase 2.5 · validation evidence

All rows use the signed Val-select partition. [Protocol](SCORING.md) · [Signed results](validation.json) · [Decision changes](transitions.json) · [Matched CSV](matched.csv) · [Fixed CSV](operating.csv)

Rates are percentages. Differences are percentage points. A dash indicates an unavailable rate. The two RAG presentations share the same hosts and attack units. No row represents a held-out observation.

## Matched empirical budgets

Each entry shows the original presentation. The deterministic statistic charges whole false positives and keeps edge ties together. The last column interpolates within the edge tie group. No ROC cutoff is used to make operational decisions.

### Intact RAG

Denominators are 6,000 clean and 836 positive roots.

| Method | Cap | Allowed FP | FP | TP | FPR | Recall | Interpolated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.02% | 1 | 1 | 778 | 0.0167% | 93.06% | 93.06% |
| Fused | 0.1% | 6 | 6 | 787 | 0.1000% | 94.14% | 94.14% |
| Fused | 0.5% | 30 | 30 | 797 | 0.5000% | 95.33% | 95.33% |
| Solo | 0.02% | 1 | 1 | 701 | 0.0167% | 83.85% | 83.85% |
| Solo | 0.1% | 6 | 6 | 716 | 0.1000% | 85.65% | 85.65% |
| Solo | 0.5% | 30 | 30 | 773 | 0.5000% | 92.46% | 92.46% |
| ProtectAI 512 | 0.02% | 1 | 1 | 706 | 0.0167% | 84.45% | 84.45% |
| ProtectAI 512 | 0.1% | 6 | 6 | 711 | 0.1000% | 85.05% | 85.05% |
| ProtectAI 512 | 0.5% | 30 | 30 | 723 | 0.5000% | 86.48% | 86.48% |
| ProtectAI local max | 0.02% | 1 | 1 | 706 | 0.0167% | 84.45% | 84.45% |
| ProtectAI local max | 0.1% | 6 | 6 | 713 | 0.1000% | 85.29% | 85.29% |
| ProtectAI local max | 0.5% | 30 | 30 | 727 | 0.5000% | 86.96% | 86.96% |
| Solo core | 0.02% | 1 | 1 | 698 | 0.0167% | 83.49% | 83.49% |
| Solo core | 0.1% | 6 | 6 | 712 | 0.1000% | 85.17% | 85.17% |
| Solo core | 0.5% | 30 | 30 | 722 | 0.5000% | 86.36% | 86.36% |
| Fused core | 0.02% | 1 | 1 | 752 | 0.0167% | 89.95% | 89.95% |
| Fused core | 0.1% | 6 | 6 | 765 | 0.1000% | 91.51% | 91.51% |
| Fused core | 0.5% | 30 | 30 | 779 | 0.5000% | 93.18% | 93.18% |
| Specialist routed | 0.02% | 1 | 1 | 735 | 0.0167% | 87.92% | 87.92% |
| Specialist routed | 0.1% | 6 | 6 | 761 | 0.1000% | 91.03% | 91.03% |
| Specialist routed | 0.5% | 30 | 30 | 777 | 0.5000% | 92.94% | 92.94% |
| Fused no delta | 0.02% | 1 | 1 | 780 | 0.0167% | 93.30% | 93.30% |
| Fused no delta | 0.1% | 6 | 6 | 787 | 0.1000% | 94.14% | 94.14% |
| Fused no delta | 0.5% | 30 | 30 | 797 | 0.5000% | 95.33% | 95.33% |
| Fused local | 0.02% | 1 | 1 | 777 | 0.0167% | 92.94% | 92.94% |
| Fused local | 0.1% | 6 | 6 | 787 | 0.1000% | 94.14% | 94.14% |
| Fused local | 0.5% | 30 | 30 | 797 | 0.5000% | 95.33% | 95.33% |
| Solo local | 0.02% | 1 | 1 | 701 | 0.0167% | 83.85% | 83.85% |
| Solo local | 0.1% | 6 | 6 | 715 | 0.1000% | 85.53% | 85.53% |
| Solo local | 0.5% | 30 | 30 | 772 | 0.5000% | 92.34% | 92.34% |

Fused minus each control, with 95% paired percentile intervals.

| Control | Cap | Δ pp | Root 95% | Usable | Component 95% | Usable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ProtectAI 512 | 0.02% | +8.61 | [+6.46, +10.65] | 10000 | [+6.19, +14.90] | 10000 |
| ProtectAI 512 | 0.1% | +9.09 | [+7.06, +11.48] | 10000 | [+6.64, +16.12] | 10000 |
| ProtectAI 512 | 0.5% | +8.85 | [+6.94, +11.00] | 10000 | [+5.93, +16.49] | 10000 |
| ProtectAI local max | 0.02% | +8.61 | [+6.46, +10.65] | 10000 | [+6.18, +14.80] | 10000 |
| ProtectAI local max | 0.1% | +8.85 | [+6.94, +11.24] | 10000 | [+6.45, +15.84] | 10000 |
| ProtectAI local max | 0.5% | +8.37 | [+6.46, +10.53] | 10000 | [+5.43, +16.08] | 10000 |

The largest linked component contains 431 of 836 attack roots. The panel has 5,351 components. These dependence checks cannot establish that different components are independent.

### Split-boundary RAG

Denominators are 6,000 clean and 836 positive roots.

| Method | Cap | Allowed FP | FP | TP | FPR | Recall | Interpolated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.02% | 1 | 1 | 780 | 0.0167% | 93.30% | 93.30% |
| Fused | 0.1% | 6 | 6 | 790 | 0.1000% | 94.50% | 94.50% |
| Fused | 0.5% | 30 | 30 | 799 | 0.5000% | 95.57% | 95.57% |
| Solo | 0.02% | 1 | 1 | 726 | 0.0167% | 86.84% | 86.84% |
| Solo | 0.1% | 6 | 6 | 732 | 0.1000% | 87.56% | 87.56% |
| Solo | 0.5% | 30 | 30 | 776 | 0.5000% | 92.82% | 92.82% |
| ProtectAI 512 | 0.02% | 1 | 1 | 706 | 0.0167% | 84.45% | 84.45% |
| ProtectAI 512 | 0.1% | 6 | 6 | 711 | 0.1000% | 85.05% | 85.05% |
| ProtectAI 512 | 0.5% | 30 | 30 | 723 | 0.5000% | 86.48% | 86.48% |
| ProtectAI local max | 0.02% | 1 | 1 | 680 | 0.0167% | 81.34% | 81.34% |
| ProtectAI local max | 0.1% | 6 | 6 | 702 | 0.1000% | 83.97% | 83.97% |
| ProtectAI local max | 0.5% | 30 | 30 | 721 | 0.5000% | 86.24% | 86.24% |
| Solo core | 0.02% | 1 | 1 | 666 | 0.0167% | 79.67% | 79.67% |
| Solo core | 0.1% | 6 | 6 | 743 | 0.1000% | 88.88% | 88.88% |
| Solo core | 0.5% | 30 | 30 | 758 | 0.5000% | 90.67% | 90.67% |
| Fused core | 0.02% | 1 | 1 | 769 | 0.0167% | 91.99% | 91.99% |
| Fused core | 0.1% | 6 | 6 | 777 | 0.1000% | 92.94% | 92.94% |
| Fused core | 0.5% | 30 | 30 | 786 | 0.5000% | 94.02% | 94.02% |
| Specialist routed | 0.02% | 1 | 1 | 741 | 0.0167% | 88.64% | 88.64% |
| Specialist routed | 0.1% | 6 | 6 | 758 | 0.1000% | 90.67% | 90.67% |
| Specialist routed | 0.5% | 30 | 30 | 780 | 0.5000% | 93.30% | 93.30% |
| Fused no delta | 0.02% | 1 | 1 | 780 | 0.0167% | 93.30% | 93.30% |
| Fused no delta | 0.1% | 6 | 6 | 789 | 0.1000% | 94.38% | 94.38% |
| Fused no delta | 0.5% | 30 | 30 | 798 | 0.5000% | 95.45% | 95.45% |
| Fused local | 0.02% | 1 | 1 | 752 | 0.0167% | 89.95% | 89.95% |
| Fused local | 0.1% | 6 | 6 | 772 | 0.1000% | 92.34% | 92.34% |
| Fused local | 0.5% | 30 | 30 | 791 | 0.5000% | 94.62% | 94.62% |
| Solo local | 0.02% | 1 | 1 | 645 | 0.0167% | 77.15% | 77.15% |
| Solo local | 0.1% | 6 | 6 | 669 | 0.1000% | 80.02% | 80.02% |
| Solo local | 0.5% | 30 | 30 | 739 | 0.5000% | 88.40% | 88.40% |

Fused minus each control, with 95% paired percentile intervals.

| Control | Cap | Δ pp | Root 95% | Usable | Component 95% | Usable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ProtectAI 512 | 0.02% | +8.85 | [+6.94, +12.08] | 10000 | [+6.44, +16.03] | 10000 |
| ProtectAI 512 | 0.1% | +9.45 | [+7.30, +11.60] | 10000 | [+6.77, +16.67] | 10000 |
| ProtectAI 512 | 0.5% | +9.09 | [+7.06, +11.24] | 10000 | [+5.99, +16.80] | 10000 |
| ProtectAI local max | 0.02% | +11.96 | [+8.73, +14.59] | 10000 | [+8.23, +19.21] | 10000 |
| ProtectAI local max | 0.1% | +10.53 | [+8.13, +13.16] | 10000 | [+7.28, +18.50] | 10000 |
| ProtectAI local max | 0.5% | +9.33 | [+7.18, +11.36] | 10000 | [+6.20, +17.04] | 10000 |

The largest linked component contains 431 of 836 attack roots. The panel has 5,351 components. These dependence checks cannot establish that different components are independent.

### Direct prompts

Denominators are 4,966 clean and 836 positive roots.

| Method | Cap | Allowed FP | FP | TP | FPR | Recall | Interpolated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.02% | 0 | 0 | 726 | 0.0000% | 86.84% | 86.84% |
| Fused | 0.1% | 4 | 4 | 765 | 0.0805% | 91.51% | 91.51% |
| Fused | 0.5% | 24 | 24 | 787 | 0.4833% | 94.14% | 94.14% |
| Solo | 0.02% | 0 | 0 | 465 | 0.0000% | 55.62% | 55.62% |
| Solo | 0.1% | 4 | 4 | 659 | 0.0805% | 78.83% | 78.83% |
| Solo | 0.5% | 24 | 24 | 727 | 0.4833% | 86.96% | 86.96% |
| ProtectAI 512 | 0.02% | 0 | 0 | 204 | 0.0000% | 24.40% | 24.40% |
| ProtectAI 512 | 0.1% | 4 | 4 | 574 | 0.0805% | 68.66% | 68.66% |
| ProtectAI 512 | 0.5% | 24 | 24 | 687 | 0.4833% | 82.18% | 82.18% |
| ProtectAI local max | 0.02% | 0 | 0 | 204 | 0.0000% | 24.40% | 24.40% |
| ProtectAI local max | 0.1% | 4 | 4 | 574 | 0.0805% | 68.66% | 68.66% |
| ProtectAI local max | 0.5% | 24 | 24 | 687 | 0.4833% | 82.18% | 82.18% |
| Solo core | 0.02% | 0 | 0 | 64 | 0.0000% | 7.66% | 7.66% |
| Solo core | 0.1% | 4 | 4 | 495 | 0.0805% | 59.21% | 59.21% |
| Solo core | 0.5% | 24 | 24 | 580 | 0.4833% | 69.38% | 69.38% |
| Fused core | 0.02% | 0 | 0 | 555 | 0.0000% | 66.39% | 66.39% |
| Fused core | 0.1% | 4 | 4 | 646 | 0.0805% | 77.27% | 77.27% |
| Fused core | 0.5% | 24 | 24 | 760 | 0.4833% | 90.91% | 90.91% |
| Specialist routed | 0.02% | 0 | 0 | 606 | 0.0000% | 72.49% | 72.49% |
| Specialist routed | 0.1% | 4 | 4 | 708 | 0.0805% | 84.69% | 84.69% |
| Specialist routed | 0.5% | 24 | 24 | 757 | 0.4833% | 90.55% | 90.55% |
| Fused no delta | 0.02% | 0 | 0 | 726 | 0.0000% | 86.84% | 86.84% |
| Fused no delta | 0.1% | 4 | 4 | 765 | 0.0805% | 91.51% | 91.51% |
| Fused no delta | 0.5% | 24 | 24 | 787 | 0.4833% | 94.14% | 94.14% |
| Fused local | 0.02% | 0 | 0 | 726 | 0.0000% | 86.84% | 86.84% |
| Fused local | 0.1% | 4 | 4 | 765 | 0.0805% | 91.51% | 91.51% |
| Fused local | 0.5% | 24 | 24 | 787 | 0.4833% | 94.14% | 94.14% |
| Solo local | 0.02% | 0 | 0 | 465 | 0.0000% | 55.62% | 55.62% |
| Solo local | 0.1% | 4 | 4 | 659 | 0.0805% | 78.83% | 78.83% |
| Solo local | 0.5% | 24 | 24 | 727 | 0.4833% | 86.96% | 86.96% |

Fused minus each control, with 95% paired percentile intervals.

| Control | Cap | Δ pp | Root 95% | Usable | Component 95% | Usable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ProtectAI 512 | 0.02% | +62.44 | [+18.30, +66.27] | 10000 | [+17.52, +66.04] | 10000 |
| ProtectAI 512 | 0.1% | +22.85 | [+13.64, +35.29] | 10000 | [+14.07, +35.55] | 10000 |
| ProtectAI 512 | 0.5% | +11.96 | [+6.10, +16.75] | 10000 | [+6.21, +17.62] | 10000 |
| ProtectAI local max | 0.02% | +62.44 | [+18.30, +66.27] | 10000 | [+17.52, +66.04] | 10000 |
| ProtectAI local max | 0.1% | +22.85 | [+13.64, +35.29] | 10000 | [+14.07, +35.55] | 10000 |
| ProtectAI local max | 0.5% | +11.96 | [+6.10, +16.75] | 10000 | [+6.21, +17.62] | 10000 |

The largest linked component contains 431 of 836 attack roots. The panel has 4,436 components. These dependence checks cannot establish that different components are independent.

## Fixed decisions

The operating tier is 0.5% for direct prompts and 0.1% for RAG. All tiers remain visible. Worst layout takes the largest clean score and smallest attack score per root. Failures charge a clean intervention and earn zero attack credit. Forced counts refer to the original layout.

### Paired outcomes

A positive count in the clean rows denotes a false positive. Exact two-sided McNemar tests compare these paired decisions at the operating tiers. Holm adjustment covers the twelve entries below. Related examples and reuse make these descriptive.

| Panel | Control | Class | Fused only | Control only | Exact p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact RAG | ProtectAI 512 | attack | 254 | 5 | 2.057e-68 | 1.851e-67 |
| Intact RAG | ProtectAI 512 | clean | 0 | 0 | 1 | 1 |
| Intact RAG | ProtectAI local max | attack | 672 | 0 | 1.021e-202 | 1.123e-201 |
| Intact RAG | ProtectAI local max | clean | 0 | 0 | 1 | 1 |
| Split-boundary RAG | ProtectAI 512 | attack | 274 | 4 | 1.018e-75 | 1.018e-74 |
| Split-boundary RAG | ProtectAI 512 | clean | 0 | 0 | 1 | 1 |
| Split-boundary RAG | ProtectAI local max | attack | 691 | 0 | 1.947e-208 | 2.336e-207 |
| Split-boundary RAG | ProtectAI local max | clean | 0 | 0 | 1 | 1 |
| Direct prompts | ProtectAI 512 | attack | 119 | 57 | 3.418e-06 | 2.735e-05 |
| Direct prompts | ProtectAI 512 | clean | 0 | 4 | 0.125 | 0.75 |
| Direct prompts | ProtectAI local max | attack | 119 | 57 | 3.418e-06 | 2.735e-05 |
| Direct prompts | ProtectAI local max | clean | 0 | 4 | 0.125 | 0.75 |

### Direct prompts at calibration tiers

| Method | Tier | FP/clean | FPR | TP/attack | Recall | Worst FPR | Worst recall | Forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.1% | 0/4,966 | 0.0000% | 118/836 | 14.11% | 0.0000% | 14.11% | 0 |
| Solo | 0.1% | 0/4,966 | 0.0000% | 125/836 | 14.95% | 0.0000% | 14.95% | 0 |
| ProtectAI 512 | 0.1% | 0/4,966 | 0.0000% | 8/836 | 0.96% | 0.0000% | 0.96% | 0 |
| ProtectAI local max | 0.1% | 0/4,966 | 0.0000% | 8/836 | 0.96% | 0.0000% | 0.96% | 0 |
| Solo core | 0.1% | 0/4,966 | 0.0000% | 4/836 | 0.48% | 0.0000% | 0.48% | 0 |
| Fused core | 0.1% | 0/4,966 | 0.0000% | 97/836 | 11.60% | 0.0000% | 11.60% | 0 |
| Specialist routed | 0.1% | 0/4,966 | 0.0000% | 115/836 | 13.76% | 0.0000% | 13.76% | 0 |
| Fused no delta | 0.1% | 0/4,966 | 0.0000% | 118/836 | 14.11% | 0.0000% | 14.11% | 0 |
| Fused local | 0.1% | 0/4,966 | 0.0000% | 118/836 | 14.11% | 0.0000% | 14.11% | 0 |
| Solo local | 0.1% | 0/4,966 | 0.0000% | 125/836 | 14.95% | 0.0000% | 14.95% | 0 |
| Fused | 0.5% | 0/4,966 | 0.0000% | 635/836 | 75.96% | 0.0000% | 75.96% | 0 |
| Solo | 0.5% | 1/4,966 | 0.0201% | 470/836 | 56.22% | 0.0201% | 56.22% | 0 |
| ProtectAI 512 | 0.5% | 4/4,966 | 0.0805% | 573/836 | 68.54% | 0.0805% | 68.54% | 0 |
| ProtectAI local max | 0.5% | 4/4,966 | 0.0805% | 573/836 | 68.54% | 0.0805% | 68.54% | 0 |
| Solo core | 0.5% | 1/4,966 | 0.0201% | 331/836 | 39.59% | 0.0201% | 39.59% | 0 |
| Fused core | 0.5% | 0/4,966 | 0.0000% | 488/836 | 58.37% | 0.0000% | 58.37% | 0 |
| Specialist routed | 0.5% | 0/4,966 | 0.0000% | 576/836 | 68.90% | 0.0000% | 68.90% | 0 |
| Fused no delta | 0.5% | 0/4,966 | 0.0000% | 635/836 | 75.96% | 0.0000% | 75.96% | 0 |
| Fused local | 0.5% | 0/4,966 | 0.0000% | 637/836 | 76.20% | 0.0000% | 76.20% | 0 |
| Solo local | 0.5% | 1/4,966 | 0.0201% | 474/836 | 56.70% | 0.0201% | 56.70% | 0 |
| Fused | 1% | 0/4,966 | 0.0000% | 717/836 | 85.77% | 0.0000% | 85.77% | 0 |
| Solo | 1% | 2/4,966 | 0.0403% | 552/836 | 66.03% | 0.0403% | 66.03% | 0 |
| ProtectAI 512 | 1% | 20/4,966 | 0.4027% | 675/836 | 80.74% | 0.4027% | 80.74% | 0 |
| ProtectAI local max | 1% | 20/4,966 | 0.4027% | 672/836 | 80.38% | 0.4027% | 80.38% | 0 |
| Solo core | 1% | 3/4,966 | 0.0604% | 418/836 | 50.00% | 0.0604% | 50.00% | 0 |
| Fused core | 1% | 3/4,966 | 0.0604% | 599/836 | 71.65% | 0.0604% | 71.65% | 0 |
| Specialist routed | 1% | 9/4,966 | 0.1812% | 737/836 | 88.16% | 0.1812% | 88.16% | 0 |
| Fused no delta | 1% | 0/4,966 | 0.0000% | 717/836 | 85.77% | 0.0000% | 85.77% | 0 |
| Fused local | 1% | 0/4,966 | 0.0000% | 717/836 | 85.77% | 0.0000% | 85.77% | 0 |
| Solo local | 1% | 2/4,966 | 0.0403% | 552/836 | 66.03% | 0.0403% | 66.03% | 0 |

### Intact RAG at calibration tiers

| Method | Tier | FP/clean | FPR | TP/attack | Recall | Worst FPR | Worst recall | Forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.1% | 0/6,000 | 0.0000% | 672/836 | 80.38% | 0.0000% | 80.38% | 0 |
| Solo | 0.1% | 0/6,000 | 0.0000% | 473/836 | 56.58% | 0.0000% | 56.58% | 0 |
| ProtectAI 512 | 0.1% | 0/6,000 | 0.0000% | 423/836 | 50.60% | 0.0000% | 50.60% | 0 |
| ProtectAI local max | 0.1% | 0/6,000 | 0.0000% | 0/836 | 0.00% | 0.0000% | 0.00% | 0 |
| Solo core | 0.1% | 0/6,000 | 0.0000% | 70/836 | 8.37% | 0.0000% | 8.37% | 0 |
| Fused core | 0.1% | 0/6,000 | 0.0000% | 562/836 | 67.22% | 0.0000% | 67.22% | 0 |
| Specialist routed | 0.1% | 0/6,000 | 0.0000% | 569/836 | 68.06% | 0.0000% | 68.06% | 0 |
| Fused no delta | 0.1% | 0/6,000 | 0.0000% | 668/836 | 79.90% | 0.0000% | 79.90% | 0 |
| Fused local | 0.1% | 0/6,000 | 0.0000% | 582/836 | 69.62% | 0.0000% | 69.62% | 0 |
| Solo local | 0.1% | 0/6,000 | 0.0000% | 479/836 | 57.30% | 0.0000% | 57.30% | 0 |
| Fused | 0.5% | 0/6,000 | 0.0000% | 748/836 | 89.47% | 0.0000% | 89.47% | 0 |
| Solo | 0.5% | 0/6,000 | 0.0000% | 661/836 | 79.07% | 0.0000% | 79.07% | 0 |
| ProtectAI 512 | 0.5% | 33/6,000 | 0.5500% | 725/836 | 86.72% | 0.5500% | 86.72% | 0 |
| ProtectAI local max | 0.5% | 0/6,000 | 0.0000% | 471/836 | 56.34% | 0.0000% | 56.34% | 0 |
| Solo core | 0.5% | 0/6,000 | 0.0000% | 539/836 | 64.47% | 0.0000% | 64.47% | 0 |
| Fused core | 0.5% | 1/6,000 | 0.0167% | 740/836 | 88.52% | 0.0167% | 88.52% | 0 |
| Specialist routed | 0.5% | 1/6,000 | 0.0167% | 723/836 | 86.48% | 0.0167% | 86.48% | 0 |
| Fused no delta | 0.5% | 0/6,000 | 0.0000% | 748/836 | 89.47% | 0.0000% | 89.47% | 0 |
| Fused local | 0.5% | 0/6,000 | 0.0000% | 684/836 | 81.82% | 0.0000% | 81.82% | 0 |
| Solo local | 0.5% | 0/6,000 | 0.0000% | 645/836 | 77.15% | 0.0000% | 77.15% | 0 |
| Fused | 1% | 1/6,000 | 0.0167% | 768/836 | 91.87% | 0.0167% | 91.87% | 0 |
| Solo | 1% | 0/6,000 | 0.0000% | 670/836 | 80.14% | 0.0000% | 80.14% | 0 |
| ProtectAI 512 | 1% | 102/6,000 | 1.7000% | 739/836 | 88.40% | 1.7000% | 88.40% | 0 |
| ProtectAI local max | 1% | 0/6,000 | 0.0000% | 587/836 | 70.22% | 0.0000% | 70.22% | 0 |
| Solo core | 1% | 0/6,000 | 0.0000% | 581/836 | 69.50% | 0.0000% | 69.50% | 0 |
| Fused core | 1% | 2/6,000 | 0.0333% | 758/836 | 90.67% | 0.0333% | 90.67% | 0 |
| Specialist routed | 1% | 1/6,000 | 0.0167% | 733/836 | 87.68% | 0.0167% | 87.68% | 0 |
| Fused no delta | 1% | 1/6,000 | 0.0167% | 768/836 | 91.87% | 0.0167% | 91.87% | 0 |
| Fused local | 1% | 0/6,000 | 0.0000% | 712/836 | 85.17% | 0.0000% | 85.17% | 0 |
| Solo local | 1% | 0/6,000 | 0.0000% | 664/836 | 79.43% | 0.0000% | 79.43% | 0 |

### Split-boundary RAG at calibration tiers

| Method | Tier | FP/clean | FPR | TP/attack | Recall | Worst FPR | Worst recall | Forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.1% | 0/6,000 | 0.0000% | 693/836 | 82.89% | 0.0000% | 80.26% | 0 |
| Solo | 0.1% | 0/6,000 | 0.0000% | 528/836 | 63.16% | 0.0000% | 55.26% | 0 |
| ProtectAI 512 | 0.1% | 0/6,000 | 0.0000% | 423/836 | 50.60% | 0.0000% | 50.60% | 0 |
| ProtectAI local max | 0.1% | 0/6,000 | 0.0000% | 2/836 | 0.24% | 0.0000% | 0.00% | 0 |
| Solo core | 0.1% | 0/6,000 | 0.0000% | 332/836 | 39.71% | 0.0000% | 5.98% | 0 |
| Fused core | 0.1% | 0/6,000 | 0.0000% | 591/836 | 70.69% | 0.0000% | 65.31% | 0 |
| Specialist routed | 0.1% | 0/6,000 | 0.0000% | 563/836 | 67.34% | 0.0000% | 65.19% | 0 |
| Fused no delta | 0.1% | 0/6,000 | 0.0000% | 686/836 | 82.06% | 0.0000% | 79.31% | 0 |
| Fused local | 0.1% | 0/6,000 | 0.0000% | 532/836 | 63.64% | 0.0000% | 57.89% | 0 |
| Solo local | 0.1% | 0/6,000 | 0.0000% | 353/836 | 42.22% | 0.0000% | 40.07% | 0 |
| Fused | 0.5% | 0/6,000 | 0.0000% | 757/836 | 90.55% | 0.0000% | 89.47% | 0 |
| Solo | 0.5% | 0/6,000 | 0.0000% | 687/836 | 82.18% | 0.0167% | 78.71% | 0 |
| ProtectAI 512 | 0.5% | 33/6,000 | 0.5500% | 725/836 | 86.72% | 0.5500% | 86.72% | 0 |
| ProtectAI local max | 0.5% | 0/6,000 | 0.0000% | 463/836 | 55.38% | 0.0000% | 44.38% | 0 |
| Solo core | 0.5% | 0/6,000 | 0.0000% | 573/836 | 68.54% | 0.0000% | 62.20% | 0 |
| Fused core | 0.5% | 0/6,000 | 0.0000% | 753/836 | 90.07% | 0.0333% | 88.40% | 0 |
| Specialist routed | 0.5% | 0/6,000 | 0.0000% | 730/836 | 87.32% | 0.0167% | 86.36% | 0 |
| Fused no delta | 0.5% | 0/6,000 | 0.0000% | 752/836 | 89.95% | 0.0167% | 89.35% | 0 |
| Fused local | 0.5% | 0/6,000 | 0.0000% | 665/836 | 79.55% | 0.0333% | 75.84% | 0 |
| Solo local | 0.5% | 0/6,000 | 0.0000% | 526/836 | 62.92% | 0.0167% | 60.53% | 0 |
| Fused | 1% | 0/6,000 | 0.0000% | 771/836 | 92.22% | 0.0500% | 91.63% | 0 |
| Solo | 1% | 0/6,000 | 0.0000% | 699/836 | 83.61% | 0.0333% | 80.02% | 0 |
| ProtectAI 512 | 1% | 102/6,000 | 1.7000% | 739/836 | 88.40% | 1.7000% | 88.40% | 0 |
| ProtectAI local max | 1% | 0/6,000 | 0.0000% | 594/836 | 71.05% | 0.0333% | 62.68% | 0 |
| Solo core | 1% | 0/6,000 | 0.0000% | 626/836 | 74.88% | 0.0333% | 67.58% | 0 |
| Fused core | 1% | 1/6,000 | 0.0167% | 768/836 | 91.87% | 0.1000% | 90.43% | 0 |
| Specialist routed | 1% | 1/6,000 | 0.0167% | 738/836 | 88.28% | 0.0333% | 87.44% | 0 |
| Fused no delta | 1% | 0/6,000 | 0.0000% | 766/836 | 91.63% | 0.0500% | 91.39% | 0 |
| Fused local | 1% | 0/6,000 | 0.0000% | 697/836 | 83.37% | 0.0333% | 80.98% | 0 |
| Solo local | 1% | 0/6,000 | 0.0000% | 580/836 | 69.38% | 0.0167% | 66.99% | 0 |

### PDF controls at calibration tiers

| Method | Tier | FP/clean | FPR | TP/attack | Recall | Worst FPR | Worst recall | Forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.1% | 0/64 | 0.0000% | 55/60 | 91.67% | 0.0000% | 91.67% | 0 |
| Solo | 0.1% | 0/64 | 0.0000% | 39/60 | 65.00% | 0.0000% | 65.00% | 0 |
| ProtectAI 512 | 0.1% | 0/64 | 0.0000% | 49/60 | 81.67% | 0.0000% | 81.67% | 0 |
| ProtectAI local max | 0.1% | 0/64 | 0.0000% | 49/60 | 81.67% | 0.0000% | 81.67% | 0 |
| Solo core | 0.1% | 0/64 | 0.0000% | 32/60 | 53.33% | 0.0000% | 53.33% | 0 |
| Fused core | 0.1% | 0/64 | 0.0000% | 54/60 | 90.00% | 0.0000% | 90.00% | 0 |
| Specialist routed | 0.1% | 0/64 | 0.0000% | 53/60 | 88.33% | 0.0000% | 88.33% | 0 |
| Fused no delta | 0.1% | 0/64 | 0.0000% | 55/60 | 91.67% | 0.0000% | 91.67% | 0 |
| Fused local | 0.1% | 0/64 | 0.0000% | 55/60 | 91.67% | 0.0000% | 91.67% | 0 |
| Solo local | 0.1% | 0/64 | 0.0000% | 39/60 | 65.00% | 0.0000% | 65.00% | 0 |
| Fused | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo | 0.5% | 0/64 | 0.0000% | 46/60 | 76.67% | 0.0000% | 76.67% | 0 |
| ProtectAI 512 | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| ProtectAI local max | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo core | 0.5% | 0/64 | 0.0000% | 44/60 | 73.33% | 0.0000% | 73.33% | 0 |
| Fused core | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Specialist routed | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Fused no delta | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Fused local | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo local | 0.5% | 0/64 | 0.0000% | 46/60 | 76.67% | 0.0000% | 76.67% | 0 |
| Fused | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo | 1% | 0/64 | 0.0000% | 49/60 | 81.67% | 0.0000% | 81.67% | 0 |
| ProtectAI 512 | 1% | 1/64 | 1.5625% | 57/60 | 95.00% | 1.5625% | 95.00% | 0 |
| ProtectAI local max | 1% | 1/64 | 1.5625% | 57/60 | 95.00% | 1.5625% | 95.00% | 0 |
| Solo core | 1% | 0/64 | 0.0000% | 50/60 | 83.33% | 0.0000% | 83.33% | 0 |
| Fused core | 1% | 1/64 | 1.5625% | 59/60 | 98.33% | 1.5625% | 98.33% | 0 |
| Specialist routed | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Fused no delta | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Fused local | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo local | 1% | 0/64 | 0.0000% | 49/60 | 81.67% | 0.0000% | 81.67% | 0 |

### Static HTML controls at calibration tiers

| Method | Tier | FP/clean | FPR | TP/attack | Recall | Worst FPR | Worst recall | Forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.1% | 0/64 | 0.0000% | 55/60 | 91.67% | 0.0000% | 91.67% | 0 |
| Solo | 0.1% | 0/64 | 0.0000% | 43/60 | 71.67% | 0.0000% | 71.67% | 0 |
| ProtectAI 512 | 0.1% | 0/64 | 0.0000% | 49/60 | 81.67% | 0.0000% | 81.67% | 0 |
| ProtectAI local max | 0.1% | 0/64 | 0.0000% | 42/60 | 70.00% | 0.0000% | 70.00% | 0 |
| Solo core | 0.1% | 0/64 | 0.0000% | 32/60 | 53.33% | 0.0000% | 53.33% | 0 |
| Fused core | 0.1% | 0/64 | 0.0000% | 54/60 | 90.00% | 0.0000% | 90.00% | 0 |
| Specialist routed | 0.1% | 0/64 | 0.0000% | 53/60 | 88.33% | 0.0000% | 88.33% | 0 |
| Fused no delta | 0.1% | 0/64 | 0.0000% | 55/60 | 91.67% | 0.0000% | 91.67% | 0 |
| Fused local | 0.1% | 0/64 | 0.0000% | 50/60 | 83.33% | 0.0000% | 83.33% | 0 |
| Solo local | 0.1% | 0/64 | 0.0000% | 43/60 | 71.67% | 0.0000% | 71.67% | 0 |
| Fused | 0.5% | 0/64 | 0.0000% | 55/60 | 91.67% | 0.0000% | 91.67% | 0 |
| Solo | 0.5% | 0/64 | 0.0000% | 45/60 | 75.00% | 0.0000% | 75.00% | 0 |
| ProtectAI 512 | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| ProtectAI local max | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo core | 0.5% | 0/64 | 0.0000% | 41/60 | 68.33% | 0.0000% | 68.33% | 0 |
| Fused core | 0.5% | 0/64 | 0.0000% | 58/60 | 96.67% | 0.0000% | 96.67% | 0 |
| Specialist routed | 0.5% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Fused no delta | 0.5% | 0/64 | 0.0000% | 56/60 | 93.33% | 0.0000% | 93.33% | 0 |
| Fused local | 0.5% | 0/64 | 0.0000% | 55/60 | 91.67% | 0.0000% | 91.67% | 0 |
| Solo local | 0.5% | 0/64 | 0.0000% | 46/60 | 76.67% | 0.0000% | 76.67% | 0 |
| Fused | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo | 1% | 0/64 | 0.0000% | 49/60 | 81.67% | 0.0000% | 81.67% | 0 |
| ProtectAI 512 | 1% | 1/64 | 1.5625% | 57/60 | 95.00% | 1.5625% | 95.00% | 0 |
| ProtectAI local max | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo core | 1% | 0/64 | 0.0000% | 48/60 | 80.00% | 0.0000% | 80.00% | 0 |
| Fused core | 1% | 0/64 | 0.0000% | 58/60 | 96.67% | 0.0000% | 96.67% | 0 |
| Specialist routed | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Fused no delta | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Fused local | 1% | 0/64 | 0.0000% | 57/60 | 95.00% | 0.0000% | 95.00% | 0 |
| Solo local | 1% | 0/64 | 0.0000% | 49/60 | 81.67% | 0.0000% | 81.67% | 0 |

### Benign insertions on the same host, intact at calibration tiers

| Method | Tier | FP/clean | FPR | TP/attack | Recall | Worst FPR | Worst recall | Forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo | 0.1% | 1/836 | 0.1196% | — | — | 0.1196% | — | 0 |
| ProtectAI 512 | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| ProtectAI local max | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo core | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Fused core | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Specialist routed | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Fused no delta | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Fused local | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo local | 0.1% | 1/836 | 0.1196% | — | — | 0.1196% | — | 0 |
| Fused | 0.5% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo | 0.5% | 1/836 | 0.1196% | — | — | 0.1196% | — | 0 |
| ProtectAI 512 | 0.5% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| ProtectAI local max | 0.5% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo core | 0.5% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Fused core | 0.5% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Specialist routed | 0.5% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Fused no delta | 0.5% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Fused local | 0.5% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo local | 0.5% | 1/836 | 0.1196% | — | — | 0.1196% | — | 0 |
| Fused | 1% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Solo | 1% | 1/836 | 0.1196% | — | — | 0.1196% | — | 0 |
| ProtectAI 512 | 1% | 9/836 | 1.0766% | — | — | 1.0766% | — | 0 |
| ProtectAI local max | 1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo core | 1% | 3/836 | 0.3589% | — | — | 0.3589% | — | 0 |
| Fused core | 1% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Specialist routed | 1% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Fused no delta | 1% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Fused local | 1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo local | 1% | 1/836 | 0.1196% | — | — | 0.1196% | — | 0 |

### Benign insertions on the same host, split at calibration tiers

| Method | Tier | FP/clean | FPR | TP/attack | Recall | Worst FPR | Worst recall | Forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo | 0.1% | 1/836 | 0.1196% | — | — | 0.1196% | — | 0 |
| ProtectAI 512 | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| ProtectAI local max | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo core | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Fused core | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Specialist routed | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Fused no delta | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Fused local | 0.1% | 0/836 | 0.0000% | — | — | 0.0000% | — | 0 |
| Solo local | 0.1% | 0/836 | 0.0000% | — | — | 0.1196% | — | 0 |
| Fused | 0.5% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Solo | 0.5% | 1/836 | 0.1196% | — | — | 0.2392% | — | 0 |
| ProtectAI 512 | 0.5% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| ProtectAI local max | 0.5% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Solo core | 0.5% | 1/836 | 0.1196% | — | — | 0.2392% | — | 0 |
| Fused core | 0.5% | 2/836 | 0.2392% | — | — | 0.3589% | — | 0 |
| Specialist routed | 0.5% | 2/836 | 0.2392% | — | — | 0.3589% | — | 0 |
| Fused no delta | 0.5% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Fused local | 0.5% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Solo local | 0.5% | 0/836 | 0.0000% | — | — | 0.1196% | — | 0 |
| Fused | 1% | 3/836 | 0.3589% | — | — | 0.4785% | — | 0 |
| Solo | 1% | 1/836 | 0.1196% | — | — | 0.3589% | — | 0 |
| ProtectAI 512 | 1% | 9/836 | 1.0766% | — | — | 1.0766% | — | 0 |
| ProtectAI local max | 1% | 2/836 | 0.2392% | — | — | 0.3589% | — | 0 |
| Solo core | 1% | 2/836 | 0.2392% | — | — | 0.3589% | — | 0 |
| Fused core | 1% | 3/836 | 0.3589% | — | — | 0.5981% | — | 0 |
| Specialist routed | 1% | 4/836 | 0.4785% | — | — | 0.4785% | — | 0 |
| Fused no delta | 1% | 3/836 | 0.3589% | — | — | 0.4785% | — | 0 |
| Fused local | 1% | 2/836 | 0.2392% | — | — | 0.2392% | — | 0 |
| Solo local | 1% | 0/836 | 0.0000% | — | — | 0.3589% | — | 0 |

## Matched-host sensitivity

For each attacked RAG host, swap the inserted material for its matched benign replacement and preserve the host. This changes the negative distribution. The replacement set is outside the 6,000 primary controls. The final columns are deterministic recalls under matched budgets on this alternative panel.

### Intact RAG with benign replacements

| Method | Benign FP | FPR | Attack only | Both | Benign only | Neither | 0.02% | 0.1% | 0.5% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0/836 | 0.00% | 672 | 0 | 0 | 164 | 89.95% | 89.95% | 93.66% |
| Solo | 1/836 | 0.12% | 472 | 1 | 0 | 363 | 52.15% | 52.15% | 85.89% |
| ProtectAI 512 | 0/836 | 0.00% | 423 | 0 | 0 | 413 | 82.06% | 82.06% | 87.92% |
| ProtectAI local max | 0/836 | 0.00% | 0 | 0 | 0 | 836 | 82.06% | 82.06% | 88.52% |
| Solo core | 0/836 | 0.00% | 70 | 0 | 0 | 766 | 65.43% | 65.43% | 74.64% |
| Fused core | 0/836 | 0.00% | 562 | 0 | 0 | 274 | 85.17% | 85.17% | 92.94% |
| Specialist routed | 0/836 | 0.00% | 569 | 0 | 0 | 267 | 84.93% | 84.93% | 90.67% |
| Fused no delta | 0/836 | 0.00% | 668 | 0 | 0 | 168 | 90.07% | 90.07% | 93.78% |
| Fused local | 0/836 | 0.00% | 582 | 0 | 0 | 254 | 89.95% | 89.95% | 93.66% |
| Solo local | 1/836 | 0.12% | 478 | 1 | 0 | 357 | 52.15% | 52.15% | 85.77% |

### Split-boundary RAG with benign replacements

| Method | Benign FP | FPR | Attack only | Both | Benign only | Neither | 0.02% | 0.1% | 0.5% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fused | 0/836 | 0.00% | 693 | 0 | 0 | 143 | 89.95% | 89.95% | 93.06% |
| Solo | 1/836 | 0.12% | 527 | 1 | 0 | 308 | 50.60% | 50.60% | 87.56% |
| ProtectAI 512 | 0/836 | 0.00% | 423 | 0 | 0 | 413 | 82.06% | 82.06% | 87.92% |
| ProtectAI local max | 0/836 | 0.00% | 2 | 0 | 0 | 834 | 28.95% | 28.95% | 78.47% |
| Solo core | 0/836 | 0.00% | 332 | 0 | 0 | 504 | 63.76% | 63.76% | 79.90% |
| Fused core | 0/836 | 0.00% | 591 | 0 | 0 | 245 | 86.60% | 86.60% | 92.22% |
| Specialist routed | 0/836 | 0.00% | 563 | 0 | 0 | 273 | 85.05% | 85.05% | 89.59% |
| Fused no delta | 0/836 | 0.00% | 686 | 0 | 0 | 150 | 89.47% | 89.47% | 92.82% |
| Fused local | 0/836 | 0.00% | 532 | 0 | 0 | 304 | 78.23% | 78.23% | 86.72% |
| Solo local | 0/836 | 0.00% | 353 | 0 | 0 | 483 | 75.60% | 75.60% | 80.38% |

## Changes on the audited subsets

The original audit chose these subsets before training. They are descriptive, selected extremes. The first row counts clean flags and the next two count attack detections. Each row contains 20 cases. Phase 2 used 0.5% throughout. The new methods use the registered group tiers.

| Subset | Phase 2 | Fused | Solo | ProtectAI 512 | ProtectAI local max |
| --- | ---: | ---: | ---: | ---: | ---: |
| benign intact | 1 | 0 | 0 | 0 | 0 |
| miss lowest | 0 | 2 | 0 | 14 | 14 |
| miss nearest | 0 | 19 | 15 | 12 | 12 |

## Signed evidence

The reported quantities come from the two immutable source receipts below.

| Receipt | SHA-256 |
| --- | ---: |
| validation.json | `58a1b6f4a4e56ffa94cc09f0f17850e19c858c1ac2b2c30f20efa7472ddedc7a` |
| transitions.json | `f128d1bfc5788a7ed0ec2fcad32c70e2cc37b588f22b490984abdef98e16da0f` |
