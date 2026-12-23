# Experimental results

**English** | [Tiếng Việt](vi/RESULTS.md)

## Criteo: fixed policies with contact costs

The initial study compared control-Logistic, T-Logistic, DR-Ridge, and S/T-CatBoost across three seeds, using 2,098,237 training rows and 838,977 validation rows. Model family and threshold were selected on validation; the [selection](../reports/criteo_cost_aware/SELECTION.json) was published before evaluating 3,142,412 feature-group-isolated confirmation rows.

At `c/m=0.001`, T-Logistic selected 157,570 contacts (5.01%) with net **+0.898/1,000** versus no contact and simultaneous 95% interval **[+0.649, +1.148]**. The separately threshold-optimized control-Logistic reference selected 314,442 contacts (10.01%), with net **+0.901/1,000**. The challenger-reference difference was **−0.003/1,000**, interval **[−0.129, +0.122]**. The recorded decision is **`NO_PROMOTION`**.

Nearly halving contacts with similar observed value is an operational trade-off, not evidence of noninferiority or statistical superiority. S/T-CatBoost did not satisfy the declared replacement criteria. See [all recipes, cost curves, and execution history](../reports/criteo_cost_aware/REPORT.md). The released data uses nonuniform privacy subsampling; causal interpretation is conditional on its benchmark assumptions.

![Two primary Criteo confirmation contrasts](../reports/criteo_cost_aware/primary_contrasts.png)

The [expanded study](../reports/criteo_expanded/REPORT.md) increased training to **5,257,767** rows and validation to **2,021,994**, adding deeper trees and R/X-learners. It reserved **3,557,419 fresh confirmation rows** from previously unused groups and quarantined the entire original confirmation cohort. Validation selected S-CatBoost depth 6/400; deeper models and R/X-learners could not replace it after confirmation was observed.

On the fresh cohort, S-CatBoost achieved net **+1.018/1,000** versus the reference's **+0.991/1,000**. The difference, **+0.027**, had simultaneous 95% interval **[−0.046, +0.100]** and did not meet replacement criteria. The decision remains **`NO_PROMOTION`**. Contrasts are within each cohort; absolute values across the two studies are not a learning curve. All nine recipes and 324 descriptive cost cells remain in the report.

## IBM: risk prediction

Results on the same frozen 1,409-row test set:

| Model | AP | ROC-AUC | Brier | Repeated-CV AP, mean ± SD |
|---|---:|---:|---:|---:|
| Prior baseline | 0.2654 | 0.5000 | 0.1950 | 0.2654 ± 0.0001 |
| Logistic L2 | 0.6396 | 0.8499 | 0.1345 | 0.6592 ± 0.0243 |
| HistGradientBoosting | 0.6646 | 0.8547 | 0.1328 | 0.6659 ± 0.0302 |
| CatBoost | 0.6766 | 0.8557 | 0.1315 | 0.6680 ± 0.0269 |

Source: [benchmark table](../reports/benchmark/benchmark_table.csv). Logistic is retained under the 0.010 development-AP replacement threshold. CatBoost's test score does not change the decision after test inspection.

In the top-10% diagnostic, 141 customers contain 101/374 churn labels: precision 71.63%, recall 27.01%, lift 2.70. The diagnostic uses `ceil`; the Planner enforces `floor`, yielding 140 contacts for 1,409 customers. See [budget metrics](../reports/benchmark/budget_metrics.csv). These metrics describe churn-label ranking in the sample.

![IBM benchmark calibration](../reports/benchmark/figures/calibration_curve.png)

## Orange: policy decision

The `risk_logistic` policy and 30% contact fraction were selected using development OOF predictions, then evaluated on holdout. DR uplift among selected customers was **+0.03331**, 95% CI **[−0.01507, +0.08269]**. Selected controls contained 15 churn events, below the support threshold of 20. The stored decision is **`no_launch`**.

The [assignment audit](../reports/v4/assignment_audit.json) reports OOF treatment AUC around 0.6355 and permutation p around 0.0099 under a pooled-IID null. Campaign identifiers are unavailable to reconstruct the design, so causal interpretations remain conditional. See the [decision](../reports/uplift/locked_policy_decision.json) and [data card](ORANGE_UPLIFT_DATA_CARD.md).

## Hillstrom and Lenta: learner comparison

Nested comparison selects among M03/M05/M07 on inner folds and compares the selection with M01 on outer folds excluded from fitting:

| Development branch | Recipe by outer fold | Mean difference, conversions/1,000 | Fold range |
|---|---|---:|---:|
| Hillstrom Mens | M07, M03, M05 | −1.373 | −2.743 to +0.379 |
| Hillstrom Womens | M03, M03, M03 | +0.681 | −0.155 to +1.103 |
| Lenta SMS, 60,000 rows | M07, M07, M03 | +1.389 | −0.195 to +2.969 |

Sources: [learner report](../reports/v4/learner_comparison/LEARNER_REPORT.md), [reproduction](../reports/v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md). Ranges are the minimum and maximum of three folds, not population confidence intervals. Lenta's propensity is assumed. Learner selection depends on policy value and campaign-specific stability; event counts alone do not explain branch differences.

## Cost and contact-rate sensitivity

The [sensitivity analysis](../reports/decision_sensitivity/REPORT.md) compares M01, M03, M05, random, and no-contact on the same Hillstrom development folds. It reports incremental conversions/1,000, DR versus IPW, break-even costs, and scenario values. The [protocol](DECISION_SENSITIVITY_PROTOCOL.md) defines the grid. This is exploratory analysis on previously used development data.

At a 20% contact cap, M01's estimated break-even ratios are `c/m=0.01084` for Mens and `0.00714` for Womens. If each contact costs 1% of a conversion's value (`c/m=0.01`), estimated net values are **+0.168** and **−0.571 conversion-equivalents/1,000 customers**, respectively. Both fold ranges cross zero. Positive incremental conversion does not necessarily cover contact costs; the same budget requires campaign-specific evaluation.

![Value across cost and contact-rate scenarios](../reports/decision_sensitivity/frontier.png)

## Temporal lab: policies after drift

At a 20% contact rate, each policy selects 1,836 customers:

| Policy | Simulator truth value | Contacts with negative CATE |
|---|---:|---:|
| Random | −7,624.00 | 62.96% |
| Risk-HGB | −2,813.34 | 40.47% |
| S-HGB | +1,133.39 | 25.76% |
| Oracle-value | +5,814.90 | 0.00% |
| No-contact | 0.00 | — |

Source: [test policy truth](../reports/temporal_lab/test_policy_truth.csv). Values use simulation units under a project-defined drift mechanism. This illustrates allocation errors under known truth; it does not measure business savings.

## Estimator checks

[R1 repair](../reports/v4/r1_repair_20261002/REPORT.md) uses 2,000 worlds per cell. Candidate coverage is 95.6% for `F2_fixed_rare`; the other five cells reach 68.3%–89.3%. The bounded reference covers 100% but has half-widths around 182–466 conversions/1,000. These findings explain why development tables do not establish independently confirmed policies.

[Fixed-rule validation](../reports/frozen_policy_validation/REPORT.md) evaluates a separate construction: Clopper–Pearson binomial intervals combined with Bonferroni, for frozen individual rules, IID customers, and constant-probability randomized assignment. All six designs × 2,000 worlds achieve 100% coverage, with Wilson lower bound 99.81%. In two rare-event, imbalanced designs, the normal reference achieves only 82.2% and 80.4%. The construction is conservative: mean widths range from 35.97 to 570.67 conversion-equivalents/1,000 in these designs. This does not change the historical R1 status or apply to batch top-k.
