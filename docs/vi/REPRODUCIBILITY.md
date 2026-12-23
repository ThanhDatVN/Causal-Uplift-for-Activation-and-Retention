# Tái lập dự án

[English](../REPRODUCIBILITY.md) | **Tiếng Việt**

## Môi trường

Chạy từ repository root trong virtual environment Python 3.11 hoặc 3.12. Cài bằng `python -m pip install -e ".[dev]"`. Các script dùng interpreter của environment đang kích hoạt.

`pyproject.toml` khai báo khoảng phiên bản hỗ trợ. `locks/research.lock.txt` là snapshot nghiên cứu lịch sử, được kiểm riêng bằng Python 3.11:

```powershell
python -m pip install -r locks/research.lock.txt
python -m pip install -e . --no-deps
python -m telco_churn.environment --lock locks/research.lock.txt --output runs/environment.json
```

Cài theo khoảng phiên bản không bảo đảm khớp snapshot. Marker `locked_environment` chỉ chạy sau khi cài đúng lock. Lock API và console dùng trong cấu hình container.

## Dữ liệu

| Nguồn | Lệnh | Kiểm tra |
|---|---|---|
| IBM | `python -m telco_churn.data fetch` | SHA-256, schema và ID |
| Orange | `python -m telco_churn.orange_data --help` | OpenML 45580, checksum và schema |
| Hillstrom | `python -m telco_churn.hillstrom_data fetch` | SHA-256, hashed split |
| Lenta | `python -m telco_churn.lenta_data --help` | SHA-256, schema và split |
| Criteo | `python -m telco_churn.criteo_data --fetch --output data/processed/criteo-v2.1` | SHA-256 nguồn, nhóm đặc trưng, role và phiên bản pandas; cần extra `research` |

Loader tải file vào `data/raw/`; repository giữ manifest và mã kiểm tra. Hillstrom chia role trước khi lấy outcome development; các so sánh Hillstrom đã công bố chỉ dùng development. Hai nghiên cứu Criteo có kết quả confirmation riêng, được đọc sau khi khóa selection.

## Benchmark IBM

```powershell
python scripts/reproduce_benchmark.py --fetch --output runs/quick --model-dir runs/quick/model
python scripts/reproduce_benchmark.py --full --fetch --output runs/full --model-dir runs/full/model
```

Quick kiểm luồng với search budget nhỏ hơn. Full dùng giao thức đầy đủ. Mỗi lần tạo `RUN_MANIFEST.json` với source, input, split, model và report digest. Đối chiếu với [báo cáo gốc](../../reports/benchmark/BENCHMARK_REPORT.md) theo [giao thức](../FULL_BENCHMARK_REPRODUCTION_PROTOCOL_EN.md): cùng champion/calibration; sai khác tuyệt đối AP, AUC, Brier không quá 0,005; giữ 1.409 test rows.

## Phân tích chính sách

```powershell
python -m telco_churn.hillstrom_data fetch
python -m telco_churn.decision_sensitivity --output runs/decision-sensitivity
```

Đọc [giao thức](DECISION_SENSITIVITY_PROTOCOL.md) và `REPORT.md` trong output. Output gồm giá trị theo fold, bảng tổng hợp, đồ thị và manifest. Giá trị net dùng conversion-equivalent, không tự gán đơn vị tiền tệ cho dữ liệu công khai.

Thí nghiệm lịch sử có CLI riêng:

```powershell
python -m telco_churn.learner_comparison --help
python -m telco_churn.temporal_lab --help
python -m telco_churn.r1_repair --help
python -m telco_churn.research_runner --help
```

Tra seed, source digest và cấu hình trong manifest ở [chỉ mục báo cáo](../../reports/README.vi.md). [Các bộ chạy Kaggle](../../kaggle/README.md) gồm Criteo GPU và Lenta CPU.

## Chính sách cố định và benchmark Criteo

```powershell
python -m pip install -e ".[dev,research]"
python -m telco_churn.frozen_policy_validation --worlds 2000 --output runs/fixed-rule-validation
python -m telco_churn.criteo_data --fetch --output data/processed/criteo-v2.1
```

Phép chia Criteo dùng các nhóm có cùng `f0`–`f11`; nhóm không đi qua nhiều role. Manifest ghi checksum nguồn, file từng role, danh sách ID và phiên bản pandas. Việc chuẩn bị file không tổng hợp nhãn confirmation.

[Bộ chạy GPU](../../kaggle/COST_AWARE.md) mô tả huấn luyện, nhận model bundle, chốt selection và xác nhận bằng lệnh riêng. [Giao thức](../FROZEN_POLICY_PROTOCOL.md) cố định cả baseline được tối ưu ngưỡng, chi phí, seed và hai đối chiếu chính. Khoảng Clopper–Pearson/Bonferroni dành cho quy tắc cá nhân cố định; không thay thế kiểm định batch top-k lịch sử.

[Đợt R/X mở rộng](../../kaggle/EXPANDED.md) có [giao thức riêng](../CRITEO_EXPANDED_PROTOCOL.md). Bộ chuẩn bị giữ các nhóm train/validation ban đầu, cách ly confirmation cũ, rồi phân chia các nhóm chưa dùng thành development bổ sung và confirmation mới. `scripts/check_frozen_validation.py` kiểm tra các quyết định trên validation giữa môi trường huấn luyện và máy nhận artifact trước khi đọc nhãn mới.

## Kiểm tra

```powershell
python -m ruff check src tests scripts
python -m ruff format --check src tests scripts
python -m pytest -m "not locked_environment"
```

Với API đang chạy, kiểm tra trình duyệt:

```powershell
python -m pip install -e ".[browser]"
python -m playwright install chromium
python scripts/browser_smoke.py --model runs/quick/model/champion.joblib
```

Ghi lần chạy mới vào `runs/` để so sánh với `reports/`. Digest nhận diện artifact cụ thể; khác byte do serialization hoặc metadata cần đối chiếu thêm metric và prediction.

Hình tổng hợp confirmation trên README được dựng trực tiếp từ hai cặp `SELECTION.json` / `RESULT.json` đã công bố:

```powershell
python scripts/build_confirmation_figure.py
python scripts/check_docs.py
```

Script đối chiếu selection digest trước khi vẽ; [metadata của hình](../assets/criteo-confirmation.json) giữ số liệu gốc, checksum input, renderer và PNG. Lệnh này không huấn luyện lại hay chọn lại chính sách.

[Bản ghi kiểm chứng ngày 23/12/2026](../../reports/verification/VALIDATION.md) lưu kết quả kiểm thử, phiên bản môi trường và kiểm tra Chrome trên model được tái lập.

[Bản kiểm chứng Criteo và phân bổ giá trị](../../reports/verification/DECISION_SYSTEM_20261223.md) ghi bộ 689 tests, replay hai bundle, kiểm tra Research Console bằng Chrome và các fixture về hai trần ngân sách. Đây là kiểm chứng phần mềm; kết quả confirmation và giả định nhận dạng được lưu riêng.
