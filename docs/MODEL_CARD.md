# Model card: IBM Telco churn risk

**English** | [Tiếng Việt](vi/MODEL_CARD.md)

## Pipeline

Logistic Regression L2 (`C=10`, `class_weight=None`) in a scikit-learn Pipeline: numeric imputation and standardization, categorical imputation, and one-hot encoding with unseen-category handling. The model uses 19 features; `customerID` identifies records and `Churn` is the label.

Development OOF Brier scores: raw Logistic 0.13567, sigmoid 0.13574, isotonic 0.13587. The pipeline retains raw probabilities. CatBoost has higher test AP, but its repeated-CV improvement over Logistic is 0.0088, below the 0.010 replacement threshold.

## Evaluation

| Property | Value |
|---|---|
| Development / frozen test | 5,634 / 1,409 customers |
| Split seed | `20260913` |
| Test AP | 0.6396006 |
| Test ROC-AUC | 0.8499160 |
| Test Brier | 0.1344623 |
| Repeated-CV AP | 0.6592456 ± 0.0243294 |
| Historical model-bundle label | `1.0.0` |

Sources: [benchmark](../reports/benchmark/BENCHMARK_REPORT.md), [metric table](../reports/benchmark/benchmark_table.csv), [metadata](../artifacts/models/model_metadata.json). The Python package is version `0.1.0`; bundle version is a separate field. Use manifest SHA-256 to identify exact bundles because multiple runs can share a version label.

The [full reproduction](../reports/v4/reproduced_full/RUN_MANIFEST.json) has bundle SHA-256 `289c7af82c574f23d92fe59d21197b76b6ee860b2b4a7c12fa0caf0de609e896`. The [benchmark comparison](../reports/verification/FULL_BENCHMARK_COMPARISON.md) records metric and prediction agreement with the original run.

## Scores and use

`/v2` and the Planner return `churn_risk_probability` with `horizon_status: unvalidated`. IBM is a static snapshot without timestamps to validate a 30-day prediction window. `/v1` retains the historical `risk_30d` field under the [migration contract](RISK_FIELD_MIGRATION_EN.md).

The Planner combines probabilities with user-supplied save rate, margin, horizon, and costs to calculate scenario value. Feature attribution explains model scores; what-if analysis describes score changes after modifying inputs. These calculations do not estimate offer effects from IBM data.

The model includes `gender` and `SeniorCitizen`; both are excluded from displayed reasons but can still affect scores. The benchmark includes a [variant without sensitive features](../reports/benchmark/benchmark_table.csv). Hiding reasons does not validate fairness.

## Reproduction

```powershell
python scripts/reproduce_benchmark.py --full --fetch --output runs/full --model-dir runs/full/model
```

[Methods](METHODS.md) describes selection and calibration; the [data card](DATA_CARD.md) records source, schema, and preprocessing.
