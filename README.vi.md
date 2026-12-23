# Causal Uplift for Activation & Retention

[English](README.md) | **Tiếng Việt**

[![CI](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/actions/workflows/ci.yml/badge.svg)](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/FastAPI-campaign%20planner-009688?logo=fastapi&logoColor=white)](docs/vi/USAGE.md)

**Đánh giá chính sách liên hệ khách hàng và phân bổ ngân sách từ dữ liệu.** Repository gồm benchmark dự báo churn, thí nghiệm uplift có confirmation riêng, bộ phân bổ theo chi phí từng khách hàng, cùng CSV/API và giao diện đọc kết quả.

[Sử dụng](docs/vi/USAGE.md) · [Phương pháp](docs/vi/METHODS.md) · [Kết quả](docs/vi/RESULTS.md) · [Tái lập](docs/vi/REPRODUCIBILITY.md) · [Mã nguồn](docs/vi/CODE_MAP.md)

## Các thành phần

| Thành phần | Đầu vào | Đầu ra |
|---|---|---|
| Dự báo rủi ro và Campaign Planner | Snapshot IBM, giả định kinh tế và điều kiện liên hệ | Điểm churn, kế hoạch theo kịch bản, CSV và gói replay |
| Đánh giá chính sách uplift | Dữ liệu có treatment và outcome, chia train/validation/confirmation | So sánh với reference, khoảng tin cậy và quyết định giữ hoặc thay quy tắc |
| Phân bổ ngân sách | Ước lượng tác động, giá trị kết quả và chi phí từng người | Danh sách thỏa cả trần tiền và số lượt, trạng thái solver và gap |

Điểm churn dự báo rủi ro trong mẫu IBM. Ước lượng uplift mô tả chênh lệch kết quả khi có và không có can thiệp theo giả định nhận dạng của từng nguồn. Giá trị tiền trong Planner được tính từ các giả định người dùng nhập.

```mermaid
flowchart TB
    subgraph Research[Đánh giá trên Criteo]
        A[Dữ liệu và nhóm đặc trưng] --> B[Train: học mô hình]
        B --> C[Validation: chọn family và ngưỡng]
        C --> D[Khóa selection và model digest]
        D --> E[Confirmation: so sánh hai quy tắc]
        E --> F[Quyết định và CSV scoring]
    end
    subgraph Allocation[Phân bổ cho campaign riêng]
        G[Ước lượng tác động do người dùng cung cấp] --> H[Giá trị và chi phí từng khách hàng]
        H --> I[Tối ưu dưới trần tiền và số lượt]
        I --> J[Danh sách, solver gap và metadata]
    end
```

Schema IBM, đặc trưng ẩn danh Criteo và ước lượng đầu vào của bộ phân bổ có hợp đồng riêng trong [hướng dẫn sử dụng](docs/vi/USAGE.md).

## Kết quả confirmation chính

Hai nghiên cứu Criteo chọn mô hình và ngưỡng trên validation trước khi đọc outcome confirmation. Reference là control-Logistic được tối ưu ngưỡng riêng trên validation. Ở tỷ số chi phí/giá trị conversion **`c/m = 0,001`**:

| Nghiên cứu | Confirmation | Challenger đã khóa | Chênh lệch net / 1.000 so với reference | Khoảng đồng thời 95% |
|---|---:|---|---:|---:|
| [Ban đầu, 5 recipe](reports/criteo_cost_aware/REPORT.md) | 3.142.412 | T-Logistic | −0,003 | [−0,129; +0,122] |
| [Mở rộng, 9 recipe với R/X-learner](reports/criteo_expanded/REPORT.md) | 3.557.419 mới | S-CatBoost | +0,027 | [−0,046; +0,100] |

![Chênh lệch net giữa challenger và reference trên hai cohort confirmation Criteo](docs/assets/criteo-confirmation.png)

**Cả hai nghiên cứu giữ `NO_PROMOTION`.** Tiêu chí thay thế yêu cầu hai cận dưới chính cùng dương, chênh lệch điểm ít nhất +0,1 net/1.000 so với reference và đạt trần liên hệ. Trong nghiên cứu đầu, T-Logistic liên hệ 5,01% so với 10,01% của reference, nhưng chưa có kiểm định noninferiority để kết luận giữ nguyên hiệu quả.

Net được đo bằng conversion-equivalent trên **toàn cohort**, sau khi trừ chi phí liên hệ. Khoảng Clopper–Pearson/Bonferroni chia sẻ mức family-wise 95% cho hai đối chiếu chính **trong từng nghiên cứu**. Criteo gộp thử nghiệm và subsample không đồng nhất; diễn giải causal có điều kiện trên giả định IID và exchangeability của bản dữ liệu phát hành. Hai cohort confirmation khác nhau; chênh lệch giá trị tuyệt đối giữa hai đợt không phải learning curve. [Phương pháp](docs/vi/METHODS.md) · [Kết quả đầy đủ](docs/vi/RESULTS.md) · [Dữ liệu của hình](docs/assets/criteo-confirmation.json).

