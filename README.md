# Causal Uplift for Activation & Retention

[![CI](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/actions/workflows/ci.yml/badge.svg)](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/FastAPI-campaign%20planner-009688?logo=fastapi&logoColor=white)](docs/USAGE.md)

**Đánh giá và lập kế hoạch liên hệ khách hàng theo rủi ro, tác động can thiệp và ngân sách.** Dự án kết hợp benchmark dự báo churn, so sánh chính sách uplift trên dữ liệu chiến dịch, và ứng dụng lập kế hoạch có thể xuất và tái lập quyết định.

[Sử dụng](docs/USAGE.md) · [Phương pháp](docs/METHODS.md) · [Kết quả](docs/RESULTS.md) · [Tái lập](docs/REPRODUCIBILITY.md) · [Mã nguồn](docs/CODE_MAP.md)

## Luồng xử lý

```mermaid
flowchart LR
    A[Snapshot khách hàng] --> B[Kiểm tra dữ liệu]
    B --> C[Mô hình rủi ro]
    C --> D[Ngân sách và điều kiện liên hệ]
    D --> E[Danh sách và giải thích]
    E --> F[CSV và gói tái lập]
    G[Dữ liệu chiến dịch] --> H[Chia tập và cross-fitting]
    H --> I[So sánh giá trị chính sách]
    I --> J[Độ nhạy chi phí và tỷ lệ liên hệ]
```

Hai luồng phục vụ hai câu hỏi khác nhau. Mô hình IBM ước lượng xác suất churn trong mẫu. Nhánh uplift ước lượng chênh lệch kết quả khi có và không có can thiệp. Planner hiện dùng điểm rủi ro cùng các giả định do người dùng nhập; số tiền hiển thị là giá trị theo kịch bản.

## Kết quả thực nghiệm

| Phân tích | Kết quả | Báo cáo |
|---|---|---|
| Criteo mở rộng, 3.557.419 hàng confirmation mới | Chín recipe; S-CatBoost hơn baseline **+0,027/1.000**, CI **[−0,046; +0,100]**; **`NO_PROMOTION`** | [R/X và dữ liệu mở rộng](reports/criteo_expanded/REPORT.md) |
| Criteo, 3.142.412 hàng confirmation | T-Logistic liên hệ **5,01%**, net **+0,898/1.000**; baseline liên hệ **10,01%**, net **+0,901/1.000**. Quyết định **`NO_PROMOTION`** | [Confirmation và chi phí](reports/criteo_cost_aware/REPORT.md) |
| IBM Telco, 1.409 khách hàng test | Logistic: AP **0,6396**, ROC-AUC **0,8499**, Brier **0,1345** | [Benchmark](reports/benchmark/BENCHMARK_REPORT.md) |
| Lựa chọn mô hình trên development | CatBoost hơn Logistic **0,0088 AP** trong repeated CV, dưới ngưỡng thay thế **0,010** đã khai báo | [Bảng mô hình](reports/benchmark/benchmark_table.csv) |
| Orange, chính sách đã khóa | Ước lượng DR trong nhóm được liên hệ **+3,331 điểm %**, CI 95% **[−1,507; +8,269]**; quyết định **`NO_LAUNCH`** | [Quyết định](reports/uplift/locked_policy_decision.json) |
| Hillstrom, nested development | Recipe được chọn hơn M01 **−1,373** conversion/1.000 ở Mens, **+0,681** ở Womens | [So sánh learner](reports/v4/learner_comparison/LEARNER_REPORT.md) |
| Lenta, mẫu development 60.000 hàng | Recipe được chọn hơn M01 **+1,389** conversion/1.000; propensity **0,75 là giả định** | [So sánh learner](reports/v4/learner_comparison/LEARNER_REPORT.md) |
| Hillstrom, độ nhạy chi phí ở trần liên hệ 20% | M01 có tỷ số chi phí/giá trị conversion hòa vốn ước lượng **0,01084** ở Mens, **0,00714** ở Womens | [Chi phí và tỷ lệ liên hệ](reports/decision_sensitivity/REPORT.md) |
| Temporal lab mô phỏng, liên hệ 20% | Giá trị thật trong simulator: risk-HGB **−2.813**, S-HGB **+1.133**, oracle-value **+5.815** đơn vị | [Temporal lab](reports/temporal_lab/TEMPORAL_LAB_REPORT.md) |

