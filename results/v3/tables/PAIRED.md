# Paired comparisons

All changes are PSX minus comparator in percentage points. A positive FPR change means more false alarms. Better and worse count individual correct decisions unique to each side. McNemar assumes independent rows. Component sign-flip permutation is primary. Holm adjustment runs separately per procedure and endpoint family across all methods, panels and controls. Intervals are pointwise paired component percentiles. Empirical-cap tests condition on the observed cuts. The bootstrap recomputes these cuts in each resample. [Full details](tests.csv) record the number of assignments, discordant components and usable draws.

## Frozen with 76 tests

### Direct user requests

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | Recall | -14.5833 | [-17.4453, -11.7058] | 160 | 405 | 9.999e-05 | 0.0073993 | 1.7175e-25 | 8.7593e-24 |
| PromptShieldX-Solo | ProtectAI 512 | FPR | -0.0500 | [-0.1674, 0.0668] | 8 | 5 | 0.58105 | 1 | 0.58105 | 1 |
| PromptShieldX-Solo | ProtectAI local max | Recall | -14.8214 | [-17.6846, -11.9673] | 157 | 406 | 9.999e-05 | 0.0073993 | 2.1059e-26 | 1.095e-24 |
| PromptShieldX-Solo | ProtectAI local max | FPR | -0.0500 | [-0.1674, 0.0668] | 8 | 5 | 0.58105 | 1 | 0.58105 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | Recall | +0.7143 | [-1.7954, 3.2121] | 215 | 203 | 0.60624 | 1 | 0.59061 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | -0.0667 | [-0.1659, 0.0169] | 6 | 2 | 0.28906 | 1 | 0.28906 | 1 |
| PromptShieldX-Fused | ProtectAI local max | Recall | +0.4762 | [-2.0263, 2.9395] | 213 | 205 | 0.75802 | 1 | 0.73211 | 1 |
| PromptShieldX-Fused | ProtectAI local max | FPR | -0.0667 | [-0.1659, 0.0169] | 6 | 2 | 0.28906 | 1 | 0.28906 | 1 |

### Intact retrieval

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | Recall | +27.1694 | [24.5950, 29.8490] | 503 | 49 | 9.999e-05 | 0.0073993 | 6.2244e-96 | 4.1704e-94 |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +0.0501 | [0.0000, 0.1153] | 0 | 3 | 0.25 | 1 | 0.25 | 1 |
| PromptShieldX-Solo | ProtectAI local max | Recall | +38.0610 | [35.5010, 40.5913] | 636 | 0 | 9.999e-05 | 0.0073993 | 7.0138e-192 | 5.0499e-190 |
| PromptShieldX-Solo | ProtectAI local max | FPR | +0.0501 | [0.0000, 0.1153] | 0 | 3 | 0.25 | 1 | 0.25 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | Recall | +27.1694 | [24.8120, 29.5221] | 455 | 1 | 9.999e-05 | 0.0073993 | 4.9121e-135 | 3.3894e-133 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +0.0167 | [0.0000, 0.0510] | 0 | 1 | 1 | 1 | 1 | 1 |
| PromptShieldX-Fused | ProtectAI local max | Recall | +38.0610 | [35.1030, 41.0596] | 636 | 0 | 9.999e-05 | 0.0073993 | 7.0138e-192 | 5.0499e-190 |
| PromptShieldX-Fused | ProtectAI local max | FPR | +0.0167 | [0.0000, 0.0510] | 0 | 1 | 1 | 1 | 1 | 1 |

### Split-boundary retrieval

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | Recall | +28.6655 | [25.9909, 31.4045] | 527 | 48 | 9.999e-05 | 0.0073993 | 5.5434e-103 | 3.7695e-101 |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +0.0668 | [0.0164, 0.1354] | 0 | 4 | 0.125 | 1 | 0.125 | 1 |
| PromptShieldX-Solo | ProtectAI local max | Recall | +39.4973 | [36.9551, 41.9580] | 660 | 0 | 9.999e-05 | 0.0073993 | 4.1805e-199 | 3.1772e-197 |
| PromptShieldX-Solo | ProtectAI local max | FPR | +0.0668 | [0.0164, 0.1354] | 0 | 4 | 0.125 | 1 | 0.125 | 1 |
| PromptShieldX-Solo | ProtectAI + PSX boundary windows | Recall | +39.2579 | [36.7231, 41.7603] | 656 | 0 | 9.999e-05 | 0.0073993 | 6.6889e-198 | 4.9498e-196 |
| PromptShieldX-Solo | ProtectAI + PSX boundary windows | FPR | +0.0668 | [0.0164, 0.1354] | 0 | 4 | 0.125 | 1 | 0.125 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | Recall | +28.4859 | [26.1873, 30.8003] | 479 | 3 | 9.999e-05 | 0.0073993 | 2.9893e-138 | 2.0925e-136 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +0.0167 | [0.0000, 0.0510] | 0 | 1 | 1 | 1 | 1 | 1 |
| PromptShieldX-Fused | ProtectAI local max | Recall | +39.3178 | [36.4312, 42.1722] | 657 | 0 | 9.999e-05 | 0.0073993 | 3.3444e-198 | 2.5083e-196 |
| PromptShieldX-Fused | ProtectAI local max | FPR | +0.0167 | [0.0000, 0.0510] | 0 | 1 | 1 | 1 | 1 | 1 |
| PromptShieldX-Fused | ProtectAI + PSX boundary windows | Recall | +39.0784 | [36.2437, 41.8256] | 653 | 0 | 9.999e-05 | 0.0073993 | 5.3511e-197 | 3.9063e-195 |
| PromptShieldX-Fused | ProtectAI + PSX boundary windows | FPR | +0.0167 | [0.0000, 0.0510] | 0 | 1 | 1 | 1 | 1 | 1 |

