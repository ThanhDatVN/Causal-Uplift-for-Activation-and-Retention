# Hillstrom confirmation split

[English](../R09_CONFIRMATION_DECISION.md) | **Tiếng Việt**

## Vai trò dữ liệu

Hillstrom dùng hashed split 80% development / 20% confirmation trước khi lấy outcome. Các báo cáo screening, nested learner comparison và cost sensitivity chỉ dùng development. Hai nhánh Mens và Womens được so sánh riêng với No Email; chúng dùng chung khách hàng control.

## Trạng thái phân tích

Confirmation chưa được dùng để đánh giá chính sách. So sánh development cho kết quả thay đổi theo nhánh và fold; R1 còn các ô coverage không đạt. Do đó các kết quả đang công bố giữ vai trò phân tích development.

| Kiểm tra | Nguồn |
|---|---|
| Hash, số hàng và role | [Dataset manifest](../../reports/hillstrom/dataset_manifest.json) |
| Nested comparison | [Learner report](../../reports/v4/learner_comparison/LEARNER_REPORT.md) |
| Evaluator coverage | [R1 repair](../../reports/v4/r1_repair_20261002/REPORT.md) |
| Lần tái lập | [Reproduction report](../../reports/v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md) |

Mở một so sánh confirmation cần một policy, estimand, evaluator và quy tắc quyết định được cố định trước khi đọc outcome của phần đó. Thêm một lưới chi phí trên development không thay đổi vai trò của split.
