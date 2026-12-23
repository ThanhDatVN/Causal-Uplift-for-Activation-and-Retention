# Ghi nhận và đánh giá thí nghiệm chiến dịch

[English](../EXPERIMENTATION_PLAYBOOK.md) | **Tiếng Việt**

## Hợp đồng phân tích

Mỗi thí nghiệm ghi đơn vị randomization, tập khách hàng đủ điều kiện, treatment/control, thời điểm phân bổ, outcome window và đơn vị reward. Policy, capacity, chi phí và phép so sánh được cố định trước khi đọc phần outcome dùng để xác nhận.

## Bảng log

| Nhóm | Trường |
|---|---|
| Định danh | `experiment_id`, `customer_id`, `campaign_id` |
| Eligibility | `eligible_at`, `consent_status`, `cooldown_days` |
| Assignment | `assigned_at`, `assigned_action`, `assignment_probability`, `randomization_unit` |
| Delivery | `delivered_at`, `delivered_action`, `delivery_status` |
| Outcome | `outcome_window_start`, `outcome_window_end`, `outcome_matured_at`, `outcome_value` |
| Economics | `contact_cost`, `offer_cost`, `gross_margin`, `reward_unit` |
| Provenance | `policy_version`, `model_digest`, `feature_snapshot_id` |

Giữ assignment và delivery riêng để tính intention-to-treat theo nhánh được phân bổ. Outcome chưa mature không được coi là nhãn âm. Feature snapshot chỉ chứa thông tin có sẵn tại thời điểm quyết định.

## Phân tích

1. Kiểm integrity: ID, support, probability, sample-ratio và dữ liệu thiếu.
2. Ước lượng average effect theo đơn vị và outcome đã khai báo.
3. Cross-fit nuisance model để đánh giá policy trên hàng chưa dùng để fit.
4. So sánh ghép cặp policy candidate với baseline trên cùng cohort.
5. Trừ chi phí theo đơn vị reward; kiểm contact cap, money cap và các slice đã định.
6. Ghi cả kết quả không đạt, fit thất bại và sai khác với giao thức.

[Phương pháp](METHODS.md) ghi score DR; [độ nhạy chi phí](DECISION_SENSITIVITY_PROTOCOL.md) minh họa cách chuyển incremental conversion thành tỷ số hòa vốn. Manifest lưu command, seed, môi trường và digest để lần chạy có thể được đối chiếu.