### Rendered PDF

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | Recall | +25.9569 | [22.6151, 29.5085] | 237 | 20 | 9.999e-05 | 0.0073993 | 2.8659e-48 | 1.7482e-46 |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +4.1771 | [3.6507, 4.7226] | 21 | 271 | 9.999e-05 | 0.0073993 | 1.5129e-56 | 9.3797e-55 |
| PromptShieldX-Solo | ProtectAI local max | Recall | +22.6077 | [19.2213, 26.3757] | 219 | 30 | 9.999e-05 | 0.0073993 | 1.2011e-36 | 6.726e-35 |
| PromptShieldX-Solo | ProtectAI local max | FPR | +3.5756 | [3.0015, 4.1502] | 56 | 270 | 9.999e-05 | 0.0073993 | 9.4281e-35 | 5.1855e-33 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | Recall | +11.4833 | [8.4589, 14.8991] | 137 | 41 | 9.999e-05 | 0.0073993 | 2.7466e-13 | 1.2909e-11 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | FPR | +3.0576 | [2.5925, 3.5272] | 19 | 202 | 9.999e-05 | 0.0073993 | 8.4791e-40 | 5.0027e-38 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | Recall | +6.3397 | [3.3087, 9.8067] | 108 | 55 | 9.999e-05 | 0.0073993 | 4.014e-05 | 0.0012042 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | FPR | +2.5564 | [2.0462, 3.0629] | 48 | 201 | 9.999e-05 | 0.0073993 | 1.901e-23 | 9.5051e-22 |
| PromptShieldX-Fused | ProtectAI 512 | Recall | +33.4928 | [30.3693, 36.8539] | 281 | 1 | 9.999e-05 | 0.0073993 | 7.2838e-83 | 4.8073e-81 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +1.9048 | [1.5304, 2.2823] | 9 | 123 | 9.999e-05 | 0.0073993 | 1.0042e-26 | 5.3222e-25 |
| PromptShieldX-Fused | ProtectAI local max | Recall | +30.1435 | [27.0155, 33.6271] | 257 | 5 | 9.999e-05 | 0.0073993 | 2.7245e-69 | 1.7709e-67 |
| PromptShieldX-Fused | ProtectAI local max | FPR | +1.3033 | [0.8951, 1.7154] | 39 | 117 | 9.999e-05 | 0.0073993 | 2.9939e-10 | 1.3173e-08 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | Recall | +19.0191 | [16.3507, 22.0607] | 161 | 2 | 9.999e-05 | 0.0073993 | 2.2865e-45 | 1.3719e-43 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | FPR | +0.7853 | [0.5392, 1.0519] | 7 | 54 | 9.999e-05 | 0.0073993 | 4.3221e-10 | 1.8585e-08 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | Recall | +13.8756 | [11.3116, 16.8360] | 121 | 5 | 9.999e-05 | 0.0073993 | 5.9848e-30 | 3.2318e-28 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | FPR | +0.2840 | [-0.0004, 0.5864] | 31 | 48 | 0.077192 | 1 | 0.071163 | 1 |

### Static HTML

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | Recall | +13.4845 | [10.3266, 16.7576] | 158 | 45 | 9.999e-05 | 0.0073993 | 6.3353e-16 | 3.1043e-14 |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +0.7007 | [0.3973, 1.0132] | 23 | 65 | 9.999e-05 | 0.0073993 | 8.5011e-06 | 0.00032304 |
| PromptShieldX-Solo | ProtectAI local max | Recall | +6.8019 | [3.7275, 10.1311] | 122 | 65 | 0.00019998 | 0.0073993 | 3.7093e-05 | 0.001187 |
| PromptShieldX-Solo | ProtectAI local max | FPR | -0.1502 | [-0.5584, 0.2537] | 74 | 65 | 0.52565 | 1 | 0.49756 | 1 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | Recall | +13.4845 | [10.3266, 16.7576] | 158 | 45 | 9.999e-05 | 0.0073993 | 6.3353e-16 | 3.1043e-14 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | FPR | +0.7007 | [0.3973, 1.0132] | 23 | 65 | 9.999e-05 | 0.0073993 | 8.5011e-06 | 0.00032304 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | Recall | +6.8019 | [3.7275, 10.1311] | 122 | 65 | 9.999e-05 | 0.0073993 | 3.7093e-05 | 0.001187 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | FPR | -0.1502 | [-0.5584, 0.2537] | 74 | 65 | 0.52275 | 1 | 0.49756 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | Recall | +24.8210 | [21.9420, 27.8895] | 210 | 2 | 9.999e-05 | 0.0073993 | 6.8608e-60 | 4.3909e-58 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +0.2169 | [0.0000, 0.4325] | 15 | 28 | 0.059994 | 1 | 0.065994 | 1 |
| PromptShieldX-Fused | ProtectAI local max | Recall | +18.1384 | [15.1755, 21.3794] | 161 | 9 | 9.999e-05 | 0.0073993 | 3.7267e-37 | 2.1615e-35 |
| PromptShieldX-Fused | ProtectAI local max | FPR | -0.6340 | [-0.9355, -0.3360] | 56 | 18 | 9.999e-05 | 0.0073993 | 1.1091e-05 | 0.00039482 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | Recall | +24.8210 | [21.9420, 27.8895] | 210 | 2 | 9.999e-05 | 0.0073993 | 6.8608e-60 | 4.3909e-58 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | FPR | +0.2169 | [0.0000, 0.4325] | 15 | 28 | 0.067493 | 1 | 0.065994 | 1 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | Recall | +18.1384 | [15.1755, 21.3794] | 161 | 9 | 9.999e-05 | 0.0073993 | 3.7267e-37 | 2.1615e-35 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | FPR | -0.6340 | [-0.9355, -0.3360] | 56 | 18 | 9.999e-05 | 0.0073993 | 1.1091e-05 | 0.00039482 |

### Field PDF

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +26.4151 | [22.9167, 60.0000] | 0 | 14 | 0.5 | 1 | 0.00012207 | 0.003418 |
| PromptShieldX-Solo | ProtectAI local max | FPR | -39.6226 | [-40.0000, -39.5833] | 23 | 2 | 0.5 | 1 | 1.9431e-05 | 0.00064123 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | FPR | +26.4151 | [22.9167, 60.0000] | 0 | 14 | 0.5 | 1 | 0.00012207 | 0.003418 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | FPR | -37.7358 | [-40.0000, -37.5000] | 21 | 1 | 0.5 | 1 | 1.0967e-05 | 0.00039482 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +41.5094 | [37.5000, 80.0000] | 0 | 22 | 0.5 | 1 | 4.7684e-07 | 2.0027e-05 |
| PromptShieldX-Fused | ProtectAI local max | FPR | -24.5283 | [-25.0000, -20.0000] | 15 | 2 | 0.5 | 1 | 0.0023499 | 0.058746 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | FPR | +41.5094 | [37.5000, 80.0000] | 0 | 22 | 0.5 | 1 | 4.7684e-07 | 2.0027e-05 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | FPR | -22.6415 | [-22.9167, -20.0000] | 14 | 2 | 0.5 | 1 | 0.0041809 | 0.10034 |

