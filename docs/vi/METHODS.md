# Phương pháp

[English](../METHODS.md) | **Tiếng Việt**

## Dữ liệu và đơn vị phân tích

| Nguồn | Đơn vị / kết quả | Vai trò |
|---|---|---|
| IBM Telco, 7.043 hàng | Khách hàng; nhãn `Churn` | Dự báo rủi ro trên snapshot |
| Orange/OpenML 45580, 11.896 hàng | Bản ghi khách hàng; churn và treatment | Uplift có điều kiện theo giả định phân bổ |
| Hillstrom, 64.000 hàng | Khách hàng; conversion hai tuần sau email | Mens/No Email và Womens/No Email riêng biệt |
| Lenta, 687.029 hàng nguồn | Khách hàng; phản hồi SMS | Exploratory trên mẫu development 60.000 hàng |
| Criteo Uplift v2.1, 13.979.592 hàng nguồn | Bản ghi ẩn danh; conversion chính, visit phụ | Hai nghiên cứu khóa chính sách trước confirmation, chia role theo nhóm đặc trưng |
| Temporal lab | Customer-month; churn mô phỏng | Kiểm tra chính sách khi biết truth và có drift |

Mỗi nhánh giữ nguyên nhãn, thời gian quan sát và đơn vị đo. Conversion sau email, phản hồi SMS và churn là các endpoint khác nhau; kết quả được báo cáo riêng theo nguồn.

## Dự báo rủi ro

IBM được chia development 5.634 hàng và frozen test 1.409 hàng theo manifest đã lưu. Imputation, scaling và one-hot encoding nằm trong pipeline, chỉ fit ở phía train của từng fold. `customerID` dùng để đối chiếu và chia tập.

So sánh Logistic L2, HistGradientBoosting và CatBoost bằng average precision (AP). Tìm kiếm siêu tham số và calibration dùng development; repeated CV 5 × 3 đo biến thiên theo fold. Mô hình phức tạp chỉ thay Logistic khi cải thiện AP development ít nhất 0,010. Calibration được chọn theo OOF Brier nếu AP không giảm quá 0,005.

`churn_risk_probability` dự báo nhãn trong mẫu IBM. Nguồn không có timestamp để xác nhận cửa sổ dự báo 30 ngày. Thay đổi feature rồi chấm lại điểm cho biết phản ứng của mô hình, không đo tác động của một ưu đãi.

## Uplift và giá trị chính sách

Với outcome có chiều lớn hơn là tốt hơn:

$$\tau(x)=\mathbb{E}[Y(1)-Y(0)\mid X=x].$$

Khi nhãn gốc là churn, chuyển về churn tránh được để giữ chiều diễn giải. Giả định nhận dạng gồm consistency, không có interference, covariate trước can thiệp và xác suất phân bổ phù hợp thiết kế. Treatment predictability là chẩn đoán trong dữ liệu đã gộp; audit này không tự xác minh toàn bộ thiết kế thử nghiệm.

Recipe trong [`candidates.py`](../../src/telco_churn/candidates.py):

| Recipe | Cách xếp hạng |
|---|---|
| M01 | Control-outcome Logistic |
| M02 | Control-outcome HistGradientBoosting |
| M03 | S-learner Logistic |
| M04 | S-learner HistGradientBoosting |
| M05 | T-learner Logistic |
| M06 | T-learner HistGradientBoosting |
| M07 | DR-learner, final stage Ridge |
| M08 | DR-learner, final stage HistGradientBoosting |

Benchmark Orange dùng tên riêng như `risk_logistic` và `s_hgb`; không quy đổi mã M theo tên của nhánh đó.

Outcome nuisance model chỉ fit train fold rồi dự báo evaluation fold. Với propensity $e_i$ và dự báo $\hat\mu_w(X_i)$, điểm incremental doubly robust là:

$$\hat\psi_i=\hat\mu_1(X_i)-\hat\mu_0(X_i)+\frac{W_i(Y_i-\hat\mu_1(X_i))}{e_i}-\frac{(1-W_i)(Y_i-\hat\mu_0(X_i))}{1-e_i}.$$

Giá trị incremental trên toàn cohort của chính sách $\pi$ là $n^{-1}\sum_i\pi_i\hat\psi_i$. So sánh hai chính sách dùng điểm ghép cặp $(\pi_{A,i}-\pi_{B,i})\hat\psi_i$ trên cùng hàng. Giá trị trên toàn cohort và uplift trung bình trong nhóm được liên hệ có mẫu số khác nhau; báo cáo ghi rõ convention.

Hillstrom dùng hashed split 80% development / 20% confirmation. Các so sánh công bố và thí nghiệm độ nhạy chỉ dùng development. Hai nhánh dùng chung No Email nên không phải hai dataset độc lập. Lenta sử dụng `e=0.75` như working assumption; repository không có log xác suất từ randomizer.