## Các benchmark bổ sung

| Phân tích | Kết quả | Báo cáo |
|---|---|---|
| IBM Telco, 1.409 khách hàng test | Logistic: AP **0,6396**, ROC-AUC **0,8499**, Brier **0,1345** | [Benchmark](reports/benchmark/BENCHMARK_REPORT.md) |
| Lựa chọn mô hình trên development | CatBoost hơn Logistic **0,0088 AP** trong repeated CV, dưới ngưỡng thay thế **0,010** đã khai báo | [Bảng mô hình](reports/benchmark/benchmark_table.csv) |
| Orange, chính sách đã khóa | Ước lượng DR trong nhóm được liên hệ **+3,331 điểm %**, CI 95% **[−1,507; +8,269]**; quyết định **`NO_LAUNCH`** | [Quyết định](reports/uplift/locked_policy_decision.json) |
| Hillstrom, nested development | Recipe được chọn hơn M01 **−1,373** conversion/1.000 ở Mens, **+0,681** ở Womens | [So sánh learner](reports/v4/learner_comparison/LEARNER_REPORT.md) |
| Lenta, mẫu development 60.000 hàng | Recipe được chọn hơn M01 **+1,389** conversion/1.000; propensity **0,75 là giả định** | [So sánh learner](reports/v4/learner_comparison/LEARNER_REPORT.md) |
| Hillstrom, độ nhạy chi phí ở trần liên hệ 20% | M01 có tỷ số chi phí/giá trị conversion hòa vốn ước lượng **0,01084** ở Mens, **0,00714** ở Womens | [Chi phí và tỷ lệ liên hệ](reports/decision_sensitivity/REPORT.md) |
| Temporal lab mô phỏng, liên hệ 20% | Giá trị thật trong simulator: risk-HGB **−2.813**, S-HGB **+1.133**, oracle-value **+5.815** đơn vị | [Temporal lab](reports/temporal_lab/TEMPORAL_LAB_REPORT.md) |

Các kết quả Hillstrom và Lenta là phân tích development; biến thiên giữa fold không phải khoảng tin cậy tổng thể. Orange còn vấn đề về cơ chế phân bổ và ít sự kiện. [Báo cáo kết quả](docs/vi/RESULTS.md) giải thích thiết kế và đơn vị đo của từng bảng.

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

Lần chạy quick kiểm tra pipeline với ngân sách tìm kiếm nhỏ hơn benchmark đầy đủ. Xem [hướng dẫn sử dụng](docs/vi/USAGE.md) cho CSV, batch và kiểm tra gói xuất.

## Chấm CSV theo quyết định confirmation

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

API: **`POST /v2/uplift/allocate`**. [Hướng dẫn và schema](docs/vi/ALLOCATION_METHODS.md) mô tả dữ liệu riêng của campaign. Công cụ tối ưu theo các ước lượng do người dùng cung cấp; output không phải lợi nhuận campaign đã đo.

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

[Hướng dẫn tái lập](docs/vi/REPRODUCIBILITY.md) mô tả môi trường, dữ liệu và đối chiếu output. [Giao thức độ nhạy](docs/vi/DECISION_SENSITIVITY_PROTOCOL.md) cố định learner, fold và lưới chi phí trước khi sinh báo cáo.

## Cấu trúc dự án

```text
src/telco_churn/
  api.py, planner/              API và Campaign Planner
  dashboard.py, webui/          Research Console
  criteo_data.py                Chia nhóm và kiểm tra dữ liệu Criteo
  cost_aware_benchmark.py       Huấn luyện, khóa quy tắc và confirmation
  criteo_expanded.py            So sánh mở rộng với R/X-learner
  frozen_policy.py              Khoảng tin cậy cho quy tắc đã khóa
  criteo_scoring.py             Chấm CSV theo quyết định đã ghi nhận
  value_allocation.py           Phân bổ dưới trần tiền và số lượt
artifacts/benchmarks/           Model bundle và model card Criteo
configs/, data/                 Hợp đồng dữ liệu và manifest chia tập
examples/                       CSV và request API mẫu
docs/                           Phương pháp, kết quả, sử dụng và tái lập
reports/                        Báo cáo, bảng số liệu và manifest lần chạy
scripts/, tests/                Lệnh tái lập và kiểm chứng phần mềm
kaggle/                         Bộ chạy Criteo GPU và Lenta CPU
locks/, notebooks/, sql/        Môi trường, phân tích và truy vấn dữ liệu
```

Chi tiết module nằm trong [bản đồ mã nguồn](docs/vi/CODE_MAP.md). Dữ liệu và phương pháp bên ngoài được dẫn nguồn tại [data card](docs/vi/DATA_CARD.md), [Orange data card](docs/vi/ORANGE_UPLIFT_DATA_CARD.md) và [tài liệu tham khảo](docs/vi/RELATED_WORK.md).

**Tác giả:** [ThanhDatVN](https://github.com/ThanhDatVN).

Thông tin trích dẫn phần mềm: [CITATION.cff](CITATION.cff).
