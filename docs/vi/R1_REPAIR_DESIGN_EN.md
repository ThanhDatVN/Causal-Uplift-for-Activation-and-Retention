# R1 evaluator protocol

[English](../R1_REPAIR_DESIGN_EN.md) | **Tiếng Việt**

## Thiết kế đã chạy

R1 đối chiếu khoảng paired DR cho fixed rule, bootstrap tái phân bổ cho batch top-20%, và dữ liệu nhiều hàng theo customer. Mỗi ô chạy 2.000 thế giới có truth xác định. [Báo cáo](../../reports/v4/r1_repair_20261002/REPORT.md) lưu coverage, Wilson bound, độ rộng khoảng và số lần thất bại.

| Ô | Đơn vị / chính sách | Outcome |
|---|---|---|
| F1 | Independent customer, fixed rule | Sharp null |
| F2 | Independent customer, fixed rule | Rare effect |
| B1 | Independent customer, batch top-20% | Sharp null |
| B2 | Independent customer, batch top-20% | Rare effect |
| C1 | Customer cluster | Sharp null |
| C2 | Customer cluster | Nonzero effect |

Fixed-rule candidate dùng paired DR normal interval. Batch candidate resample toàn customer, phân bổ lại top-20% trong mỗi bootstrap draw và studentize theo standard error của selected contributions. Cluster control giữ nguyên unique-customer decision set để so sánh customer-level interval với row-IID interval.

## Đại lượng và tiêu chí

Coverage được tính đối chiếu closed-form hoặc exact-binomial truth. Interval thất bại tính là không cover. Tiêu chí mỗi ô: 95% Wilson lower bound cho coverage ít nhất 0,92; ô sharp null còn kiểm 95% Wilson upper bound cho false promotion không quá 0,05. Monte Carlo error của oracle truth được đối chiếu với độ rộng interval.

Bounded-difference reference dùng cận thay đổi khi thay một customer trong oracle synthetic design. Nó được báo cáo cùng half-width để thể hiện chi phí về độ chính xác. [Mã nguồn](../../src/telco_churn/r1_repair.py) ghi generator, seed, công thức truth và các interval cụ thể.

## Kết quả

Candidate chỉ đạt tiêu chí coverage tại F2; năm ô còn lại không đạt. Bounded reference cover 100% nhưng half-width khoảng 182–466 conversion/1.000. Customer-level cluster control đạt coverage 95,5%, so với 84,4% của row-IID control. Các phép đo này kiểm thiết kế synthetic đã khai báo; kết quả development trên dữ liệu chiến dịch được trình bày riêng trong [RESULTS.md](RESULTS.md).

```powershell
python -m telco_churn.r1_repair --help
```
