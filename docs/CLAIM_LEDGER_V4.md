# Claim ledger

**English** | [Tiếng Việt](vi/CLAIM_LEDGER_V4.md)

`OBSERVED` denotes a computed result recorded in an artifact. `CONDITIONAL` denotes an estimate whose interpretation requires identification or economic assumptions. Each row links to its recorded run.

| Result | State | Source | Interpretation |
|---|---|---|---|
| IBM: 7,043 rows, 5,634 development / 1,409 test | OBSERVED | [Metadata](../artifacts/models/model_metadata.json) | Illustrative snapshot |
| Logistic test AP 0.6396; AUC 0.8499; Brier 0.1345 | OBSERVED | [Benchmark](../reports/benchmark/benchmark_table.csv) | Predictive performance on a fixed split |
| CatBoost improves repeated-CV AP over Logistic by 0.0088 | OBSERVED | [Benchmark](../reports/benchmark/benchmark_table.csv) | Below the 0.010 replacement threshold |
| Top-10% diagnostic: recall 27.01%, lift 2.70 | OBSERVED | [Budget metrics](../reports/benchmark/budget_metrics.csv) | Diagnostic uses ceil; deployment uses floor |
| Full IBM reproduction matches original metrics and predictions | OBSERVED | [Comparison](../reports/verification/FULL_BENCHMARK_COMPARISON.md) | Predictive benchmark reproduction |
| Orange: selected-group DR uplift +3.331 percentage points, CI [−1.507, +8.269] | CONDITIONAL | [Locked policy](../reports/uplift/locked_policy_decision.json) | Pooled propensity and identification require the assignment audit |
| Orange locked decision `no_launch` | OBSERVED | [Locked policy](../reports/uplift/locked_policy_decision.json) | CI crosses zero; 15 selected control churn events |
| Orange treatment AUC around 0.6355; pooled permutation p around 0.0099 | OBSERVED | [Assignment audit](../reports/v4/assignment_audit.json) | Pooled-IID diagnostic; campaign IDs unavailable |
| Nested learner versus M01: Mens −1.373; Womens +0.681 conversions/1,000 | CONDITIONAL | [Learner comparison](../reports/v4/learner_comparison/LEARNER_REPORT.md) | Development, three outer folds |
| Lenta selected recipe +1.389 conversions/1,000 versus M01 | CONDITIONAL | [Learner comparison](../reports/v4/learner_comparison/LEARNER_REPORT.md) | 60,000 rows, assumed e=0.75 |
| Nested learner reproduction matches scientific result fields | OBSERVED | [Reproduction](../reports/v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md) | Reproduction adds no independent dataset |
| Temporal lab at 20%: risk-HGB −2,813; S-HGB +1,133; oracle-value +5,815 | OBSERVED | [Policy truth](../reports/temporal_lab/test_policy_truth.csv) | Simulation units under known truth |
| R1 candidate fails coverage criteria in 5/6 cells | OBSERVED | [R1 report](../reports/v4/r1_repair_20261002/REPORT.md) | 2,000 worlds per cell |
| Planner value depends on input save rate, margin, and costs | CONDITIONAL | [Policy implementation](../src/telco_churn/policy.py) | Scenario value |

Cost/contact-rate analysis is recorded separately in [decision sensitivity](../reports/decision_sensitivity/REPORT.md). The Console calculates environment and operational-check status from available artifacts; historical tables do not replace rerunning checks on current code.