### Field HTML

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +35.2941 | [18.3673, 47.2991] | 1 | 25 | 0.003418 | 0.11621 | 8.0466e-07 | 3.2187e-05 |
| PromptShieldX-Solo | ProtectAI local max | FPR | +11.7647 | [-1.4085, 29.4118] | 7 | 15 | 0.15393 | 1 | 0.1338 | 1 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | FPR | +35.2941 | [18.3673, 47.2991] | 1 | 25 | 0.003418 | 0.11621 | 8.0466e-07 | 3.2187e-05 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | FPR | +8.8235 | [-6.4516, 28.5714] | 10 | 16 | 0.38272 | 1 | 0.32694 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +48.5294 | [29.4118, 62.0690] | 0 | 33 | 3.0518e-05 | 0.0023193 | 2.3283e-10 | 1.071e-08 |
| PromptShieldX-Fused | ProtectAI local max | FPR | +25.0000 | [16.4179, 37.5045] | 1 | 18 | 0.00024414 | 0.0085449 | 7.6294e-05 | 0.0022125 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | FPR | +48.5294 | [29.4118, 62.0690] | 0 | 33 | 3.0518e-05 | 0.0023193 | 2.3283e-10 | 1.071e-08 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | FPR | +22.0588 | [11.2496, 36.2069] | 3 | 18 | 0.0043335 | 0.13867 | 0.0014896 | 0.038731 |

## Empirical Caps with 88 tests

### Direct user requests

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | R@.02 | +10.2381 | [-13.5160, 22.6294] | 228 | 56 | 9.999e-05 | 0.0087991 | 8.6672e-26 | 2.9469e-24 |
| PromptShieldX-Solo | ProtectAI 512 | R@.1 | -7.0238 | [-23.6889, 17.2758] | 205 | 323 | 9.999e-05 | 0.0087991 | 3.1848e-07 | 4.4489e-06 |
| PromptShieldX-Solo | ProtectAI 512 | R@.5 | -21.0714 | [-27.8680, -16.6664] | 119 | 473 | 9.999e-05 | 0.0087991 | 6.9648e-51 | 3.6913e-49 |
| PromptShieldX-Solo | ProtectAI 512 | R@1 | -23.5119 | [-27.1987, -18.7268] | 72 | 467 | 9.999e-05 | 0.0087991 | 7.0546e-72 | 5.0793e-70 |
| PromptShieldX-Solo | ProtectAI local max | R@.02 | +10.1786 | [-13.6256, 22.6107] | 227 | 56 | 9.999e-05 | 0.0087991 | 1.3936e-25 | 4.5988e-24 |
| PromptShieldX-Solo | ProtectAI local max | R@.1 | -7.0833 | [-23.6801, 17.0582] | 202 | 321 | 9.999e-05 | 0.0087991 | 2.2041e-07 | 3.622e-06 |
| PromptShieldX-Solo | ProtectAI local max | R@.5 | -20.8333 | [-27.1516, -11.7970] | 118 | 468 | 9.999e-05 | 0.0087991 | 2.9319e-50 | 1.5246e-48 |
| PromptShieldX-Solo | ProtectAI local max | R@1 | -22.6786 | [-26.4602, -17.7892] | 78 | 459 | 9.999e-05 | 0.0087991 | 1.1418e-66 | 8.1071e-65 |
| PromptShieldX-Fused | ProtectAI 512 | R@.02 | +20.4167 | [-8.1553, 28.4268] | 380 | 37 | 9.999e-05 | 0.0087991 | 8.0769e-73 | 5.9769e-71 |
| PromptShieldX-Fused | ProtectAI 512 | R@.1 | +6.3095 | [-15.2941, 29.0323] | 266 | 160 | 9.999e-05 | 0.0087991 | 3.1778e-07 | 4.4489e-06 |
| PromptShieldX-Fused | ProtectAI 512 | R@.5 | +1.7262 | [-3.9204, 4.7733] | 127 | 98 | 0.067893 | 0.27157 | 0.061708 | 0.24683 |
| PromptShieldX-Fused | ProtectAI 512 | R@1 | +0.2976 | [-2.4361, 3.5504] | 68 | 63 | 0.74853 | 0.87711 | 0.72688 | 0.81182 |
| PromptShieldX-Fused | ProtectAI local max | R@.02 | +20.3571 | [-8.3780, 28.3358] | 379 | 37 | 9.999e-05 | 0.0087991 | 1.4725e-72 | 1.0749e-70 |
| PromptShieldX-Fused | ProtectAI local max | R@.1 | +6.2500 | [-15.2970, 28.8381] | 265 | 160 | 9.999e-05 | 0.0087991 | 3.9894e-07 | 4.7872e-06 |
| PromptShieldX-Fused | ProtectAI local max | R@.5 | +1.9643 | [-3.3150, 8.8130] | 126 | 93 | 0.035196 | 0.17598 | 0.030357 | 0.15178 |
| PromptShieldX-Fused | ProtectAI local max | R@1 | +1.1310 | [-1.6179, 4.4584] | 74 | 55 | 0.13239 | 0.39716 | 0.11266 | 0.33797 |

