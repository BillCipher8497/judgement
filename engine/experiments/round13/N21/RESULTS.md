# N21 — exact marginal-calibration radii for one-step decisions

**Separate Codex arithmetic and frozen-model checks passed; new results pending external review.**

The 224 fixed decision-relevant contexts split into 77 with strict pointwise dominance (no belief can even tie the true-optimal action), 138 with a positive finite marginal-error radius to a tie or worse preference, and 9 with radius zero. These are complete counts for this known diagnostic subset, not a prevalence estimate.

Only 15 contexts contain any structural world where the true-inferior action scores more. Thus only those contexts admit a strictly wrong preference under ANY belief, even when marginals are unconstrained. The remaining contexts have pointwise weak or strict dominance. This is an additional limit on the statistical and scientific power of the one-step benchmark, not a neural improvement.

| condition | fixed keys / exact reach | infinite radius | zero radius | positive finite | any strict reversal possible | minimum positive radius among strict-reversal cases | median finite radius |
|---|---:|---:|---:|---:|---:|---|---|
| S2R4n2_t0 | 54 / 231 | 33 | 1 | 20 | 0 | none | 1 |
| S2R4n2_t-1 | 57 / 317 | 16 | 6 | 35 | 4 | 5/22 | 13/18 |
| S3R4n3_t0 | 53 / 235 | 15 | 1 | 37 | 7 | 1/20 | 1/2 |
| S3R4n3_t-1 | 60 / 205 | 13 | 1 | 46 | 4 | 1/4 | 1/2 |

The primary is the minimum positive finite radius in the strict-reversal category, not the minimum across zero-radius ties. The unit is maximum absolute holder-probability error, not score or KL. Infinite means impossibility of a tie by pointwise dominance; it does not mean an LP ran out of range. No sampling interval applies to these exact finite-support bounds.

## Interpretation and exact certificates

A belief with maximum holder-marginal error strictly below the exact radius must strictly prefer the true-optimal action. At the radius a tie may occur; exceeding it does NOT imply an error. When every world weakly favors the true action, strict reversal is impossible even outside the radius, though a tie may occur. When some world favors the other action, the boundary is the infimum distance to a strict reversal, not necessarily a strict-reversal attainment.

All 147 finite LPs have exact nonnegative primal witnesses, every dual inequality, and zero primal-dual gaps. The other 77 cases have exact integer pointwise dominance certificates. An independently written reader reconstructs the positive/negative marginal errors, normalization, action constraint, dual bounds and all aggregate fractions from the raw action and owner arrays. The nine zero radii match the nine weak N19 cases. New derivation and implementation remain pending external audit; standard duality is not claimed novel.

## Frozen-model screen

All 240 old N9 recipes and all 13,440 decisions on the same 224 contexts were checked without refitting. The screen uses exact radii and floating learned-Q marginals with a fixed1e-10 buffer; it additionally excludes the frozen decoder's numerical tie region. These floating exp/log calculations are not interval-certified. Every screen-positive decision has zero saved integer regret. Failing the screen is only failure of a sufficient condition, not a prediction of a wrong action.

