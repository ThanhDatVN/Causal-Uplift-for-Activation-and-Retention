# Model card: IBM Telco churn risk

[English](../MODEL_CARD.md) | **Tiếng Việt**

## Pipeline

Logistic Regression L2 (`C=10`, `class_weight=None`) trong scikit-learn Pipeline: impute numeric, standardize numeric, impute categorical và one-hot encode có xử lý category mới. Model dùng 19 features; `customerID` dùng để đối chiếu, `Churn` là nhãn.

Development OOF Brier: raw Logistic 0,13567, sigmoid 0,13574, isotonic 0,13587. Pipeline giữ xác suất raw. CatBoost có AP test cao hơn nhưng mức tăng repeated-CV AP so với Logistic là 0,0088, dưới ngưỡng thay thế 0,010.

## Đánh giá

| Thuộc tính | Giá trị |
|---|---|
| Development / frozen test | 5.634 / 1.409 khách hàng |
| Split seed | `20260913` |
| AP test | 0,6396006 |
| ROC-AUC test | 0,8499160 |
| Brier test | 0,1344623 |
| AP repeated CV | 0,6592456 ± 0,0243294 |
| Nhãn model bundle lịch sử | `1.0.0` |

Nguồn: [benchmark](../../reports/benchmark/BENCHMARK_REPORT.md), [bảng số liệu](../../reports/benchmark/benchmark_table.csv), [metadata](../../artifacts/models/model_metadata.json). Package Python dùng phiên bản `0.1.0`; phiên bản bundle là một trường riêng. Dùng SHA-256 trong manifest để nhận diện chính xác bundle vì nhiều lần chạy có thể mang cùng version label.

[Lần tái lập full](../../reports/v4/reproduced_full/RUN_MANIFEST.json) có bundle SHA-256 `289c7af82c574f23d92fe59d21197b76b6ee860b2b4a7c12fa0caf0de609e896`. [So sánh benchmark](../../reports/verification/FULL_BENCHMARK_COMPARISON.md) ghi đối chiếu metric và prediction với lần chạy gốc.

## Điểm dự báo và cách dùng

`/v2` và planner dùng `churn_risk_probability`, kèm `horizon_status: unvalidated`. IBM cung cấp snapshot tĩnh, không có timestamp để kiểm chứng prediction window 30 ngày. `/v1` giữ tên lịch sử `risk_30d` theo [hợp đồng migration](../RISK_FIELD_MIGRATION_EN.md).

Planner dùng xác suất cùng save rate, margin, horizon và chi phí do người dùng nhập để tính giá trị theo kịch bản. Feature attribution giải thích điểm của mô hình; what-if mô tả thay đổi điểm khi sửa đầu vào. Những phép tính này không ước lượng hiệu ứng của một ưu đãi từ dữ liệu IBM.

Model bao gồm `gender` và `SeniorCitizen`; hai trường này được loại khỏi lý do hiển thị nhưng vẫn có thể ảnh hưởng điểm. Benchmark có [biến thể bỏ sensitive features](../../reports/benchmark/benchmark_table.csv) để đối chiếu. Việc ẩn lý do không phải phép kiểm chứng fairness.

## Tái lập

```powershell
python scripts/reproduce_benchmark.py --full --fetch --output runs/full --model-dir runs/full/model
```

[Phương pháp](METHODS.md) mô tả model selection và calibration; [data card](DATA_CARD.md) ghi nguồn, schema và cách xử lý dữ liệu.