## Phân bổ và kinh tế

Trần liên hệ triển khai là $K=\lfloor b n\rfloor$. `allocate_batch` xếp score giảm dần, phá hòa bằng ID và có thể giữ slot trống khi giá trị không dương. Planner còn xét eligibility, cooldown và trần chi phí.

Giá trị theo kịch bản của planner được tính từ xác suất churn, save rate, doanh thu, gross margin, horizon và chi phí người dùng nhập. Các tham số này không phải treatment effect học từ IBM.

Thí nghiệm [độ nhạy chi phí](DECISION_SENSITIVITY_PROTOCOL.md) dùng conversion trên Hillstrom. Với giá trị mỗi conversion $m$, chi phí liên hệ $c$ và tỷ số $r=c/m$:

$$\hat V_{net}(\pi;r)=\frac1n\sum_i\pi_i\hat\psi_i-r\frac1n\sum_i\pi_i.$$

Điểm hòa vốn $r^*=\sum_i\pi_i\hat\psi_i/\sum_i\pi_i$ biểu thị tỷ số chi phí có thể chấp nhận theo estimate. Mỗi ô chi phí là một kịch bản của cùng chính sách.

## Kiểm tra độ tin cậy

Synthetic validity suite kiểm bias, coverage, false promotion và cấu trúc cluster trong cơ chế biết truth. R1 ghi nhận undercoverage ở 5/6 ô; bounded reference có coverage cao nhưng quá rộng để dùng như bằng chứng triển khai. Vì vậy kết quả CV được trình bày như phân tích development.

Kiểm thử vận hành xét schema, hard cap, row-key alignment, API/batch parity và replay. Chúng xác nhận hành vi phần mềm trong phạm vi đã kiểm tra.

## Criteo và quy tắc cá nhân cố định

[Giao thức Criteo](../FROZEN_POLICY_PROTOCOL.md) chia role theo hash của `f0`–`f11` đã chuẩn hóa float32. Nhóm có đặc trưng giống nhau giữ chung role. `treatment`, `conversion`, `visit`, `exposure` không đi vào feature. Mỗi model học trên train; lựa chọn family và ngưỡng chỉ dùng validation. Quy tắc áp dụng là `score > threshold`, có thể để trống lượt liên hệ; không xếp lại top-k trên confirmation.

[Nghiên cứu mở rộng](../CRITEO_EXPANDED_PROTOCOL.md) bổ sung dữ liệu development, cây sâu và R/X-learner. Toàn bộ 3.142.412 hàng confirmation ban đầu được cách ly; 3.557.419 hàng confirmation mới chỉ lấy từ các nhóm đặc trưng chưa dùng. [Selection ban đầu](../../reports/criteo_cost_aware/SELECTION.json) và [selection mở rộng](../../reports/criteo_expanded/SELECTION.json) ghi model digest, ngưỡng và môi trường trước khi đánh giá cohort tương ứng. Giá trị tuyệt đối giữa hai cohort không dùng làm learning curve.

Giá trị net dùng chênh lệch arm means của `policy × conversion` trừ `c/m × contact rate`, trên toàn bộ khách hàng đủ điều kiện. Phân bổ ngẫu nhiên xác suất không đổi và các khách hàng IID là các giả định của phép đánh giá; audit khả năng dự báo assignment chỉ là diagnostic.

Với hai quy tắc đã chốt, chia vùng bất đồng thành tác động hành động +1 và −1. Bốn xác suất biến cố nhị thức theo arm xác định reward contrast; hai xác suất bổ sung xác định chênh lệch chi phí. `frozen_policy.py` ghép khoảng Clopper–Pearson bằng Bonferroni, kể cả trường hợp không quan sát sự kiện. Hai đối chiếu chính chia sẻ mức family-wise 95%. [Kiểm định mô phỏng](../../reports/frozen_policy_validation/REPORT.md) công bố cả độ phủ và độ rộng; kết quả không chuyển sang batch top-k hoặc dữ liệu cluster.

Lệnh chấm CSV đọc quyết định confirmation: `NO_PROMOTION` giữ baseline, `BENCHMARK_RULE_QUALIFIED` dùng challenger. Output ghi rõ `outcome_ranking` hay `reward_difference`; điểm xếp hạng control không được gọi là treatment effect.

[Phân bổ theo giá trị](ALLOCATION_METHODS.md) nhận effect, giá trị và chi phí từng người. SciPy/HiGHS chọn biến liên hệ nhị phân, tối đa net ước lượng dưới trần tiền nguyên và số lượt. Chi phí, eligibility và số lượt được kiểm tra lại sau khi giải. Trạng thái optimal/incumbent cùng gap được xuất; ước lượng đầu vào và hiệu quả campaign là hai phần đánh giá riêng.
