# Kết quả thực nghiệm

[English](../RESULTS.md) | **Tiếng Việt**

## Criteo: chính sách cố định có chi phí

Trên 2.098.237 hàng train và 838.977 hàng validation, so sánh control-Logistic, T-Logistic, DR-Ridge và S/T-CatBoost qua ba seed. Chọn family và ngưỡng trên validation, công bố [selection](../../reports/criteo_cost_aware/SELECTION.json), rồi mới đánh giá 3.142.412 hàng confirmation tách theo nhóm đặc trưng.

Ở `c/m=0,001`, T-Logistic chọn 157.570 lượt liên hệ (5,01%), net **+0,898/1.000** so với không liên hệ; khoảng đồng thời 95% **[+0,649; +1,148]**. Baseline control-Logistic tự tối ưu ngưỡng chọn 314.442 lượt (10,01%), net **+0,901/1.000**. Chênh lệch challenger–baseline là **−0,003/1.000**, khoảng **[−0,129; +0,122]**. Quyết định giữ **`NO_PROMOTION`**.

Giảm gần một nửa số lượt liên hệ với giá trị quan sát gần bằng nhau là một đánh đổi vận hành, chưa phải bằng chứng noninferiority hay ưu thế thống kê. S/T-CatBoost không đạt điều kiện thay thế đã định trước. Xem [toàn bộ recipe, đồ thị chi phí và lịch sử thực thi](../../reports/criteo_cost_aware/REPORT.md). Dữ liệu được subsample không đồng nhất cho riêng tư; diễn giải causal có điều kiện trên các giả định của bản benchmark được phát hành.

![Hai đối chiếu confirmation Criteo](../../reports/criteo_cost_aware/primary_contrasts.png)

Đợt [mở rộng](../../reports/criteo_expanded/REPORT.md) tăng train lên **5.257.767** hàng, validation **2.021.994**, bổ sung cây sâu và R/X-learner. Dành **3.557.419** hàng confirmation mới từ các nhóm chưa dùng; cách ly toàn bộ confirmation đầu. Validation chọn S-CatBoost depth 6/400; các cấu hình sâu, R/X không được thay thế sau khi nhìn confirmation.

Trên cohort mới, S-CatBoost đạt net **+1,018/1.000**, reference **+0,991/1.000**. Chênh lệch **+0,027**, khoảng đồng thời 95% **[−0,046; +0,100]** không đạt điều kiện thay thế. Quyết định tiếp tục là **`NO_PROMOTION`**. Đây là so sánh trong từng cohort; giá trị tuyệt đối giữa hai đợt không phải learning curve vì confirmation khác nhau. Tất cả chín recipe và 324 ô chi phí được giữ trong báo cáo.

## IBM: dự báo rủi ro

Kết quả trên cùng frozen test 1.409 hàng:

| Mô hình | AP | ROC-AUC | Brier | AP repeated CV, mean ± SD |
|---|---:|---:|---:|---:|
| Prior baseline | 0,2654 | 0,5000 | 0,1950 | 0,2654 ± 0,0001 |
| Logistic L2 | 0,6396 | 0,8499 | 0,1345 | 0,6592 ± 0,0243 |
| HistGradientBoosting | 0,6646 | 0,8547 | 0,1328 | 0,6659 ± 0,0302 |
| CatBoost | 0,6766 | 0,8557 | 0,1315 | 0,6680 ± 0,0269 |

Nguồn: [bảng benchmark](../../reports/benchmark/benchmark_table.csv). Logistic được giữ theo ngưỡng thay thế development 0,010 AP. Test score của CatBoost không được dùng để đổi quyết định sau khi nhìn test.

Ở diagnostic top 10%, 141 khách hàng chứa 101/374 nhãn churn: precision 71,63%, recall 27,01%, lift 2,70. Diagnostic dùng `ceil`; planner dùng hard cap `floor`, tương ứng 140 người ở cohort 1.409. Xem [budget metrics](../../reports/benchmark/budget_metrics.csv). Các số liệu đo khả năng xếp hạng nhãn churn trong sample.

![Calibration của benchmark IBM](../../reports/benchmark/figures/calibration_curve.png)

## Orange: quyết định chính sách

Chính sách `risk_logistic` và tỷ lệ liên hệ 30% được chọn trên development OOF, rồi đánh giá holdout. Uplift DR trong nhóm được chọn là **+0,03331**, CI 95% **[−0,01507; +0,08269]**. Nhóm control được chọn có 15 churn events, dưới ngưỡng hỗ trợ 20. Quyết định được lưu là **`no_launch`**.

