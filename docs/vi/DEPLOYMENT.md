# Chạy dịch vụ và container

[English](../DEPLOYMENT.md) | **Tiếng Việt**

## Hai dịch vụ

| Dịch vụ | Địa chỉ mặc định | Nội dung |
|---|---|---|
| API / Planner | `127.0.0.1:8000` | Chấm điểm churn, xem trước và xuất kế hoạch |
| Research Console | `127.0.0.1:8050` | Đọc báo cáo, nguồn và trạng thái kiểm tra |

Chạy trực tiếp trong environment đã cài package:

```powershell
$env:TELCO_MODEL_PATH = "runs/quick/model/champion.joblib"
python -m uvicorn telco_churn.api:app --host 127.0.0.1 --port 8000
```

Ở terminal khác, chạy `python -m telco_churn.dashboard`. `TELCO_ARTIFACT_ROOT` chọn thư mục gốc báo cáo; `TELCO_CONSOLE_HOST` và `TELCO_CONSOLE_PORT` điều chỉnh console.

## Docker Compose

```powershell
docker compose up --build -d
docker compose ps
python -m telco_churn.deployment_smoke --dsn "postgresql://telco:local-development-only@127.0.0.1:5432/telco_churn"
docker compose down
```

Compose khởi động API, console và PostgreSQL phục vụ kiểm tra schema. Database dùng tmpfs cho phiên chạy cục bộ. Các cổng được bind localhost; dịch vụ chưa có lớp đăng nhập và không tự gửi email, SMS hoặc ưu đãi.

API image dùng bundle ở `artifacts/models/champion.joblib`. Console image chứa snapshot `reports/` và các tài liệu được dùng để trích dẫn. Runtime chạy bằng user không phải root, filesystem chỉ đọc và thư mục tạm riêng. Console có bộ dependency gọn để đọc artifact.

## Kiểm tra

`/health/ready` cho biết trạng thái sẵn sàng của từng dịch vụ. `/api/deployment` ở console trả content digest của snapshot bằng chứng. Khi rebuild hoặc thay artifact, đối chiếu digest để biết hai instance có phục vụ cùng dữ liệu hay không.

[Deployment smoke lịch sử](../../reports/deployment/DEPLOYMENT_SMOKE.md) ghi kết quả 12 kiểm tra cùng thời điểm và môi trường của lần chạy đó. Chạy smoke sau build mới để kiểm parity, schema và snapshot hiện tại. [API performance](../../reports/api/PERFORMANCE_REPORT.md) lưu số đo latency của lần benchmark tương ứng.

[Hướng dẫn sử dụng](USAGE.md) mô tả CSV, planner và replay; [tái lập](REPRODUCIBILITY.md) mô tả cách tạo model từ nguồn.