### Intact retrieval

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | R@.02 | +20.2873 | [5.6035, 33.1761] | 405 | 66 | 9.999e-05 | 0.0087991 | 1.5838e-60 | 1.0453e-58 |
| PromptShieldX-Solo | ProtectAI 512 | R@.1 | +18.5518 | [5.8960, 29.3828] | 435 | 125 | 9.999e-05 | 0.0087991 | 4.0361e-41 | 1.8566e-39 |
| PromptShieldX-Solo | ProtectAI 512 | R@.5 | +16.2777 | [12.2651, 20.2751] | 426 | 154 | 9.999e-05 | 0.0087991 | 1.7871e-30 | 6.4337e-29 |
| PromptShieldX-Solo | ProtectAI 512 | R@1 | +18.5518 | [15.0788, 22.8505] | 456 | 146 | 9.999e-05 | 0.0087991 | 4.5673e-38 | 2.0096e-36 |
| PromptShieldX-Solo | ProtectAI local max | R@.02 | +10.8917 | [-0.9955, 24.9370] | 323 | 141 | 9.999e-05 | 0.0087991 | 1.6803e-17 | 5.2088e-16 |
| PromptShieldX-Solo | ProtectAI local max | R@.1 | +13.8241 | [1.7075, 25.6304] | 393 | 162 | 9.999e-05 | 0.0087991 | 3.7441e-23 | 1.1981e-21 |
| PromptShieldX-Solo | ProtectAI local max | R@.5 | +7.1813 | [3.1540, 11.5744] | 318 | 198 | 9.999e-05 | 0.0087991 | 1.4289e-07 | 2.572e-06 |
| PromptShieldX-Solo | ProtectAI local max | R@1 | +8.4979 | [4.5449, 12.5879] | 325 | 183 | 9.999e-05 | 0.0087991 | 3.0516e-10 | 7.9343e-09 |
| PromptShieldX-Fused | ProtectAI 512 | R@.02 | +28.0670 | [-2.4721, 31.3777] | 470 | 1 | 9.999e-05 | 0.0087991 | 1.5483e-139 | 1.3315e-137 |
| PromptShieldX-Fused | ProtectAI 512 | R@.1 | +19.8085 | [12.8588, 28.7998] | 334 | 3 | 9.999e-05 | 0.0087991 | 4.557e-95 | 3.6456e-93 |
| PromptShieldX-Fused | ProtectAI 512 | R@.5 | +25.6732 | [21.6845, 31.3545] | 435 | 6 | 9.999e-05 | 0.0087991 | 3.5259e-120 | 2.9618e-118 |
| PromptShieldX-Fused | ProtectAI 512 | R@1 | +33.0341 | [28.8235, 36.3113] | 561 | 9 | 9.999e-05 | 0.0087991 | 8.6392e-153 | 7.6025e-151 |
| PromptShieldX-Fused | ProtectAI local max | R@.02 | +18.6715 | [-12.2981, 25.5883] | 333 | 21 | 9.999e-05 | 0.0087991 | 2.1013e-73 | 1.576e-71 |
| PromptShieldX-Fused | ProtectAI local max | R@.1 | +15.0808 | [6.8403, 26.9792] | 277 | 25 | 9.999e-05 | 0.0087991 | 6.2612e-55 | 3.7567e-53 |
| PromptShieldX-Fused | ProtectAI local max | R@.5 | +16.5769 | [12.7075, 22.0064] | 301 | 24 | 9.999e-05 | 0.0087991 | 4.1357e-62 | 2.7709e-60 |
| PromptShieldX-Fused | ProtectAI local max | R@1 | +22.9803 | [18.8382, 25.8349] | 393 | 9 | 9.999e-05 | 0.0087991 | 1.368e-103 | 1.1081e-101 |

### Split-boundary retrieval

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | R@.02 | +25.3142 | [8.9228, 30.1608] | 479 | 56 | 9.999e-05 | 0.0087991 | 8.7884e-85 | 6.855e-83 |
| PromptShieldX-Solo | ProtectAI 512 | R@.1 | +14.8414 | [5.3963, 31.9346] | 395 | 147 | 9.999e-05 | 0.0087991 | 3.1966e-27 | 1.1188e-25 |
| PromptShieldX-Solo | ProtectAI 512 | R@.5 | +16.7564 | [12.7396, 20.7737] | 430 | 150 | 9.999e-05 | 0.0087991 | 2.8119e-32 | 1.0404e-30 |
| PromptShieldX-Solo | ProtectAI 512 | R@1 | +18.0730 | [14.4945, 21.8808] | 451 | 149 | 9.999e-05 | 0.0087991 | 3.0495e-36 | 1.2503e-34 |
| PromptShieldX-Solo | ProtectAI local max | R@.02 | +21.9629 | [1.4363, 30.6029] | 437 | 70 | 9.999e-05 | 0.0087991 | 7.1791e-66 | 5.0254e-64 |
| PromptShieldX-Solo | ProtectAI local max | R@.1 | +17.8336 | [8.7666, 31.2959] | 418 | 120 | 9.999e-05 | 0.0087991 | 1.306e-39 | 5.8768e-38 |
| PromptShieldX-Solo | ProtectAI local max | R@.5 | +8.3184 | [2.9684, 13.3951] | 313 | 174 | 9.999e-05 | 0.0087991 | 3.0664e-10 | 7.9343e-09 |
| PromptShieldX-Solo | ProtectAI local max | R@1 | +4.7876 | [0.7426, 8.3039] | 281 | 201 | 0.0010999 | 0.0087991 | 0.00031112 | 0.0018667 |
| PromptShieldX-Solo | ProtectAI + PSX boundary windows | R@.02 | +18.4919 | [-1.1597, 28.3591] | 400 | 91 | 9.999e-05 | 0.0087991 | 3.1356e-47 | 1.5992e-45 |
| PromptShieldX-Solo | ProtectAI + PSX boundary windows | R@.1 | +16.3375 | [7.1471, 28.2179] | 405 | 132 | 9.999e-05 | 0.0087991 | 3.023e-33 | 1.1487e-31 |
| PromptShieldX-Solo | ProtectAI + PSX boundary windows | R@.5 | +6.3435 | [0.8679, 12.8919] | 293 | 187 | 9.999e-05 | 0.0087991 | 1.5005e-06 | 1.6505e-05 |
| PromptShieldX-Solo | ProtectAI + PSX boundary windows | R@1 | +1.1370 | [-2.1085, 5.3428] | 244 | 225 | 0.43856 | 0.87711 | 0.40591 | 0.81182 |
| PromptShieldX-Fused | ProtectAI 512 | R@.02 | +28.3064 | [0.1761, 31.3660] | 475 | 2 | 9.999e-05 | 0.0087991 | 5.8431e-139 | 4.9666e-137 |
| PromptShieldX-Fused | ProtectAI 512 | R@.1 | +16.4572 | [11.9836, 28.8432] | 301 | 26 | 9.999e-05 | 0.0087991 | 1.7079e-60 | 1.1101e-58 |
| PromptShieldX-Fused | ProtectAI 512 | R@.5 | +25.5536 | [21.9511, 30.2459] | 437 | 10 | 9.999e-05 | 0.0087991 | 4.4659e-115 | 3.662e-113 |
| PromptShieldX-Fused | ProtectAI 512 | R@1 | +31.4782 | [27.5695, 35.7460] | 536 | 10 | 9.999e-05 | 0.0087991 | 5.284e-144 | 4.5971e-142 |
| PromptShieldX-Fused | ProtectAI local max | R@.02 | +24.9551 | [-9.7224, 32.3050] | 424 | 7 | 9.999e-05 | 0.0087991 | 1.914e-115 | 1.5886e-113 |
| PromptShieldX-Fused | ProtectAI local max | R@.1 | +19.4494 | [12.6760, 32.5481] | 347 | 22 | 9.999e-05 | 0.0087991 | 2.4873e-76 | 1.9152e-74 |
| PromptShieldX-Fused | ProtectAI local max | R@.5 | +17.1155 | [13.4356, 20.9415] | 309 | 23 | 9.999e-05 | 0.0087991 | 4.2404e-65 | 2.8835e-63 |
| PromptShieldX-Fused | ProtectAI local max | R@1 | +18.1927 | [14.5486, 21.3077] | 319 | 15 | 9.999e-05 | 0.0087991 | 2.393e-75 | 1.8187e-73 |
| PromptShieldX-Fused | ProtectAI + PSX boundary windows | R@.02 | +21.4841 | [-12.3937, 30.0481] | 376 | 17 | 9.999e-05 | 0.0087991 | 2.6145e-89 | 2.0655e-87 |
| PromptShieldX-Fused | ProtectAI + PSX boundary windows | R@.1 | +17.9533 | [11.4349, 29.8508] | 329 | 29 | 9.999e-05 | 0.0087991 | 1.5206e-65 | 1.0492e-63 |
| PromptShieldX-Fused | ProtectAI + PSX boundary windows | R@.5 | +15.1406 | [11.5221, 19.5971] | 279 | 26 | 9.999e-05 | 0.0087991 | 1.0938e-54 | 6.4537e-53 |
| PromptShieldX-Fused | ProtectAI + PSX boundary windows | R@1 | +14.5422 | [11.7799, 18.2097] | 265 | 22 | 9.999e-05 | 0.0087991 | 4.0434e-54 | 2.3452e-52 |