Các kết quả Hillstrom và Lenta là phân tích development; biến thiên giữa fold không phải khoảng tin cậy tổng thể. Orange còn vấn đề về cơ chế phân bổ và ít sự kiện. [Báo cáo kết quả](docs/RESULTS.md) giải thích thiết kế và đơn vị đo của từng bảng.

Criteo chốt mô hình và ngưỡng trước confirmation. Chênh lệch T-Logistic so với baseline là **−0,003/1.000**, khoảng đồng thời 95% **[−0,129; +0,122]**; chưa chứng minh được ưu thế. Số lượt liên hệ quan sát giảm gần một nửa, nhưng không có kiểm định noninferiority để kết luận giữ nguyên hiệu quả. Điểm sử dụng chính là đánh giá giá trị cùng chi phí và tải liên hệ bằng một quy trình có thể kiểm tra lại.

## Campaign Planner

Nhập snapshot khách hàng, điều chỉnh giả định kinh tế, kiểm tra trần liên hệ và xem lý do chọn hoặc bỏ qua từng khách hàng. Kế hoạch xuất được thành CSV cùng gói dữ liệu để replay trên đúng model bundle.

![Campaign Planner với dữ liệu khách hàng giả lập](docs/assets/planner.png)

## Chạy ứng dụng

Dùng Python **3.11 hoặc 3.12** từ thư mục gốc. Các lệnh sau dành cho PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python scripts/reproduce_benchmark.py --fetch --output runs/quick --model-dir runs/quick/model
$env:TELCO_MODEL_PATH = "runs/quick/model/champion.joblib"
python -m uvicorn telco_churn.api:app --host 127.0.0.1 --port 8000
```

Linux/macOS: kích hoạt bằng `source .venv/bin/activate`, đặt biến bằng `export TELCO_MODEL_PATH=runs/quick/model/champion.joblib`.

- **Campaign Planner:** <http://127.0.0.1:8000/planner/> — nhập CSV, đặt tỷ lệ liên hệ, chi phí và cooldown; xuất danh sách và audit.
- **API:** <http://127.0.0.1:8000/docs> — schema và các endpoint `/v2`.
- **Research Console:** chạy `python -m telco_churn.dashboard`, mở <http://127.0.0.1:8050> để đọc báo cáo đã lưu.

Lần chạy quick kiểm tra pipeline với ngân sách tìm kiếm nhỏ hơn benchmark đầy đủ. Xem [hướng dẫn sử dụng](docs/USAGE.md) cho CSV, batch và kiểm tra gói xuất.

## Chấm CSV với chính sách đã kiểm chứng

[Model bundle Criteo](artifacts/benchmarks/criteo_cost_aware_v1/MODEL_CARD.md) và CSV mẫu chạy bằng CPU:

```powershell
python -m telco_churn.cost_aware_benchmark score --frozen artifacts/benchmarks/criteo_cost_aware_v1 --decision reports/criteo_cost_aware/RESULT.json --input examples/criteo_snapshot.csv --output runs/criteo-decisions.csv
```

Lệnh giữ baseline theo `NO_PROMOTION`, bảo toàn ID có số 0 đầu, xuất quyết định cùng file metadata chứa ngưỡng và checksum. Bundle dùng không gian đặc trưng Criteo `f0`–`f11`; Campaign Planner IBM có schema riêng. [Hướng dẫn huấn luyện và tái lập](kaggle/COST_AWARE.md) mô tả chia tập, GPU runner và confirmation.

[Bundle mở rộng](artifacts/benchmarks/criteo_expanded_v1/MODEL_CARD.md) dùng cùng lệnh với `--frozen artifacts/benchmarks/criteo_expanded_v1` và `--decision reports/criteo_expanded/RESULT.json`. [Giao thức R/X](docs/CRITEO_EXPANDED_PROTOCOL.md) và [bộ chạy](kaggle/EXPANDED.md) ghi riêng cohort mới; confirmation cũ được cách ly.

## Phân bổ theo chi phí từng khách hàng

Nhập chênh lệch xác suất của kết quả mong muốn, giá trị kết quả, chi phí và eligibility. Bộ phân bổ dùng SciPy/HiGHS để tối đa net ước lượng dưới **cả trần tiền lẫn số lượt liên hệ**; xuất chi phí thực dùng, gap của lời giải và metadata tái lập.

```powershell
python -m telco_churn.value_allocation --input examples/value_allocation.csv --output runs/value-plan.csv --budget-minor 5000 --max-contacts 3 --effect-source illustrative_scenario
```

API: **`POST /v2/uplift/allocate`**. [Hướng dẫn và schema](docs/ALLOCATION_METHODS.md) mô tả dữ liệu riêng của campaign. Công cụ tối ưu theo các ước lượng do người dùng cung cấp; output không phải lợi nhuận campaign đã đo.

## Tái lập thí nghiệm

```powershell
# Benchmark đầy đủ trên split IBM đã cố định
python scripts/reproduce_benchmark.py --full --fetch --output runs/benchmark --model-dir runs/benchmark/model

