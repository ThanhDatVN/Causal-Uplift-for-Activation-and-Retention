# Sổ kết quả

[English](../CLAIM_LEDGER_V4.md) | **Tiếng Việt**

`OBSERVED` là kết quả tính toán được ghi trong artifact; `CONDITIONAL` là ước lượng cần các giả định nhận dạng hoặc kinh tế để diễn giải. Mỗi hàng dưới đây trỏ tới báo cáo của lần chạy tương ứng.

| Kết quả | Trạng thái | Nguồn | Diễn giải |
|---|---|---|---|
| IBM: 7.043 hàng, 5.634 development / 1.409 test | OBSERVED | [Metadata](../../artifacts/models/model_metadata.json) | Snapshot minh họa |
| Logistic test AP 0,6396; AUC 0,8499; Brier 0,1345 | OBSERVED | [Benchmark](../../reports/benchmark/benchmark_table.csv) | Predictive performance trên split đã cố định |
| CatBoost hơn Logistic 0,0088 repeated-CV AP | OBSERVED | [Benchmark](../../reports/benchmark/benchmark_table.csv) | Dưới ngưỡng thay thế 0,010 |
| Top 10% diagnostic: recall 27,01%, lift 2,70 | OBSERVED | [Budget metrics](../../reports/benchmark/budget_metrics.csv) | Diagnostic dùng ceil, deployment dùng floor |
| Full IBM reproduction khớp metric và prediction gốc | OBSERVED | [Comparison](../../reports/verification/FULL_BENCHMARK_COMPARISON.md) | Tái lập predictive benchmark |
| Orange: DR uplift nhóm được chọn +3,331 điểm %, CI [−1,507; +8,269] | CONDITIONAL | [Locked policy](../../reports/uplift/locked_policy_decision.json) | Pooled propensity và nhận dạng cần xem cùng audit |
| Orange locked decision `no_launch` | OBSERVED | [Locked policy](../../reports/uplift/locked_policy_decision.json) | CI qua 0; 15 control churn events được chọn |
| Orange treatment AUC khoảng 0,6355; pooled permutation p khoảng 0,0099 | OBSERVED | [Assignment audit](../../reports/v4/assignment_audit.json) | Chẩn đoán pooled-IID null, thiếu campaign ID |
| Nested learner: Mens −1,373; Womens +0,681 conversion/1.000 so với M01 | CONDITIONAL | [Learner comparison](../../reports/v4/learner_comparison/LEARNER_REPORT.md) | Development, ba outer folds |
| Lenta selected recipe +1,389 conversion/1.000 so với M01 | CONDITIONAL | [Learner comparison](../../reports/v4/learner_comparison/LEARNER_REPORT.md) | 60.000 hàng, e=0,75 giả định |
| Nested learner reproduction khớp các trường kết quả khoa học | OBSERVED | [Reproduction](../../reports/v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md) | Tái lập, không thêm dataset độc lập |
| Temporal lab 20%: risk-HGB −2.813; S-HGB +1.133; oracle-value +5.815 | OBSERVED | [Policy truth](../../reports/temporal_lab/test_policy_truth.csv) | Đơn vị mô phỏng, cơ chế biết truth |
| R1: candidate coverage không đạt 5/6 ô | OBSERVED | [R1 report](../../reports/v4/r1_repair_20261002/REPORT.md) | 2.000 thế giới mỗi ô |
| Planner tính giá trị từ save rate, margin và chi phí đầu vào | CONDITIONAL | [Policy implementation](../../src/telco_churn/policy.py) | Giá trị theo kịch bản |

Phân tích chi phí/tỷ lệ liên hệ được ghi riêng trong [decision sensitivity](../../reports/decision_sensitivity/REPORT.md). Trạng thái môi trường và kiểm tra vận hành được console tính từ artifact hiện có; các bảng lịch sử không thay thế việc chạy lại trên mã đang dùng.