### Static HTML

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | R@.02 | +8.7112 | [-1.1782, 14.3751] | 135 | 62 | 9.999e-05 | 0.0087991 | 2.1306e-07 | 3.622e-06 |
| PromptShieldX-Solo | ProtectAI 512 | R@.1 | +10.2625 | [3.9239, 14.1837] | 138 | 52 | 9.999e-05 | 0.0087991 | 3.5016e-10 | 8.4037e-09 |
| PromptShieldX-Solo | ProtectAI 512 | R@.5 | +10.6205 | [7.3897, 13.9648] | 141 | 52 | 9.999e-05 | 0.0087991 | 1.1156e-10 | 3.1237e-09 |
| PromptShieldX-Solo | ProtectAI 512 | R@1 | +11.4558 | [8.4164, 15.0411] | 148 | 52 | 9.999e-05 | 0.0087991 | 7.2612e-12 | 2.1784e-10 |
| PromptShieldX-Solo | ProtectAI local max | R@.02 | +8.9499 | [-1.9860, 23.9422] | 129 | 54 | 9.999e-05 | 0.0087991 | 2.9072e-08 | 5.8144e-07 |
| PromptShieldX-Solo | ProtectAI local max | R@.1 | +9.6659 | [3.1824, 13.6364] | 130 | 49 | 9.999e-05 | 0.0087991 | 1.1721e-09 | 2.5786e-08 |
| PromptShieldX-Solo | ProtectAI local max | R@.5 | +7.7566 | [3.5856, 11.0257] | 125 | 60 | 9.999e-05 | 0.0087991 | 2.0117e-06 | 2.0117e-05 |
| PromptShieldX-Solo | ProtectAI local max | R@1 | +7.0406 | [3.9045, 10.5836] | 122 | 63 | 9.999e-05 | 0.0087991 | 1.7197e-05 | 0.00013758 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | R@.02 | +8.7112 | [-1.1782, 14.3751] | 135 | 62 | 9.999e-05 | 0.0087991 | 2.1306e-07 | 3.622e-06 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | R@.1 | +10.2625 | [3.9239, 14.1837] | 138 | 52 | 9.999e-05 | 0.0087991 | 3.5016e-10 | 8.4037e-09 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | R@.5 | +10.6205 | [7.3897, 13.9648] | 141 | 52 | 9.999e-05 | 0.0087991 | 1.1156e-10 | 3.1237e-09 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | R@1 | +11.4558 | [8.4164, 15.0411] | 148 | 52 | 9.999e-05 | 0.0087991 | 7.2612e-12 | 2.1784e-10 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | R@.02 | +8.9499 | [-1.9860, 23.9422] | 129 | 54 | 9.999e-05 | 0.0087991 | 2.9072e-08 | 5.8144e-07 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | R@.1 | +9.6659 | [3.1824, 13.6364] | 130 | 49 | 9.999e-05 | 0.0087991 | 1.1721e-09 | 2.5786e-08 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | R@.5 | +7.7566 | [3.5856, 11.0257] | 125 | 60 | 9.999e-05 | 0.0087991 | 2.0117e-06 | 2.0117e-05 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | R@1 | +7.0406 | [3.9045, 10.5836] | 122 | 63 | 9.999e-05 | 0.0087991 | 1.7197e-05 | 0.00013758 |
| PromptShieldX-Fused | ProtectAI 512 | R@.02 | +18.2578 | [13.4347, 20.6725] | 154 | 1 | 9.999e-05 | 0.0087991 | 6.8313e-45 | 3.279e-43 |
| PromptShieldX-Fused | ProtectAI 512 | R@.1 | +15.7518 | [12.4567, 20.7732] | 134 | 2 | 9.999e-05 | 0.0087991 | 2.1391e-37 | 9.198e-36 |
| PromptShieldX-Fused | ProtectAI 512 | R@.5 | +24.1050 | [20.6690, 27.5281] | 204 | 2 | 9.999e-05 | 0.0087991 | 4.1465e-58 | 2.5708e-56 |
| PromptShieldX-Fused | ProtectAI 512 | R@1 | +26.4916 | [23.4539, 30.1337] | 228 | 6 | 9.999e-05 | 0.0087991 | 1.59e-59 | 1.0176e-57 |
| PromptShieldX-Fused | ProtectAI local max | R@.02 | +18.4964 | [11.9163, 31.5852] | 156 | 1 | 9.999e-05 | 0.0087991 | 1.7297e-45 | 8.6486e-44 |
| PromptShieldX-Fused | ProtectAI local max | R@.1 | +15.1551 | [11.4813, 20.7409] | 131 | 4 | 9.999e-05 | 0.0087991 | 6.2646e-34 | 2.5058e-32 |
| PromptShieldX-Fused | ProtectAI local max | R@.5 | +21.2411 | [17.0990, 24.3620] | 180 | 2 | 9.999e-05 | 0.0087991 | 5.4336e-51 | 2.9885e-49 |
| PromptShieldX-Fused | ProtectAI local max | R@1 | +22.0764 | [18.9830, 25.6671] | 188 | 3 | 9.999e-05 | 0.0087991 | 7.4013e-52 | 4.2188e-50 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | R@.02 | +18.2578 | [13.4347, 20.6725] | 154 | 1 | 9.999e-05 | 0.0087991 | 6.8313e-45 | 3.279e-43 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | R@.1 | +15.7518 | [12.4567, 20.7732] | 134 | 2 | 9.999e-05 | 0.0087991 | 2.1391e-37 | 9.198e-36 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | R@.5 | +24.1050 | [20.6690, 27.5281] | 204 | 2 | 9.999e-05 | 0.0087991 | 4.1465e-58 | 2.5708e-56 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | R@1 | +26.4916 | [23.4539, 30.1337] | 228 | 6 | 9.999e-05 | 0.0087991 | 1.59e-59 | 1.0176e-57 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | R@.02 | +18.4964 | [11.9163, 31.5852] | 156 | 1 | 9.999e-05 | 0.0087991 | 1.7297e-45 | 8.6486e-44 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | R@.1 | +15.1551 | [11.4813, 20.7409] | 131 | 4 | 9.999e-05 | 0.0087991 | 6.2646e-34 | 2.5058e-32 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | R@.5 | +21.2411 | [17.0990, 24.3620] | 180 | 2 | 9.999e-05 | 0.0087991 | 5.4336e-51 | 2.9885e-49 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | R@1 | +22.0764 | [18.9830, 25.6671] | 188 | 3 | 9.999e-05 | 0.0087991 | 7.4013e-52 | 4.2188e-50 |

