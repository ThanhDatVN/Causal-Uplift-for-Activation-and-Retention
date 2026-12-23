# Experiment reports

**English** | [Tiếng Việt](README.vi.md)

| Study | Reading entry point | Machine-readable data |
|---|---|---|
| Expanded Criteo, R/X | [Fresh confirmation](criteo_expanded/REPORT.md) | [Selection](criteo_expanded/SELECTION.json), [result](criteo_expanded/RESULT.json), [costs](criteo_expanded/cost_scenarios.csv) |
| Criteo cost-aware policies | [Confirmation](criteo_cost_aware/REPORT.md) | [Selection](criteo_cost_aware/SELECTION.json), [result](criteo_cost_aware/RESULT.json), [costs](criteo_cost_aware/cost_scenarios.csv) |
| IBM EDA | [EDA report](eda/EDA_REPORT.md) | [Schema](eda/schema_profile.csv) |
| IBM prediction | [Benchmark](benchmark/BENCHMARK_REPORT.md) | [Models](benchmark/benchmark_table.csv), [budget](benchmark/budget_metrics.csv) |
| Orange | [Uplift benchmark](uplift/CAUSAL_BENCHMARK_REPORT.md) | [Locked decision](uplift/locked_policy_decision.json) |
| Hillstrom / Lenta | [Nested comparison](v4/learner_comparison/LEARNER_REPORT.md) | [Mens](v4/learner_comparison/hillstrom_mens.json), [Womens](v4/learner_comparison/hillstrom_womens.json), [Lenta](v4/learner_comparison/lenta_sms.json) |
| Cost / contact-rate sensitivity | [Decision sensitivity](decision_sensitivity/REPORT.md) | [Summary](decision_sensitivity/summary.csv), [folds](decision_sensitivity/fold_metrics.csv) |
| Temporal simulation | [Temporal lab](temporal_lab/TEMPORAL_LAB_REPORT.md) | [Known truth](temporal_lab/test_policy_truth.csv) |
| Estimators | [R1 repair](v4/r1_repair_20261002/REPORT.md), [transfer](v4/next_evaluator_transfer/TRANSFER_REPORT.md) | JSON in each report directory |
| Fixed individual rules | [Binomial validation](frozen_policy_validation/REPORT.md) | [12,000 simulated worlds](frozen_policy_validation/RESULT.json) |
| Learner reproduction | [Reproduction](v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md) | [Manifest](v4/learner_reproduction_20261002/RUN_MANIFEST.json) |
| IBM reproduction | [Full benchmark](v4/reproduced_full/BENCHMARK_REPORT.md) | [Manifest](v4/reproduced_full/RUN_MANIFEST.json) |
| API / services | [Latency](api/PERFORMANCE_REPORT.md), [deployment](deployment/DEPLOYMENT_SMOKE.md) | JSON in each report directory |
| Criteo / allocation / Console | [Verification](verification/DECISION_SYSTEM_20261223.md) | [689 tests and browser](verification/DECISION_SYSTEM_20261223.json), [allocation example](verification/value_allocation_example.json) |
| Software validation | [Validation, 2026-12-23](verification/VALIDATION.md) | [Versions and checks](verification/VALIDATION.json), [Chrome](verification/BROWSER_RESULT.json) |

`v4/` retains runs under their protocol names and dates. Reports describe the code and environment recorded in each manifest. Existing run reports retain their original content, including occasional Vietnamese prose. The current English interpretation is in [Results](../docs/RESULTS.md).
