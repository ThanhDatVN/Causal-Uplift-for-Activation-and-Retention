# References and implementation links

**English** | [Tiếng Việt](vi/RELATED_WORK.md)

| Method / dataset | Reference | Use in this repository |
|---|---|---|
| CATE meta-learners | Künzel, Sekhon, Bickel & Yu, [Meta-learners for Estimating Heterogeneous Treatment Effects using Machine Learning](https://arxiv.org/abs/1706.03461) | S/T/X-learners in `uplift.py`; S/T recipes in `candidates.py` |
| Residual learning | Nie & Wager, [Quasi-Oracle Estimation of Heterogeneous Treatment Effects](https://arxiv.org/abs/1712.04912) | R-learner in `uplift.py` |
| Doubly robust CATE | Kennedy, [Towards optimal doubly robust estimation of heterogeneous causal effects](https://arxiv.org/abs/2004.14497) | Cross-fitted pseudo-outcomes and final-stage learners |
| Preprocessing and leakage | scikit-learn, [Common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) | Imputers, scalers, and encoders fit only the training side of each pipeline |
| Hillstrom campaign | Kevin Hillstrom, [MineThatData E-Mail Analytics Challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) | Mens/No Email and Womens/No Email; two-week conversion |
| Orange campaign | Verhelst, Mercier, Shrestha & Bontempi, [A churn prediction dataset from the telecom sector: a new benchmark for uplift modeling](https://arxiv.org/abs/2312.07206), [OpenML 45580](https://www.openml.org/search?type=data&id=45580) | Churn uplift and pooled assignment audit |
| Lenta SMS | scikit-uplift, [fetch_lenta documentation](https://www.uplift-modeling.com/en/v0.4.0/api/datasets/fetch_lenta.html) | Development-sample replication; propensity 0.75 explicitly assumed |

Recipes implement and compare established methods. Paired AIPW in `policy_comparison.py` uses the same outcome scores for both policies, cancelling contributions where their decisions agree. This formula is not presented as a new estimator.

Coverage studies focus on rare events, unequal allocation, and batch top-k. A constant propensity in `(0,1)` can yield unequal arm sizes without a propensity tail approaching zero. Simulator skewness formulas diagnose the evaluated generator family; they are not general theorems for all campaign data. The [R1 report](../reports/v4/r1_repair_20261002/REPORT.md) retains failed cells and bounded-reference widths for comparison.

[Methods](METHODS.md) defines estimands and scores; [results](RESULTS.md) links quantitative claims to experiment outputs.