[Audit phân bổ](../../reports/v4/assignment_audit.json) cho OOF treatment AUC khoảng 0,6355 và permutation p khoảng 0,0099 dưới pooled-IID null. Vì thiếu campaign ID để khôi phục thiết kế, các ước lượng causal giữ diễn giải có điều kiện. Xem [quyết định](../../reports/uplift/locked_policy_decision.json) và [data card](ORANGE_UPLIFT_DATA_CARD.md).

## Hillstrom và Lenta: so sánh learner

Nested comparison chọn M03/M05/M07 trên inner folds rồi đánh giá với M01 trên outer fold chưa dùng để fit:

| Nhánh development | Recipe chọn theo outer fold | Chênh lệch mean, conversion/1.000 | Khoảng giữa fold |
|---|---|---:|---:|
| Hillstrom Mens | M07, M03, M05 | −1,373 | −2,743 đến +0,379 |
| Hillstrom Womens | M03, M03, M03 | +0,681 | −0,155 đến +1,103 |
| Lenta SMS, 60.000 hàng | M07, M07, M03 | +1,389 | −0,195 đến +2,969 |

Nguồn: [learner report](../../reports/v4/learner_comparison/LEARNER_REPORT.md), [lần tái lập](../../reports/v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md). Khoảng là min/max ba fold, không phải population CI. Lenta dùng propensity giả định. Việc chọn learner cần xét giá trị chính sách và độ ổn định trên từng chiến dịch; số sự kiện không giải thích hết khác biệt giữa các nhánh.

## Độ nhạy chi phí và tỷ lệ liên hệ

[Thí nghiệm bổ sung](../../reports/decision_sensitivity/REPORT.md) đối chiếu M01, M03, M05, random và no-contact trên Hillstrom development với cùng fold. Báo cáo ghi conversion incremental/1.000, DR so với IPW, điểm hòa vốn chi phí và giá trị theo từng kịch bản. [Giao thức](DECISION_SENSITIVITY_PROTOCOL.md) mô tả lưới đánh giá. Đây là exploratory trên development đã được sử dụng.

Ở trần liên hệ 20%, M01 đạt điểm hòa vốn ước lượng `c/m=0,01084` ở Mens và `0,00714` ở Womens. Nếu mỗi liên hệ tốn 1% giá trị một conversion (`c/m=0,01`), net ước lượng lần lượt là **+0,168** và **−0,571 conversion-equivalent/1.000 khách hàng**. Khoảng net giữa fold đều qua 0. Kết quả cho thấy conversion tăng không tự bảo đảm đủ bù chi phí và cùng một ngân sách cần được đánh giá lại theo từng chiến dịch.

![Giá trị theo chi phí và tỷ lệ liên hệ](../../reports/decision_sensitivity/frontier.png)

## Temporal lab: chính sách sau drift

Ở tỷ lệ liên hệ 20%, simulator chọn 1.836 khách hàng mỗi chính sách:

| Chính sách | Giá trị thật trong simulator | Tỷ lệ liên hệ có CATE âm |
|---|---:|---:|
| Random | −7.624,00 | 62,96% |
| Risk-HGB | −2.813,34 | 40,47% |
| S-HGB | +1.133,39 | 25,76% |
| Oracle-value | +5.814,90 | 0,00% |
| No-contact | 0,00 | — |

Nguồn: [test policy truth](../../reports/temporal_lab/test_policy_truth.csv). Đây là một cơ chế drift do dự án thiết kế, giá trị theo đơn vị mô phỏng. Nó minh họa tác hại của phân bổ sai khi biết truth; không đo tiết kiệm của doanh nghiệp.

## Kiểm tra estimator

[R1 repair](../../reports/v4/r1_repair_20261002/REPORT.md) dùng 2.000 thế giới mỗi ô. Candidate coverage đạt 95,6% tại `F2_fixed_rare`; năm ô còn lại đạt 68,3%–89,3%. Bounded reference đạt 100% nhưng half-width khoảng 182–466 conversion/1.000. Kết quả giải thích vì sao bảng development không đi kèm khẳng định chính sách đã được xác nhận độc lập.

[Kiểm định chính sách cố định](../../reports/frozen_policy_validation/REPORT.md) dùng một phương pháp riêng: ghép khoảng nhị thức Clopper–Pearson bằng Bonferroni, áp dụng cho quy tắc cá nhân đã chốt và khách hàng IID với phân bổ ngẫu nhiên xác suất không đổi. Cả sáu thiết kế × 2.000 thế giới đều có coverage 100%, Wilson lower 99,81%. Ở hai thiết kế ít sự kiện và lệch phân bổ, normal reference chỉ đạt 82,2% và 80,4%. Khoảng mới bảo thủ: độ rộng trung bình từ 35,97 đến 570,67 conversion-equivalent/1.000 trong các thiết kế này. Kết quả không thay đổi trạng thái của bộ R1 cũ và không áp dụng cho batch top-k.
