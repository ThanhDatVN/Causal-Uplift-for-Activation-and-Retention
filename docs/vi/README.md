# Tài liệu

[English](../README.md) | **Tiếng Việt**

Tiếng Anh là ngôn ngữ mặc định của tài liệu. Bản tiếng Việt được tách riêng trong `docs/vi/` và `README.vi.md`; dùng liên kết ngôn ngữ ở đầu trang để chuyển đổi. Các giao thức chưa có bản dịch và báo cáo của từng lần chạy vẫn giữ nội dung đã ghi nhận.

| Tài liệu | Nội dung |
|---|---|
| [Sử dụng](USAGE.md) | Cài đặt, CSV, planner, API, batch và replay |
| [Phương pháp](METHODS.md) | Dữ liệu, estimand, cross-fitting và đánh giá |
| [Kết quả](RESULTS.md) | Kết quả định lượng cùng nguồn báo cáo |
| [Tái lập](REPRODUCIBILITY.md) | Môi trường, dữ liệu, lệnh chạy và đối chiếu |
| [Giao thức độ nhạy](DECISION_SENSITIVITY_PROTOCOL.md) | Lưới tỷ lệ liên hệ và chi phí trên Hillstrom development |
| [Chính sách cố định và Criteo](../FROZEN_POLICY_PROTOCOL.md) | Chia nhóm, khóa ngưỡng, hai đối chiếu chính và khoảng đồng thời |
| [Criteo mở rộng](../CRITEO_EXPANDED_PROTOCOL.md) | Thêm dữ liệu, cây sâu và R/X-learner; confirmation mới được cách ly |
| [Phân bổ theo chi phí](ALLOCATION_METHODS.md) | CSV/API, giá trị ước lượng và tối ưu với hai trần ngân sách |
| [Bản đồ mã nguồn](CODE_MAP.md) | Module theo luồng xử lý |
| [Data card](DATA_CARD.md) | Nguồn, schema và xử lý dữ liệu IBM |
| [Orange data card](ORANGE_UPLIFT_DATA_CARD.md) | Dữ liệu Orange và audit phân bổ |
| [Model card](MODEL_CARD.md) | Pipeline rủi ro và lựa chọn mô hình |
| [Triển khai](DEPLOYMENT.md) | Dịch vụ, container và kiểm tra parity |
| [API migration](../RISK_FIELD_MIGRATION_EN.md) | Trường rủi ro trong `/v1` và `/v2` |
| [Tài liệu tham khảo](RELATED_WORK.md) | Phương pháp nền tảng và liên hệ với mã nguồn |
| [Sổ kết quả](CLAIM_LEDGER_V4.md) | Chỉ mục kết quả quan sát và có điều kiện |

[Báo cáo thực nghiệm](../../reports/README.vi.md) được tổ chức theo nguồn dữ liệu và thiết kế. Notebook dùng để khám phá và đọc kết quả; CLI là đường tái lập chính.

## Theo dõi một kết quả từ thiết kế đến sử dụng

| Nghiên cứu | Thiết kế và thực thi | Selection trước confirmation | Kết quả | Bundle sử dụng |
|---|---|---|---|---|
| Criteo ban đầu | [Giao thức](../FROZEN_POLICY_PROTOCOL.md), [runner](../../kaggle/COST_AWARE.md) | [Selection](../../reports/criteo_cost_aware/SELECTION.json) | [Report](../../reports/criteo_cost_aware/REPORT.md), [JSON](../../reports/criteo_cost_aware/RESULT.json) | [Model card](../../artifacts/benchmarks/criteo_cost_aware_v1/MODEL_CARD.md) |
| Criteo mở rộng | [Giao thức](../CRITEO_EXPANDED_PROTOCOL.md), [runner](../../kaggle/EXPANDED.md) | [Selection](../../reports/criteo_expanded/SELECTION.json) | [Report](../../reports/criteo_expanded/REPORT.md), [JSON](../../reports/criteo_expanded/RESULT.json) | [Model card](../../artifacts/benchmarks/criteo_expanded_v1/MODEL_CARD.md) |

`RESULT.json` liên kết checksum của selection; bundle được đối chiếu model digest khi chấm CSV. Quyết định `NO_PROMOTION` giữ reference đã chốt. [Kiểm chứng phần mềm](../../reports/verification/DECISION_SYSTEM_20261223.md) ghi riêng kết quả tests, replay bundle và trình duyệt.