| fixed cell | joint-minus-marginal screen coverage [95% CI] |
|---|---|
| S2R4n2_t0/summary_linear/20 | 0.00000000 [0.00000000, 0.00000000], n=5 paired optimizer seeds |
| S2R4n2_t0/summary_linear/80 | 0.00000000 [0.00000000, 0.00000000], n=5 paired optimizer seeds |
| S2R4n2_t0/summary_mlp/20 | 0.00000000 [-0.01625906, 0.01625906], n=5 paired optimizer seeds |
| S2R4n2_t0/summary_mlp/80 | 0.00000000 [0.00000000, 0.00000000], n=5 paired optimizer seeds |
| S2R4n2_t0/rich_mlp/20 | 0.01481481 [0.00453168, 0.02509794], n=5 paired optimizer seeds |
| S2R4n2_t0/rich_mlp/80 | -0.01481481 [-0.05594733, 0.02631771], n=5 paired optimizer seeds |
| S2R4n2_t-1/summary_linear/20 | 0.00000000 [0.00000000, 0.00000000], n=5 paired optimizer seeds |
| S2R4n2_t-1/summary_linear/80 | 0.01754386 [0.01754386, 0.01754386], n=5 paired optimizer seeds |
| S2R4n2_t-1/summary_mlp/20 | 0.01403509 [0.00429318, 0.02377700], n=5 paired optimizer seeds |
| S2R4n2_t-1/summary_mlp/80 | 0.00350877 [-0.00623314, 0.01325068], n=5 paired optimizer seeds |
| S2R4n2_t-1/rich_mlp/20 | 0.00350877 [-0.00623314, 0.01325068], n=5 paired optimizer seeds |
| S2R4n2_t-1/rich_mlp/80 | 0.04912281 [0.01015516, 0.08809046], n=5 paired optimizer seeds |
| S3R4n3_t0/summary_linear/20 | 0.00000000 [0.00000000, 0.00000000], n=5 paired optimizer seeds |
| S3R4n3_t0/summary_linear/80 | 0.00000000 [0.00000000, 0.00000000], n=5 paired optimizer seeds |
| S3R4n3_t0/summary_mlp/20 | 0.03018868 [0.01735684, 0.04302052], n=5 paired optimizer seeds |
| S3R4n3_t0/summary_mlp/80 | 0.02641509 [-0.00029651, 0.05312669], n=5 paired optimizer seeds |
| S3R4n3_t0/rich_mlp/20 | 0.06037736 [0.04077640, 0.07997831], n=5 paired optimizer seeds |
| S3R4n3_t0/rich_mlp/80 | -0.01132075 [-0.05387914, 0.03123764], n=5 paired optimizer seeds |
| S3R4n3_t-1/summary_linear/20 | 0.01666667 [0.01666667, 0.01666667], n=5 paired optimizer seeds |
| S3R4n3_t-1/summary_linear/80 | 0.00000000 [0.00000000, 0.00000000], n=5 paired optimizer seeds |
| S3R4n3_t-1/summary_mlp/20 | 0.01666667 [-0.00402773, 0.03736107], n=5 paired optimizer seeds |
| S3R4n3_t-1/summary_mlp/80 | 0.01000000 [-0.04961999, 0.06961999], n=5 paired optimizer seeds |
| S3R4n3_t-1/rich_mlp/20 | 0.00666667 [-0.01692858, 0.03026191], n=5 paired optimizer seeds |
| S3R4n3_t-1/rich_mlp/80 | -0.00666667 [-0.04129502, 0.02796169], n=5 paired optimizer seeds |

These t95% df4 intervals cover optimizer variation ONLY on previously inspected hand groups and fixed keys. They are secondary, unadjusted diagnostics, not new chance/hand replication or a policy performance gain. Exact per-key radii and deficit fractions are separate from these intervals. All model/cell outcomes are retained.

## Complete per-key results

