# Hillstrom: độ nhạy chi phí và tỷ lệ liên hệ

[English](../DECISION_SENSITIVITY_PROTOCOL.md) | **Tiếng Việt**

## Thiết kế

Phân tích exploratory trên development Hillstrom đã được sử dụng. Mens/No Email và Womens/No Email xử lý riêng; không lấy outcome confirmation để fit, đánh giá hoặc chọn chính sách.

- Input: file Hillstrom checksum-pinned và hashed role split hiện có.
- Outcome: `conversion`, chiều lớn hơn là tốt hơn.
- Propensity `e=0.5` theo thiết kế ba nhánh cân bằng khi điều kiện trên treatment/control.
- Recipe: M01 control-outcome Logistic, M03 S-Logistic, M05 T-Logistic, random và no-contact.
- Ba outer fold stratify treatment/outcome, seed `20261223`; không tuning hoặc chọn learner.
- Learner và hai outcome nuisance model chỉ fit train fold.
- Tỷ lệ liên hệ: `0.05, 0.10, 0.20, 0.30, 0.50`.
- Mỗi chính sách xếp hạng chọn đúng `floor(fraction × n_fold)` khách hàng, phá hòa bằng ID. Không dùng outcome evaluation để đổi ngưỡng.
- Random cố định theo ID và seed; no-contact có incremental value và cost bằng 0.
- Tỷ số chi phí/giá trị conversion: `0, 0.0025, 0.005, 0.01, 0.02`. Đây là lưới kịch bản, không phải giá đo từ chiến dịch.
- Bảng đọc trong báo cáo dùng tỷ lệ liên hệ `0.20` và `c/m=0.01`; toàn bộ lưới vẫn được xuất để đối chiếu. Đây là lựa chọn trình bày exploratory, không phải phân tích tiền đăng ký trên dữ liệu mới.

## Đại lượng báo cáo

Incremental conversions/1.000 khách hàng đủ điều kiện dùng DR và IPW. Cost ratio được trừ theo tỷ lệ liên hệ thực tế. Điểm hòa vốn là incremental conversion ước lượng trên mỗi contact; điểm âm nghĩa là không có mức chi phí không âm cho estimate net dương.

Giữ từng fold và tổng hợp có trọng số số hàng; min/max qua fold mô tả độ bất ổn. Không tính population CI cho top-k, không diễn giải tỷ lệ ô dương thành xác suất thành công, không chọn ô tốt nhất làm confirmation. Hai nhánh dùng chung control, nhiều ô dùng cùng các hàng nên không phải thí nghiệm độc lập.

## Output

`fold_metrics.csv`, `summary.csv`, `frontier.png`, `REPORT.md`, `RUN_MANIFEST.json`. Manifest ghi argv, seed, cấu hình, phiên bản thư viện, source/protocol/input/split/output digest và số hàng từng role. Output phải mới hoặc rỗng. Có thể chạy một nhánh bằng `--domain hillstrom_mens` hoặc `--domain hillstrom_womens`.

```powershell
python -m telco_churn.decision_sensitivity --output runs/decision-sensitivity
```
