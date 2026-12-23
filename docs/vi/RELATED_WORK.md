# Tài liệu tham khảo và liên hệ với mã nguồn

[English](../RELATED_WORK.md) | **Tiếng Việt**

| Phương pháp | Tài liệu | Áp dụng trong dự án |
|---|---|---|
| Meta-learners cho CATE | Künzel, Sekhon, Bickel & Yu, [Meta-learners for Estimating Heterogeneous Treatment Effects using Machine Learning](https://arxiv.org/abs/1706.03461) | S/T/X learner trong `uplift.py`; các recipe S/T trong `candidates.py` |
| Residual learning | Nie & Wager, [Quasi-Oracle Estimation of Heterogeneous Treatment Effects](https://arxiv.org/abs/1712.04912) | R-learner trong `uplift.py` |
| Doubly robust CATE | Kennedy, [Towards optimal doubly robust estimation of heterogeneous causal effects](https://arxiv.org/abs/2004.14497) | Cross-fitted pseudo-outcomes và final-stage learner |
| Preprocessing và leakage | scikit-learn, [Common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) | Mỗi imputer/scaler/encoder fit phía train trong pipeline |
| Hillstrom campaign | Kevin Hillstrom, [MineThatData E-Mail Analytics Challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) | Mens/No Email và Womens/No Email, conversion hai tuần |
| Orange campaign | Verhelst, Mercier, Shrestha & Bontempi, [A churn prediction dataset from the telecom sector: a new benchmark for uplift modeling](https://arxiv.org/abs/2312.07206), [OpenML 45580](https://www.openml.org/search?type=data&id=45580) | Churn uplift và pooled assignment audit |
| Lenta SMS | scikit-uplift, [fetch_lenta dataset documentation](https://www.uplift-modeling.com/en/v0.4.0/api/datasets/fetch_lenta.html) | Replication trên mẫu development; propensity 0,75 được khai báo là giả định |

Các recipe trong repository là triển khai và so sánh phương pháp đã có. Paired AIPW trong `policy_comparison.py` dùng cùng outcome scores cho hai chính sách để phần đóng góp trên vùng đồng thuận triệt tiêu. Công thức này không được xem là estimator mới của dự án.

Các nghiên cứu coverage tập trung vào sự kiện hiếm, phân bổ không cân bằng và batch top-k. Với propensity hằng số nằm trong `(0,1)`, mất cân bằng hai nhánh không tự đồng nghĩa với bài toán propensity có đuôi tiến về 0. Công thức skewness trong simulator là chẩn đoán cho họ generator đã xét; không phải định lý tổng quát cho mọi dữ liệu chiến dịch. [Kết quả R1](../../reports/v4/r1_repair_20261002/REPORT.md) giữ các ô không đạt và độ rộng bounded reference để đối chiếu.

[Phương pháp](METHODS.md) ghi estimand và score; [kết quả](RESULTS.md) liên kết từng số liệu tới output của thí nghiệm.
