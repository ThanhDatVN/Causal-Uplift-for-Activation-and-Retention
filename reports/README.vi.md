# Báo cáo thực nghiệm

[English](README.md) | **Tiếng Việt**

| Nhánh | Điểm đọc chính | Dữ liệu máy đọc |
|---|---|---|
| Criteo mở rộng, R/X | [Fresh confirmation](criteo_expanded/REPORT.md) | [Selection](criteo_expanded/SELECTION.json), [kết quả](criteo_expanded/RESULT.json), [chi phí](criteo_expanded/cost_scenarios.csv) |
| Criteo, chính sách có chi phí | [Confirmation](criteo_cost_aware/REPORT.md) | [Selection](criteo_cost_aware/SELECTION.json), [kết quả](criteo_cost_aware/RESULT.json), [chi phí](criteo_cost_aware/cost_scenarios.csv) |
| IBM EDA | [EDA report](eda/EDA_REPORT.md) | [Schema](eda/schema_profile.csv) |
| IBM prediction | [Benchmark](benchmark/BENCHMARK_REPORT.md) | [Models](benchmark/benchmark_table.csv), [budget](benchmark/budget_metrics.csv) |
| Orange | [Uplift benchmark](uplift/CAUSAL_BENCHMARK_REPORT.md) | [Locked decision](uplift/locked_policy_decision.json) |
| Hillstrom / Lenta | [Nested comparison](v4/learner_comparison/LEARNER_REPORT.md) | [Mens](v4/learner_comparison/hillstrom_mens.json), [Womens](v4/learner_comparison/hillstrom_womens.json), [Lenta](v4/learner_comparison/lenta_sms.json) |
| Chi phí / tỷ lệ liên hệ | [Decision sensitivity](decision_sensitivity/REPORT.md) | [Summary](decision_sensitivity/summary.csv), [folds](decision_sensitivity/fold_metrics.csv) |
| Temporal simulation | [Temporal lab](temporal_lab/TEMPORAL_LAB_REPORT.md) | [Known truth](temporal_lab/test_policy_truth.csv) |
| Estimator | [R1 repair](v4/r1_repair_20261002/REPORT.md), [transfer](v4/next_evaluator_transfer/TRANSFER_REPORT.md) | JSON cùng thư mục |
| Chính sách cá nhân cố định | [Binomial validation](frozen_policy_validation/REPORT.md) | [12.000 thế giới mô phỏng](frozen_policy_validation/RESULT.json) |
| Tái lập learner | [Reproduction](v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md) | [Manifest](v4/learner_reproduction_20261002/RUN_MANIFEST.json) |
| Tái lập IBM | [Full benchmark](v4/reproduced_full/BENCHMARK_REPORT.md) | [Manifest](v4/reproduced_full/RUN_MANIFEST.json) |
| API / dịch vụ | [Latency](api/PERFORMANCE_REPORT.md), [deployment](deployment/DEPLOYMENT_SMOKE.md) | JSON cùng thư mục |
| Criteo / phân bổ giá trị / Console | [Verification](verification/DECISION_SYSTEM_20261223.md) | [689 tests và browser](verification/DECISION_SYSTEM_20261223.json), [ví dụ phân bổ](verification/value_allocation_example.json) |
| Kiểm chứng phần mềm | [Validation, 23/12/2026](verification/VALIDATION.md) | [Versions và kết quả kiểm tra](verification/VALIDATION.json), [Chrome](verification/BROWSER_RESULT.json) |

`v4/` giữ các lần chạy theo tên protocol và ngày chạy. Báo cáo mô tả mã và môi trường tại thời điểm trong manifest. Diễn giải tổng hợp nằm trong [RESULTS.md](../docs/vi/RESULTS.md).
