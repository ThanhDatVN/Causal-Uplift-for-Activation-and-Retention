# Bản đồ mã nguồn

[English](../CODE_MAP.md) | **Tiếng Việt**

Các tên module trong `src/telco_churn/` là điểm chạy công khai qua `python -m telco_churn.<module>`, entry point trong `pyproject.toml`, tài liệu nghiên cứu hoặc cả ba. Vì vậy mã nguồn vẫn giữ tên module ổn định. Thư mục `planner/` và `webui/` là tài nguyên tĩnh được đóng gói cùng package.

| Luồng | Điểm vào và thành phần chính |
|---|---|
| Dự báo rủi ro và lập kế hoạch | `api.py` phục vụ `/planner/`; `schema.py`, `features.py`, `train.py`, `batch.py`, `policy.py`, `allocation.py` xử lý dữ liệu và quyết định. `assistant.py` giải thích đóng góp vào điểm dự báo và chấm lại kịch bản thay feature; `replay.py` đối chiếu gói xuất. |
| Đọc bằng chứng | `dashboard.py` phục vụ `webui/`; `evidence.py` đọc các báo cáo, claim ledger và trạng thái gate; `assistant.py` phục vụ truy vấn bằng chứng có trích dẫn SHA-256. |
| Dữ liệu và benchmark | `data.py`, `orange_data.py`, `hillstrom_data.py`, `lenta_data.py` kiểm nguồn; `orange_benchmark.py`, `screening.py`, `model_tournament.py`, `external_replication.py` chạy các nhánh đánh giá. |
| Suy luận và thí nghiệm | `evaluation.py`, `uplift.py`, `policy_comparison.py`, `inference.py`, `validity_suite.py`, `r1_repair.py`, `fresh_evaluator.py` chứa estimator và nghiên cứu kiểm định. `decision_sensitivity.py` phân tích điểm hòa vốn và giá trị chính sách theo chi phí, tỷ lệ liên hệ. Các module nghiên cứu giữ tên ổn định để tái lập lệnh đã công bố. |
| Vận hành | `environment.py` kiểm khóa môi trường; `research_runner.py` điều phối; `challenge_suite.py` kiểm các trường hợp sai; `deployment_smoke.py` kiểm dịch vụ. |
| Chính sách cố định và Criteo | `criteo_data.py` chia role theo nhóm đặc trưng; `cost_aware_benchmark.py` huấn luyện, chốt ngưỡng và xác nhận; `criteo_scoring.py` áp dụng quyết định và xuất CSV/metadata; `frozen_policy.py` tính khoảng Clopper–Pearson/Bonferroni; `frozen_policy_validation.py` kiểm độ phủ trên thế giới biết đáp án. |
| Criteo mở rộng | `criteo_expanded_data.py` cách ly confirmation cũ và chia nhóm chưa dùng; `criteo_expanded.py` so sánh thêm cây sâu, R/X-learner và xác nhận trên cohort mới. |
| Phân bổ giá trị | `value_allocation.py` tối ưu với hai trần tiền/số lượt và chi phí từng khách hàng; `allocation_api.py` cung cấp API từ các ước lượng tác động do người dùng cung cấp. |

`scripts/` chứa các lệnh tái hiện và kiểm tra trình duyệt; `tests/` kiểm các hợp đồng tương ứng. Tên file trong `reports/` là output của các lần chạy đã ghi nhận và không được coi là mã nguồn.