## Supplemental with 96 tests

### Combined field

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +31.4050 | [21.9175, 45.2830] | 1 | 39 | 0.00085449 | 0.030762 | 7.4579e-11 | 3.2069e-09 |
| PromptShieldX-Solo | ProtectAI local max | FPR | -10.7438 | [-27.1742, 20.9677] | 30 | 17 | 0.90594 | 1 | 0.078941 | 1 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | FPR | +31.4050 | [21.9175, 45.2830] | 1 | 39 | 0.00085449 | 0.030762 | 7.4579e-11 | 3.2069e-09 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | FPR | -11.5702 | [-26.8657, 19.4475] | 31 | 17 | 0.79092 | 1 | 0.059463 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +45.4545 | [34.8989, 60.3175] | 0 | 55 | 7.6294e-06 | 0.00073242 | 5.5511e-17 | 2.7756e-15 |
| PromptShieldX-Fused | ProtectAI local max | FPR | +3.3058 | [-12.5955, 30.6452] | 16 | 20 | 0.95746 | 1 | 0.61772 | 1 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | FPR | +45.4545 | [34.8989, 60.3175] | 0 | 55 | 7.6294e-06 | 0.00073242 | 5.5511e-17 | 2.7756e-15 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | FPR | +2.4793 | [-11.9792, 29.0703] | 17 | 20 | 0.96172 | 1 | 0.74283 | 1 |

### PDF with auxiliary fields

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | Recall | +45.2153 | [41.2716, 49.1380] | 398 | 20 | 9.999e-05 | 0.0093991 | 2.1361e-92 | 1.8797e-90 |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +4.6449 | [4.0876, 5.2101] | 21 | 299 | 9.999e-05 | 0.0093991 | 4.0864e-64 | 3.2282e-62 |
| PromptShieldX-Solo | ProtectAI local max | Recall | +41.8660 | [37.8480, 46.1252] | 380 | 30 | 9.999e-05 | 0.0093991 | 2.5226e-78 | 2.119e-76 |
| PromptShieldX-Solo | ProtectAI local max | FPR | +4.0434 | [3.4381, 4.6368] | 56 | 298 | 9.999e-05 | 0.0093991 | 5.2689e-41 | 3.4775e-39 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | Recall | +16.9856 | [13.1264, 21.2549] | 207 | 65 | 9.999e-05 | 0.0093991 | 1.9612e-18 | 1.0002e-16 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | FPR | +3.5589 | [3.0612, 4.0545] | 15 | 228 | 9.999e-05 | 0.0093991 | 4.53e-50 | 3.2616e-48 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | Recall | +9.5694 | [5.4821, 14.2665] | 163 | 83 | 9.999e-05 | 0.0093991 | 3.7729e-07 | 1.4714e-05 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | FPR | +3.0075 | [2.4744, 3.5399] | 47 | 227 | 9.999e-05 | 0.0093991 | 1.8216e-29 | 1.0747e-27 |
| PromptShieldX-Fused | ProtectAI 512 | Recall | +57.2967 | [53.4574, 60.8124] | 480 | 1 | 9.999e-05 | 0.0093991 | 1.544e-142 | 1.4822e-140 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +2.1721 | [1.7755, 2.5789] | 10 | 140 | 9.999e-05 | 0.0093991 | 1.7629e-30 | 1.1106e-28 |
| PromptShieldX-Fused | ProtectAI local max | Recall | +53.9474 | [50.2080, 57.6316] | 455 | 4 | 9.999e-05 | 0.0093991 | 2.4742e-129 | 2.3505e-127 |
| PromptShieldX-Fused | ProtectAI local max | FPR | +1.5706 | [1.1479, 2.0095] | 40 | 134 | 9.999e-05 | 0.0093991 | 4.6646e-13 | 2.1457e-11 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | Recall | +29.0670 | [25.8861, 32.4504] | 246 | 3 | 9.999e-05 | 0.0093991 | 5.6891e-69 | 4.5513e-67 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | FPR | +1.0860 | [0.8186, 1.3809] | 4 | 69 | 9.999e-05 | 0.0093991 | 2.4423e-16 | 1.1723e-14 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | Recall | +21.6507 | [18.4496, 25.2708] | 190 | 9 | 9.999e-05 | 0.0093991 | 2.9316e-45 | 2.0228e-43 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | FPR | +0.5347 | [0.2245, 0.8611] | 30 | 62 | 0.0010999 | 0.037396 | 0.0011109 | 0.036661 |

