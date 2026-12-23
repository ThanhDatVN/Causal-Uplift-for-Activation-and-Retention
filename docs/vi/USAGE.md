# Sử dụng

[English](../USAGE.md) | **Tiếng Việt**

Phân bổ từ ước lượng uplift riêng của campaign: [CSV và API với hai trần ngân sách](ALLOCATION_METHODS.md). Chấm schema Criteo bằng model đã đóng gói: [bundle và quyết định](../../artifacts/benchmarks/criteo_expanded_v1/MODEL_CARD.md).

## Cài đặt và khởi chạy

Từ thư mục gốc với Python 3.11 hoặc 3.12:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python scripts/reproduce_benchmark.py --fetch --output runs/quick --model-dir runs/quick/model
$env:TELCO_MODEL_PATH = "runs/quick/model/champion.joblib"
python -m uvicorn telco_churn.api:app --host 127.0.0.1 --port 8000
```

Linux/macOS dùng `source .venv/bin/activate` và `export TELCO_MODEL_PATH=runs/quick/model/champion.joblib`.

Mở <http://127.0.0.1:8000/planner/>. **Try the guided demo** nạp tám khách hàng giả lập. Với dữ liệu riêng, chọn **Download CSV template**, điền cột theo mẫu rồi tải lên. API schema ở <http://127.0.0.1:8000/docs>.

## Lập kế hoạch liên hệ

1. Kiểm tra số hàng và lỗi schema sau khi tải CSV.
2. Đặt tỷ lệ liên hệ, trần chi phí, save rate, gross margin và cooldown.
3. Xem danh sách cùng lý do bỏ qua từng khách hàng.
4. Thay đổi giả định kinh tế để xem kế hoạch và giá trị theo kịch bản thay đổi.
5. Xuất danh sách liên hệ, audit CSV và evidence JSON.

Trần liên hệ là `floor(tỷ lệ × số khách hàng)`. Mẫu một hàng chọn 0 người với tỷ lệ mặc định 20%. Eligibility và số ngày từ lần liên hệ gần nhất là đầu vào; cần lấy từ hệ thống đang sử dụng khi lập kế hoạch trên dữ liệu thật.

Giải thích khách hàng mô tả đóng góp vào điểm dự báo. What-if chấm lại mô hình sau khi thay feature; chênh điểm không phải hiệu quả đo được của can thiệp. Chi phí, save rate và doanh thu là giả định của bản kế hoạch.

## Tái lập gói xuất

```powershell
python -m telco_churn.replay --packet retention-draft-evidence.json --model runs/quick/model/champion.joblib
```

`MATCH` xác nhận cùng input và model bundle tái tạo các trường quyết định. `MISMATCH` báo sai khác cần kiểm tra. Gói JSON chứa hàng đầu vào, giả định, model digest và quyết định đã xếp hạng. Nó đối chiếu bản kế hoạch; không chứng nhận chiến dịch đã được thực hiện.

## Batch và API

```powershell
python -m telco_churn.batch --help
```

Batch CLI cung cấp tham số input, model và output. Với HTTP, dùng schema tại `/docs` để tạo `POST /v2/campaigns/preview`. `/v2` sử dụng `churn_risk_probability` và score scope `horizon_status: unvalidated`. [Migration](../RISK_FIELD_MIGRATION_EN.md) ghi tương thích với `/v1`.

## Đọc báo cáo

```powershell
python -m telco_churn.dashboard
```

Mở <http://127.0.0.1:8050>. Console đọc artifact đã lưu, hiển thị kết quả và trạng thái kiểm tra. Báo cáo lịch sử mô tả lần chạy trong manifest; chạy vào thư mục mới để có kết quả của mã hiện tại. Hướng dẫn container ở [DEPLOYMENT.md](DEPLOYMENT.md). Dịch vụ mặc định dùng trên localhost.