# Độ nhạy chi phí và tỷ lệ liên hệ trên Hillstrom development
python -m telco_churn.hillstrom_data fetch
python -m telco_churn.decision_sensitivity --output runs/decision-sensitivity

# Kiểm tra mã và các hợp đồng tính toán
python -m ruff check src tests scripts
python -m pytest -m "not locked_environment"
```

[Hướng dẫn tái lập](docs/REPRODUCIBILITY.md) mô tả môi trường, dữ liệu và đối chiếu output. [Giao thức độ nhạy](docs/DECISION_SENSITIVITY_PROTOCOL.md) cố định learner, fold và lưới chi phí trước khi sinh báo cáo.

## Cấu trúc dự án

```text
configs/       Hợp đồng dữ liệu và cấu hình thí nghiệm
data/          Dữ liệu IBM và manifest chia tập
src/telco_churn/
  api.py       API và Campaign Planner
  policy.py    Quy tắc kinh tế theo kịch bản
  allocation.py  Phân bổ theo trần liên hệ, thứ tự ổn định
  candidates.py  Các recipe so sánh chính sách
  decision_sensitivity.py  Phân tích chi phí và tỷ lệ liên hệ
docs/          Phương pháp, kết quả, sử dụng và tái lập
notebooks/     Phân tích dữ liệu và đọc kết quả
reports/       Báo cáo, bảng số liệu và manifest các lần chạy
scripts/       Lệnh tái lập và kiểm tra giao diện
tests/         Kiểm thử dữ liệu, estimator, API và quyết định
kaggle/        Bộ chạy nghiên cứu trên Kaggle CPU
locks/         Snapshot dependency của môi trường và dịch vụ
```

Chi tiết module nằm trong [bản đồ mã nguồn](docs/CODE_MAP.md). Dữ liệu và phương pháp bên ngoài được dẫn nguồn tại [data card](docs/DATA_CARD.md), [Orange data card](docs/ORANGE_UPLIFT_DATA_CARD.md) và [tài liệu tham khảo](docs/RELATED_WORK.md).

**Tác giả:** [ThanhDatVN](https://github.com/ThanhDatVN).

Thông tin trích dẫn phần mềm: [CITATION.cff](CITATION.cff).