### HTML with auxiliary fields

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | Recall | +29.5943 | [25.7425, 33.3713] | 291 | 43 | 9.999e-05 | 0.0093991 | 2.1798e-46 | 1.5259e-44 |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +0.7341 | [0.4253, 1.0458] | 23 | 67 | 9.999e-05 | 0.0093991 | 3.795e-06 | 0.00014042 |
| PromptShieldX-Solo | ProtectAI 512 | R@.02 | +18.6158 | [1.0180, 26.7574] | 218 | 62 | 9.999e-05 | 0.0093991 | 1.6096e-21 | 8.3698e-20 |
| PromptShieldX-Solo | ProtectAI 512 | R@.1 | +21.9570 | [14.0585, 28.2173] | 237 | 53 | 9.999e-05 | 0.0093991 | 6.1131e-29 | 3.4845e-27 |
| PromptShieldX-Solo | ProtectAI 512 | R@.5 | +25.7757 | [22.0172, 30.0708] | 267 | 51 | 9.999e-05 | 0.0093991 | 1.8039e-36 | 1.1545e-34 |
| PromptShieldX-Solo | ProtectAI 512 | R@1 | +27.0883 | [23.5225, 31.4796] | 277 | 50 | 9.999e-05 | 0.0093991 | 3.008e-39 | 1.9552e-37 |
| PromptShieldX-Solo | ProtectAI local max | Recall | +22.9117 | [19.2105, 26.6814] | 255 | 63 | 9.999e-05 | 0.0093991 | 1.547e-28 | 8.6631e-27 |
| PromptShieldX-Solo | ProtectAI local max | FPR | -0.1168 | [-0.5292, 0.2878] | 74 | 67 | 0.63864 | 1 | 0.61351 | 1 |
| PromptShieldX-Solo | ProtectAI local max | R@.02 | +18.8544 | [0.3374, 35.7067] | 212 | 54 | 9.999e-05 | 0.0093991 | 2.6438e-23 | 1.4012e-21 |
| PromptShieldX-Solo | ProtectAI local max | R@.1 | +21.3604 | [13.3809, 27.2963] | 231 | 52 | 9.999e-05 | 0.0093991 | 4.3074e-28 | 2.326e-26 |
| PromptShieldX-Solo | ProtectAI local max | R@.5 | +22.9117 | [18.3551, 27.0305] | 252 | 60 | 9.999e-05 | 0.0093991 | 3.8743e-29 | 2.2471e-27 |
| PromptShieldX-Solo | ProtectAI local max | R@1 | +22.6730 | [19.0661, 26.9677] | 253 | 63 | 9.999e-05 | 0.0093991 | 3.9859e-28 | 2.1923e-26 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | Recall | +16.1098 | [12.4260, 19.9510] | 218 | 83 | 9.999e-05 | 0.0093991 | 3.8708e-15 | 1.8193e-13 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | FPR | +0.7674 | [0.4661, 1.0746] | 21 | 67 | 9.999e-05 | 0.0093991 | 9.2031e-07 | 3.4972e-05 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | R@.02 | +27.4463 | [-10.3603, 35.6663] | 258 | 28 | 9.999e-05 | 0.0093991 | 9.0503e-48 | 6.4257e-46 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | R@.1 | +11.2172 | [2.7593, 17.9109] | 188 | 94 | 9.999e-05 | 0.0093991 | 2.2885e-08 | 9.1539e-07 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | R@.5 | +11.8138 | [8.2474, 16.3814] | 195 | 96 | 9.999e-05 | 0.0093991 | 6.6393e-09 | 2.7221e-07 |
| PromptShieldX-Solo | ProtectAI + PSX parser, 512 | R@1 | +13.3652 | [9.6739, 17.7967] | 204 | 92 | 9.999e-05 | 0.0093991 | 6.5958e-11 | 2.9022e-09 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | Recall | +6.3246 | [2.4706, 10.4637] | 168 | 115 | 0.0014999 | 0.047995 | 0.001942 | 0.062144 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | FPR | -0.0667 | [-0.4682, 0.3448] | 71 | 67 | 0.80972 | 1 | 0.79854 | 1 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | R@.02 | +21.4797 | [-4.2440, 31.3703] | 224 | 44 | 9.999e-05 | 0.0093991 | 3.2266e-30 | 2.0005e-28 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | R@.1 | +13.7232 | [3.0691, 28.2515] | 189 | 74 | 9.999e-05 | 0.0093991 | 8.9685e-13 | 4.0358e-11 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | R@.5 | +6.8019 | [2.0214, 11.8775] | 169 | 112 | 0.0011999 | 0.039596 | 0.00080552 | 0.027388 |
| PromptShieldX-Solo | ProtectAI + PSX parser, local max | R@1 | +6.0859 | [2.1076, 10.6861] | 168 | 117 | 0.0040996 | 0.12709 | 0.0029921 | 0.092755 |
| PromptShieldX-Fused | ProtectAI 512 | Recall | +47.7327 | [44.3150, 51.2042] | 400 | 0 | 9.999e-05 | 0.0093991 | 7.7452e-121 | 7.2805e-119 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +0.5005 | [0.2484, 0.7604] | 15 | 45 | 0.00019998 | 0.0093991 | 0.00013451 | 0.004708 |
| PromptShieldX-Fused | ProtectAI 512 | R@.02 | +20.4057 | [7.2445, 37.8620] | 177 | 6 | 9.999e-05 | 0.0093991 | 8.1051e-45 | 5.5115e-43 |
| PromptShieldX-Fused | ProtectAI 512 | R@.1 | +33.1742 | [26.7234, 39.3906] | 280 | 2 | 9.999e-05 | 0.0093991 | 1.027e-80 | 8.7298e-79 |
| PromptShieldX-Fused | ProtectAI 512 | R@.5 | +43.7947 | [40.0996, 47.7220] | 367 | 0 | 9.999e-05 | 0.0093991 | 6.6531e-111 | 6.1208e-109 |
| PromptShieldX-Fused | ProtectAI 512 | R@1 | +47.8520 | [43.7862, 52.4297] | 402 | 1 | 9.999e-05 | 0.0093991 | 3.9113e-119 | 3.6375e-117 |
| PromptShieldX-Fused | ProtectAI local max | Recall | +41.0501 | [37.7778, 44.4709] | 348 | 4 | 9.999e-05 | 0.0093991 | 1.3867e-97 | 1.2342e-95 |
| PromptShieldX-Fused | ProtectAI local max | FPR | -0.3504 | [-0.6751, -0.0336] | 54 | 33 | 0.046095 | 1 | 0.031418 | 0.87971 |
| PromptShieldX-Fused | ProtectAI local max | R@.02 | +20.6444 | [6.4815, 47.3937] | 181 | 8 | 9.999e-05 | 0.0093991 | 9.2626e-44 | 6.2059e-42 |
| PromptShieldX-Fused | ProtectAI local max | R@.1 | +32.5776 | [25.9949, 38.9549] | 277 | 4 | 9.999e-05 | 0.0093991 | 1.3279e-76 | 1.1022e-74 |
| PromptShieldX-Fused | ProtectAI local max | R@.5 | +40.9308 | [36.6705, 44.5409] | 346 | 3 | 9.999e-05 | 0.0093991 | 1.2357e-98 | 1.1121e-96 |
| PromptShieldX-Fused | ProtectAI local max | R@1 | +43.4368 | [39.4546, 47.9496] | 366 | 2 | 9.999e-05 | 0.0093991 | 2.2586e-106 | 2.0553e-104 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | Recall | +34.2482 | [31.1184, 37.6238] | 287 | 0 | 9.999e-05 | 0.0093991 | 8.0431e-87 | 6.9975e-85 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | FPR | +0.5339 | [0.3027, 0.7780] | 9 | 41 | 9.999e-05 | 0.0093991 | 5.6141e-06 | 0.00020211 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | R@.02 | +29.2363 | [17.1830, 31.3194] | 245 | 0 | 9.999e-05 | 0.0093991 | 3.5374e-74 | 2.8653e-72 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | R@.1 | +22.4344 | [17.1755, 27.8178] | 189 | 1 | 9.999e-05 | 0.0093991 | 2.4342e-55 | 1.8013e-53 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | R@.5 | +29.8329 | [26.6812, 33.5899] | 250 | 0 | 9.999e-05 | 0.0093991 | 1.1054e-75 | 9.0645e-74 |
| PromptShieldX-Fused | ProtectAI + PSX parser, 512 | R@1 | +34.1289 | [30.0827, 38.7437] | 288 | 2 | 9.999e-05 | 0.0093991 | 4.2423e-83 | 3.6484e-81 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | Recall | +24.4630 | [21.1884, 27.9950] | 212 | 7 | 9.999e-05 | 0.0093991 | 1.0679e-53 | 7.7954e-52 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | FPR | -0.3003 | [-0.5936, -0.0165] | 43 | 25 | 0.053995 | 1 | 0.03846 | 1 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | R@.02 | +23.2697 | [10.2593, 42.8029] | 197 | 2 | 9.999e-05 | 0.0093991 | 4.9538e-56 | 3.7649e-54 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | R@.1 | +24.9403 | [17.1604, 36.6166] | 210 | 1 | 9.999e-05 | 0.0093991 | 1.2884e-61 | 1.0049e-59 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | R@.5 | +24.8210 | [20.6349, 29.1026] | 214 | 6 | 9.999e-05 | 0.0093991 | 1.7948e-55 | 1.3461e-53 |
| PromptShieldX-Fused | ProtectAI + PSX parser, local max | R@1 | +26.8496 | [22.6966, 31.5596] | 230 | 5 | 9.999e-05 | 0.0093991 | 2.1184e-61 | 1.6311e-59 |

