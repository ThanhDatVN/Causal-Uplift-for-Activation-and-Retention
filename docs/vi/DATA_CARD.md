# Data card: IBM Telco Customer Churn

[English](../DATA_CARD.md) | **Tiếng Việt**

## Nguồn

[IBM Telco Customer Churn CSV](https://github.com/IBM/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv), bản 21 cột, 7.043 khách hàng. [Repository IBM](https://github.com/IBM/telco-customer-churn-on-icp4d) có Apache-2.0; dự án giữ nguồn và checksum của file tải về. Khi phân phối lại dữ liệu cần đối chiếu điều khoản nguồn tương ứng.

Loader [`data.py`](../../src/telco_churn/data.py) kiểm SHA-256 trước khi dùng. Các nguồn Orange, Hillstrom và Lenta có loader và điều khoản riêng; không áp dụng license của IBM cho các nguồn khác.

## Schema

| Nhóm | Trường |
|---|---|
| ID | `customerID` |
| Numeric | `tenure`, `MonthlyCharges`, `TotalCharges` |
| Customer | `gender`, `SeniorCitizen`, `Partner`, `Dependents` |
| Service | `PhoneService`, `MultipleLines`, `InternetService`, `OnlineSecurity`, `OnlineBackup`, `DeviceProtection`, `TechSupport`, `StreamingTV`, `StreamingMovies` |
| Billing / contract | `Contract`, `PaperlessBilling`, `PaymentMethod` |
| Target | `Churn` (`Yes` / `No`) |

Prevalence churn khoảng 26,54%. Có 11 ô `TotalCharges` trống, đều tại `tenure=0`; giữ hàng và impute 0 trong pipeline. Không có customer ID trùng trong file đã kiểm tra. [EDA](../../reports/eda/EDA_REPORT.md) và [schema profile](../../reports/eda/schema_profile.csv) ghi kết quả đầy đủ.

## Xử lý

1. Kiểm tra cột, label, ID null/trùng và miền giá trị.
2. Strip và parse `TotalCharges`; blank ngoài trường hợp khách mới làm validation thất bại.
3. Giữ nguyên category cấu trúc `No phone service` và `No internet service`.
4. Chia tập trước khi fit imputer, scaler, encoder hoặc model.
5. Dùng frozen stratified split trong [`split_manifest.csv`](../../data/splits/split_manifest.csv).

## Thời điểm quan sát

Nguồn là snapshot minh họa, thiếu `snapshot_at`, thời điểm feature và thời điểm sự kiện. Random split đánh giá khả năng dự báo trên sample, chưa đo được out-of-time performance. Outcome trong ứng dụng vì vậy mang horizon chưa xác nhận.

File không có assignment ưu đãi, delivery, chi phí hoặc margin thực đo. Nhánh IBM phục vụ benchmark dự báo; phân tích tác động chiến dịch dùng các nguồn có treatment/outcome riêng, xem [phương pháp](METHODS.md).

```powershell
python -m telco_churn.data fetch
python -m telco_churn.eda
```

## Criteo Uplift v2.1

[Nguồn Criteo](https://huggingface.co/datasets/criteo/criteo-uplift) có 13.979.592 hàng, 12 đặc trưng ẩn danh, assignment và các nhãn conversion/visit/exposure. SHA-256 file nén: `2716e1bf0fd157a93b5bf86924d9088419dfbac2022c6cd90030220634f616dc`. Nguồn công bố giấy phép CC-BY-NC-SA-4.0 và nonuniform privacy subsampling; không có campaign ID hoặc xác suất thiết kế gốc.

[Manifest đã chốt](../../reports/criteo_cost_aware/SELECTION.json) ghi các role và hash tương ứng. Chỉ dùng `f0`–`f11`; exposure là biến sau can thiệp, không dùng để lọc cohort hay tạo feature. Nhãn conversion là outcome chính. [Giao thức](../FROZEN_POLICY_PROTOCOL.md) và [báo cáo](../../reports/criteo_cost_aware/REPORT.md) mô tả các giả định khi diễn giải benchmark.