| condition / key | exact reach | pointwise minimum advantage | exact radius | strict reversal available |
|---|---:|---:|---|---|
| S2R4n2_t0/19 | 66 | 0 | 1/22 | False |
| S2R4n2_t0/21 | 12 | 0 | 1/4 | False |
| S2R4n2_t0/2283 | 6 | 0 | 1 | False |
| S2R4n2_t0/2301 | 21 | 0 | 1 | False |
| S2R4n2_t0/2304 | 8 | 0 | 1/8 | False |
| S2R4n2_t0/2305 | 15 | 0 | 0 | False |
| S2R4n2_t0/2307 | 2 | 0 | 1/4 | False |
| S2R4n2_t0/2308 | 4 | 0 | 1/4 | False |
| S2R4n2_t0/4916 | 1 | 11 | infinite | False |
| S2R4n2_t0/4917 | 2 | 11 | infinite | False |
| S2R4n2_t0/4924 | 2 | 0 | 1 | False |
| S2R4n2_t0/4925 | 3 | 0 | 1 | False |
| S2R4n2_t0/4967 | 2 | 0 | 1 | False |
| S2R4n2_t0/4968 | 4 | 0 | 1 | False |
| S2R4n2_t0/4969 | 6 | 0 | 1 | False |
| S2R4n2_t0/4971 | 2 | 0 | 1/2 | False |
| S2R4n2_t0/4972 | 2 | 0 | 1 | False |
| S2R4n2_t0/4973 | 2 | 0 | 1 | False |
| S2R4n2_t0/4974 | 4 | 0 | 1/2 | False |
| S2R4n2_t0/4975 | 4 | 0 | 1/2 | False |
| S2R4n2_t0/4976 | 5 | 0 | 2/5 | False |
| S2R4n2_t0/4978 | 3 | 12 | infinite | False |
| S2R4n2_t0/4980 | 1 | 0 | 1 | False |
| S2R4n2_t0/4982 | 2 | 0 | 1 | False |
| S2R4n2_t0/8045 | 1 | 11 | infinite | False |
| S2R4n2_t0/8062 | 1 | 11 | infinite | False |
| S2R4n2_t0/8064 | 1 | 11 | infinite | False |
| S2R4n2_t0/8073 | 2 | 11 | infinite | False |
| S2R4n2_t0/8074 | 1 | 11 | infinite | False |
| S2R4n2_t0/8075 | 2 | 11 | infinite | False |
| S2R4n2_t0/8124 | 1 | 11 | infinite | False |
| S2R4n2_t0/8125 | 2 | 11 | infinite | False |
| S2R4n2_t0/8126 | 6 | 11 | infinite | False |
| S2R4n2_t0/8127 | 1 | 11 | infinite | False |
| S2R4n2_t0/8128 | 2 | 11 | infinite | False |
| S2R4n2_t0/8131 | 4 | 11 | infinite | False |
| S2R4n2_t0/8133 | 2 | 11 | infinite | False |
| S2R4n2_t0/8134 | 4 | 11 | infinite | False |
| S2R4n2_t0/8136 | 1 | 11 | infinite | False |
| S2R4n2_t0/8138 | 1 | 11 | infinite | False |
| S2R4n2_t0/8139 | 1 | 11 | infinite | False |
| S2R4n2_t0/8141 | 1 | 11 | infinite | False |
| S2R4n2_t0/8143 | 2 | 11 | infinite | False |
| S2R4n2_t0/8144 | 2 | 11 | infinite | False |
| S2R4n2_t0/8146 | 2 | 11 | infinite | False |
| S2R4n2_t0/8147 | 2 | 11 | infinite | False |
| S2R4n2_t0/8148 | 1 | 12 | infinite | False |
| S2R4n2_t0/8149 | 2 | 12 | infinite | False |
| S2R4n2_t0/8150 | 1 | 12 | infinite | False |
| S2R4n2_t0/8153 | 1 | 12 | infinite | False |
| S2R4n2_t0/8157 | 1 | 12 | infinite | False |
| S2R4n2_t0/8158 | 2 | 12 | infinite | False |
| S2R4n2_t0/8162 | 1 | 12 | infinite | False |
| S2R4n2_t0/8163 | 1 | 12 | infinite | False |
| S2R4n2_t-1/11 | 11 | -10 | 5/22 | True |
| S2R4n2_t-1/15 | 1 | -10 | 1/2 | True |
| S2R4n2_t-1/16 | 11 | -10 | 5/22 | True |
| S2R4n2_t-1/29 | 54 | 0 | 0 | False |
| S2R4n2_t-1/107 | 42 | 0 | 0 | False |
| S2R4n2_t-1/158 | 6 | 0 | 0 | False |
| S2R4n2_t-1/161 | 14 | -10 | 0 | True |
| S2R4n2_t-1/199 | 12 | 0 | 0 | False |
| S2R4n2_t-1/202 | 12 | 0 | 1/4 | False |
| S2R4n2_t-1/203 | 12 | 0 | 0 | False |
| S2R4n2_t-1/2276 | 11 | 0 | 5/11 | False |
| S2R4n2_t-1/2281 | 1 | 0 | 1 | False |
| S2R4n2_t-1/2313 | 9 | 0 | 1 | False |
| S2R4n2_t-1/2314 | 18 | 0 | 13/18 | False |
| S2R4n2_t-1/2317 | 3 | 0 | 1 | False |
| S2R4n2_t-1/2688 | 2 | 0 | 1 | False |
| S2R4n2_t-1/2777 | 6 | 0 | 1/3 | False |
| S2R4n2_t-1/2784 | 3 | 0 | 1/3 | False |
| S2R4n2_t-1/5114 | 4 | 0 | 1/2 | False |
| S2R4n2_t-1/5115 | 2 | 0 | 1 | False |
| S2R4n2_t-1/5182 | 4 | 12 | infinite | False |
| S2R4n2_t-1/5183 | 2 | 0 | 1 | False |
| S2R4n2_t-1/5184 | 3 | 0 | 1 | False |
| S2R4n2_t-1/5186 | 2 | 0 | 1/2 | False |
| S2R4n2_t-1/5187 | 4 | 0 | 1/2 | False |
| S2R4n2_t-1/5188 | 6 | 0 | 2/3 | False |
| S2R4n2_t-1/5194 | 2 | 12 | infinite | False |
| S2R4n2_t-1/5196 | 3 | 12 | infinite | False |
| S2R4n2_t-1/5197 | 3 | 0 | 2/3 | False |
| S2R4n2_t-1/5940 | 1 | 0 | 1 | False |
| S2R4n2_t-1/5941 | 1 | 0 | 1 | False |
| S2R4n2_t-1/5949 | 1 | 0 | 1 | False |
| S2R4n2_t-1/6134 | 4 | 0 | 1 | False |
| S2R4n2_t-1/6149 | 3 | 0 | 2/3 | False |
| S2R4n2_t-1/6159 | 4 | 0 | 1/2 | False |
| S2R4n2_t-1/8669 | 1 | 11 | infinite | False |
| S2R4n2_t-1/8671 | 1 | 11 | infinite | False |
| S2R4n2_t-1/8672 | 1 | 11 | infinite | False |
| S2R4n2_t-1/8673 | 1 | 11 | infinite | False |
| S2R4n2_t-1/8770 | 1 | 0 | 1 | False |
| S2R4n2_t-1/8772 | 1 | 0 | 1 | False |
| S2R4n2_t-1/8774 | 2 | 12 | infinite | False |
| S2R4n2_t-1/8775 | 2 | 12 | infinite | False |
| S2R4n2_t-1/8776 | 1 | 12 | infinite | False |
| S2R4n2_t-1/8785 | 1 | 12 | infinite | False |
| S2R4n2_t-1/8787 | 2 | 12 | infinite | False |
| S2R4n2_t-1/9826 | 1 | 11 | infinite | False |
| S2R4n2_t-1/9835 | 1 | 10 | infinite | False |
| S2R4n2_t-1/9843 | 1 | 10 | infinite | False |
| S2R4n2_t-1/10128 | 2 | 0 | 1 | False |
| S2R4n2_t-1/10129 | 2 | 0 | 1 | False |
| S2R4n2_t-1/10130 | 4 | 0 | 1 | False |
| S2R4n2_t-1/10132 | 2 | 10 | infinite | False |
| S2R4n2_t-1/10142 | 3 | 0 | 1 | False |
| S2R4n2_t-1/10143 | 2 | 0 | 1 | False |
| S2R4n2_t-1/10157 | 4 | 0 | 1 | False |
| S2R4n2_t-1/10159 | 4 | 0 | 1 | False |
| S3R4n3_t0/6276 | 2 | 0 | 1 | False |
| S3R4n3_t0/7146 | 1 | -12 | 1/2 | True |
| S3R4n3_t0/16268 | 3 | -11 | 1/6 | True |
| S3R4n3_t0/23082 | 5 | 0 | 1 | False |
| S3R4n3_t0/25471 | 1 | 0 | 1 | False |
| S3R4n3_t0/26655 | 9 | 0 | 2/9 | False |
| S3R4n3_t0/31706 | 2 | 0 | 1/2 | False |
| S3R4n3_t0/60696 | 5 | 0 | 2/5 | False |
| S3R4n3_t0/136626 | 1 | 0 | 1 | False |
| S3R4n3_t0/144000 | 2 | 0 | 1/2 | False |
| S3R4n3_t0/145445 | 1 | 10 | infinite | False |
| S3R4n3_t0/153715 | 2 | 10 | infinite | False |
| S3R4n3_t0/532583 | 7 | 0 | 5/21 | False |
| S3R4n3_t0/534714 | 9 | 11 | infinite | False |
| S3R4n3_t0/547413 | 2 | -10 | 1/2 | True |
| S3R4n3_t0/571610 | 1 | 10 | infinite | False |
| S3R4n3_t0/615270 | 4 | 0 | 1/4 | False |
| S3R4n3_t0/624895 | 1 | 10 | infinite | False |
| S3R4n3_t0/625120 | 1 | 10 | infinite | False |
| S3R4n3_t0/655270 | 2 | 0 | 1/2 | False |
| S3R4n3_t0/670858 | 1 | 10 | infinite | False |
| S3R4n3_t0/670955 | 1 | 10 | infinite | False |
| S3R4n3_t0/671509 | 6 | 0 | 1/3 | False |
| S3R4n3_t0/675327 | 4 | 11 | infinite | False |
| S3R4n3_t0/1075647 | 9 | 0 | 2/3 | False |
| S3R4n3_t0/1075711 | 2 | 0 | 1 | False |
| S3R4n3_t0/1100943 | 30 | -11 | 1/20 | True |
| S3R4n3_t0/1101428 | 12 | 0 | 1/2 | False |
| S3R4n3_t0/1108846 | 2 | 10 | infinite | False |
| S3R4n3_t0/1139289 | 2 | 0 | 1/2 | False |
| S3R4n3_t0/1143526 | 2 | 0 | 1 | False |
| S3R4n3_t0/1146739 | 3 | -11 | 1/3 | True |
| S3R4n3_t0/1153780 | 1 | -11 | 1/2 | True |
| S3R4n3_t0/1158842 | 5 | 0 | 3/5 | False |
| S3R4n3_t0/1169990 | 2 | 10 | infinite | False |
| S3R4n3_t0/1211390 | 1 | 10 | infinite | False |
| S3R4n3_t0/1222118 | 1 | 0 | 1 | False |
| S3R4n3_t0/1223978 | 1 | 11 | infinite | False |
| S3R4n3_t0/1224910 | 2 | 0 | 1 | False |
| S3R4n3_t0/1662428 | 30 | 0 | 1/10 | False |
| S3R4n3_t0/1663741 | 12 | 0 | 1/4 | False |
| S3R4n3_t0/1667358 | 1 | 0 | 1 | False |
| S3R4n3_t0/1667487 | 12 | 0 | 0 | False |
| S3R4n3_t0/1668574 | 6 | 0 | 1 | False |
| S3R4n3_t0/1670748 | 6 | 0 | 1 | False |
| S3R4n3_t0/1691953 | 6 | -11 | 1/9 | True |
| S3R4n3_t0/1699311 | 4 | 0 | 1/2 | False |
| S3R4n3_t0/1699429 | 1 | 0 | 1 | False |
| S3R4n3_t0/1700855 | 1 | 10 | infinite | False |
| S3R4n3_t0/1703133 | 2 | 0 | 1/2 | False |
| S3R4n3_t0/1739652 | 4 | 0 | 1/2 | False |
| S3R4n3_t0/1753577 | 1 | 10 | infinite | False |
| S3R4n3_t0/1804899 | 1 | 0 | 1 | False |
| S3R4n3_t-1/5223 | 3 | 11 | infinite | False |
| S3R4n3_t-1/6654 | 1 | 0 | 1/2 | False |
| S3R4n3_t-1/11446 | 6 | 0 | 1/3 | False |
| S3R4n3_t-1/12208 | 6 | 11 | infinite | False |
| S3R4n3_t-1/12425 | 6 | 11 | infinite | False |
| S3R4n3_t-1/14829 | 15 | 12 | infinite | False |
| S3R4n3_t-1/17384 | 11 | 0 | 1 | False |
| S3R4n3_t-1/34511 | 3 | 0 | 1/2 | False |
| S3R4n3_t-1/41065 | 2 | 0 | 1/4 | False |
| S3R4n3_t-1/47147 | 13 | 11 | infinite | False |
| S3R4n3_t-1/50218 | 6 | 0 | 1 | False |
| S3R4n3_t-1/497131 | 4 | 0 | 1 | False |
| S3R4n3_t-1/498143 | 3 | 11 | infinite | False |
| S3R4n3_t-1/498166 | 1 | 11 | infinite | False |
| S3R4n3_t-1/504450 | 1 | 0 | 1/3 | False |
| S3R4n3_t-1/509332 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/509483 | 3 | 0 | 1 | False |
| S3R4n3_t-1/515147 | 2 | 0 | 1 | False |
| S3R4n3_t-1/515387 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/534209 | 1 | 10 | infinite | False |
| S3R4n3_t-1/571742 | 3 | -11 | 1/3 | True |
| S3R4n3_t-1/576894 | 6 | 0 | 1 | False |
| S3R4n3_t-1/577127 | 3 | 0 | 1/3 | False |
| S3R4n3_t-1/592690 | 3 | 0 | 1/9 | False |
| S3R4n3_t-1/598540 | 4 | 0 | 1/2 | False |
| S3R4n3_t-1/623829 | 1 | 0 | 1 | False |
| S3R4n3_t-1/627580 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/1044320 | 5 | 11 | infinite | False |
| S3R4n3_t-1/1068474 | 12 | 0 | 0 | False |
| S3R4n3_t-1/1071673 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/1078482 | 6 | 0 | 1/3 | False |
| S3R4n3_t-1/1080174 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/1080212 | 2 | 0 | 1 | False |
| S3R4n3_t-1/1088182 | 3 | -11 | 1/3 | True |
| S3R4n3_t-1/1109559 | 1 | 0 | 1 | False |
| S3R4n3_t-1/1109632 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/1156374 | 1 | 0 | 1/2 | False |
| S3R4n3_t-1/1165825 | 1 | 0 | 1 | False |
| S3R4n3_t-1/1180663 | 3 | -11 | 1/3 | True |
| S3R4n3_t-1/1195263 | 1 | 0 | 1/2 | False |
| S3R4n3_t-1/1199257 | 2 | 0 | 1 | False |
| S3R4n3_t-1/1202566 | 2 | -11 | 1/4 | True |
| S3R4n3_t-1/1208788 | 1 | 10 | infinite | False |
| S3R4n3_t-1/1210918 | 1 | 0 | 1 | False |
| S3R4n3_t-1/1669026 | 12 | 0 | 1/6 | False |
| S3R4n3_t-1/1671028 | 2 | 0 | 1/4 | False |
| S3R4n3_t-1/1694313 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/1695389 | 1 | 0 | 1/2 | False |
| S3R4n3_t-1/1717327 | 6 | 0 | 1/3 | False |
| S3R4n3_t-1/1718552 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/1722861 | 1 | 0 | 1 | False |
| S3R4n3_t-1/1723158 | 6 | 0 | 1/3 | False |
| S3R4n3_t-1/1727823 | 1 | 0 | 1 | False |
| S3R4n3_t-1/1733267 | 1 | 11 | infinite | False |
| S3R4n3_t-1/1774468 | 1 | 0 | 1 | False |
| S3R4n3_t-1/1839577 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/1850160 | 4 | 10 | infinite | False |
| S3R4n3_t-1/1853328 | 2 | 0 | 1/2 | False |
| S3R4n3_t-1/1877126 | 1 | 10 | infinite | False |
| S3R4n3_t-1/1886623 | 1 | 0 | 1 | False |

Files: PROTOCOL.md, BOUND_PENDING_EXTERNAL.md, run.py, radius_system.py, verify.py, screen.py, verify_screen.py, self_check.py, all per-key primal/dual/attaining-belief records and model-screen records. Source/input hashes were bound before calculation. Exact commands, UTC stops and per-key checkpoints are in append-only STATUS.txt and launch receipts. No new seeds, chance data, fits, games, old frozen source/data changes, commit or push.


## Claude external audit (2026-11-27)

PASS-with-changes. 77/9/138 and 15 strict-reversal keys reproduced with exact certificates. Key S2R4n2_t-1/161 has radius 0 AND admits strict reversal: '5/22' is the minimum over positive radii only. Screen: 10,006 screen-positive decisions none wrong; 76 wrong of 13,440, all screen-negative. Zero-width CIs come from five identical paired differences.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
