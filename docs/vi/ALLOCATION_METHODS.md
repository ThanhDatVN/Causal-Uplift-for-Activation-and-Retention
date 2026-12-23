# Phân bổ theo giá trị và hai trần ngân sách

[English](../ALLOCATION_METHODS.md) | **Tiếng Việt**

`value_allocation.py` nhận ước lượng chênh lệch xác suất của **kết quả mong muốn** khi liên hệ so với không liên hệ. Người dùng cung cấp giá trị của kết quả, chi phí liên hệ và eligibility theo từng khách hàng. Công cụ hỗ trợ một hành động liên hệ cho mỗi ID.

## Giá trị và điều kiện

Với ước lượng tác động `tau_i`, giá trị kết quả `v_i` và chi phí `c_i`, net ước lượng là `tau_i × v_i − c_i`. Chọn `x_i` bằng 0 hoặc 1 để tối đa tổng net, thỏa đồng thời:

- Tổng `c_i × x_i` không vượt `budget_minor`.
- Tổng `x_i` không vượt `max_contacts`.
- Chỉ chọn hàng eligible và net ước lượng dương.

Tiền dùng số nguyên theo cùng một đơn vị nhỏ nhất do người dùng chọn. Ví dụ dùng cents thì 5.000 nghĩa là 50 đơn vị tiền. Giá trị kết quả nên phản ánh phần đóng góp kinh tế phù hợp với campaign. Không trộn đơn vị giữa các hàng.

[SciPy/HiGHS MILP](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html) giải bài toán với biến nhị phân, giới hạn thời gian mặc định 5 giây và relative gap yêu cầu bằng 0. Đầu vào được sắp theo ID trước khi giải để kết quả không phụ thuộc thứ tự CSV. Sau khi giải, kiểm tra lại chi phí nguyên, số lượt, eligibility và dấu của net. Một incumbent hết thời gian được ghi `feasible_time_limit` cùng gap; không được gọi là tối ưu. Không có incumbent thì trả kế hoạch trống với trạng thái riêng.

Đây là phân bổ batch theo các ước lượng đầu vào. Net xuất ra là giá trị ước lượng theo model hoặc scenario ghi trong `effect_source`. Hiệu quả campaign cần được đo riêng. Khoảng Clopper–Pearson của [quy tắc cá nhân cố định](../FROZEN_POLICY_PROTOCOL.md) không tự chuyển thành khoảng tin cậy cho bộ tối ưu batch này.

## CSV

| Cột | Ý nghĩa |
|---|---|
| `unit_id` | ID duy nhất, giữ số 0 ở đầu |
| `incremental_probability` | `P(kết quả mong muốn khi liên hệ) − P(khi không liên hệ)`, trong [−1, 1] |
| `outcome_value_minor` | Giá trị mỗi kết quả, số nguyên không âm |
| `contact_cost_minor` | Chi phí mỗi liên hệ, số nguyên không âm |
| `eligible` | 0/1 |

Điểm churn hoặc `outcome_ranking` không phải `incremental_probability`. Nguồn effect phải được ghi rõ bằng `--effect-source`.

```powershell
python -m telco_churn.value_allocation --input examples/value_allocation.csv --output runs/value-plan.csv --budget-minor 5000 --max-contacts 3 --effect-source illustrative_scenario
```

Output gồm kế hoạch CSV và `.metadata.json`: chi phí đã dùng/còn lại, net ước lượng, trạng thái/gap, phiên bản solver, nguồn effect và digest của input/output/source. CSV hỗ trợ tối đa 5.000 hàng; API tối đa 1.000 hàng mỗi yêu cầu.

## API

Với API ở cổng 8000:

```powershell
$body = Get-Content examples/value_allocation_request.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/v2/uplift/allocate -ContentType application/json -Body $body
```

Endpoint nhận cùng dữ liệu và hai trần; `eligible` trong JSON là Boolean. Chức năng phân bổ này hoạt động độc lập với model churn IBM. Schema tương tác nằm ở `/docs`.

## Ví dụ và kiểm chứng

[Ví dụ minh họa](../../examples/value_allocation.csv) có ba khách hàng với net ước lượng 5.000, 8.000 và 9.000; chi phí 1.000, 2.000 và 3.000; ngân sách 5.000. Xếp theo tỷ lệ net/chi phí chọn hai người đầu, đạt 13.000. Bộ giải chọn **0002 và 0003**, dùng đúng **5.000**, net ước lượng **17.000**. Đây là fixture minh họa tối ưu hóa, không phải kết quả campaign thực.

Kiểm thử đối chiếu với phép duyệt độc lập mọi tập con trên các cohort nhỏ, kiểm tra eligibility, budget, trường hợp hết thời gian, ID và API. Source: [core](../../src/telco_churn/value_allocation.py), [tests](../../tests/test_value_allocation.py).

## Thí nghiệm hai mức giá lịch sử

`exact_allocator_study.py` giữ benchmark tổng hợp R4: 30 worlds, 50 batch/world, 20 hàng/batch, trần 20%, hai mức giá 20/120 cents và trần 200 cents. Solver theo số lượng ở từng mức giá chỉ áp dụng cho cấu hình đó. Báo cáo lịch sử giữ nguyên [kết quả R4](../../reports/v4/exact_allocator_study/RESULT.json); các lần chạy mới dùng tài liệu phương pháp này làm reference công khai và ghi hash mới trong manifest.