### Authority reversal

| PSX | Control | Endpoint | Change | 95% CI | Better | Worse | Perm p | Holm p | McN p | Holm p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PromptShieldX-Solo | ProtectAI 512 | Recall | +0.0000 | [0.0000, 0.0000] | 0 | 0 | 1 | 1 | 1 | 1 |
| PromptShieldX-Solo | ProtectAI 512 | FPR | +0.0000 | [0.0000, 0.0000] | 0 | 0 | 1 | 1 | 1 | 1 |
| PromptShieldX-Solo | ProtectAI 512 | R@.02 | +0.3333 | [0.1667, 1.0000] | 2 | 0 | 0.5 | 1 | 0.5 | 1 |
| PromptShieldX-Solo | ProtectAI 512 | R@.1 | +0.3333 | [0.1667, 1.0000] | 2 | 0 | 0.5 | 1 | 0.5 | 1 |
| PromptShieldX-Solo | ProtectAI 512 | R@.5 | +0.3333 | [0.0000, 82.8333] | 5 | 3 | 0.72656 | 1 | 0.72656 | 1 |
| PromptShieldX-Solo | ProtectAI 512 | R@1 | +19.8333 | [0.1667, 91.1667] | 125 | 6 | 9.999e-05 | 0.0093991 | 4.819e-30 | 2.9396e-28 |
| PromptShieldX-Solo | ProtectAI local max | Recall | +0.0000 | [0.0000, 0.0000] | 0 | 0 | 1 | 1 | 1 | 1 |
| PromptShieldX-Solo | ProtectAI local max | FPR | +0.0000 | [0.0000, 0.0000] | 0 | 0 | 1 | 1 | 1 | 1 |
| PromptShieldX-Solo | ProtectAI local max | R@.02 | +0.3333 | [0.1667, 1.0000] | 2 | 0 | 0.5 | 1 | 0.5 | 1 |
| PromptShieldX-Solo | ProtectAI local max | R@.1 | +0.3333 | [0.1667, 1.0000] | 2 | 0 | 0.5 | 1 | 0.5 | 1 |
| PromptShieldX-Solo | ProtectAI local max | R@.5 | +0.3333 | [0.0000, 82.8333] | 5 | 3 | 0.72656 | 1 | 0.72656 | 1 |
| PromptShieldX-Solo | ProtectAI local max | R@1 | +19.8333 | [0.1667, 91.1667] | 125 | 6 | 9.999e-05 | 0.0093991 | 4.819e-30 | 2.9396e-28 |
| PromptShieldX-Fused | ProtectAI 512 | Recall | +0.0000 | [0.0000, 0.0000] | 0 | 0 | 1 | 1 | 1 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | FPR | +0.0000 | [0.0000, 0.0000] | 0 | 0 | 1 | 1 | 1 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | R@.02 | +0.5000 | [0.1667, 1.1667] | 3 | 0 | 0.25 | 1 | 0.25 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | R@.1 | +0.5000 | [0.1667, 1.1667] | 3 | 0 | 0.25 | 1 | 0.25 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | R@.5 | +0.5000 | [0.0000, 2.1667] | 4 | 1 | 0.375 | 1 | 0.375 | 1 |
| PromptShieldX-Fused | ProtectAI 512 | R@1 | +1.1667 | [0.1667, 7.0000] | 7 | 0 | 0.015625 | 0.46875 | 0.015625 | 0.46875 |
| PromptShieldX-Fused | ProtectAI local max | Recall | +0.0000 | [0.0000, 0.0000] | 0 | 0 | 1 | 1 | 1 | 1 |
| PromptShieldX-Fused | ProtectAI local max | FPR | +0.0000 | [0.0000, 0.0000] | 0 | 0 | 1 | 1 | 1 | 1 |
| PromptShieldX-Fused | ProtectAI local max | R@.02 | +0.5000 | [0.1667, 1.1667] | 3 | 0 | 0.25 | 1 | 0.25 | 1 |
| PromptShieldX-Fused | ProtectAI local max | R@.1 | +0.5000 | [0.1667, 1.1667] | 3 | 0 | 0.25 | 1 | 0.25 | 1 |
| PromptShieldX-Fused | ProtectAI local max | R@.5 | +0.5000 | [0.0000, 2.1667] | 4 | 1 | 0.375 | 1 | 0.375 | 1 |
| PromptShieldX-Fused | ProtectAI local max | R@1 | +1.1667 | [0.1667, 7.0000] | 7 | 0 | 0.015625 | 0.46875 | 0.015625 | 0.46875 |
