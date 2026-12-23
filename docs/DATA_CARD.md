# Data card: IBM Telco Customer Churn

**English** | [Tiếng Việt](vi/DATA_CARD.md)

## Source

[IBM Telco Customer Churn CSV](https://github.com/IBM/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv), the 21-column version with 7,043 customers. The [IBM repository](https://github.com/IBM/telco-customer-churn-on-icp4d) includes Apache-2.0; this project records the downloaded file's source and checksum. Check the applicable source terms before redistributing data.

The [`data.py`](../src/telco_churn/data.py) loader verifies SHA-256 before use. Orange, Hillstrom, and Lenta have separate loaders and source terms; IBM's license does not apply to those datasets.

## Schema

| Group | Fields |
|---|---|
| ID | `customerID` |
| Numeric | `tenure`, `MonthlyCharges`, `TotalCharges` |
| Customer | `gender`, `SeniorCitizen`, `Partner`, `Dependents` |
| Service | `PhoneService`, `MultipleLines`, `InternetService`, `OnlineSecurity`, `OnlineBackup`, `DeviceProtection`, `TechSupport`, `StreamingTV`, `StreamingMovies` |
| Billing / contract | `Contract`, `PaperlessBilling`, `PaymentMethod` |
| Target | `Churn` (`Yes` / `No`) |

Churn prevalence is approximately 26.54%. Eleven `TotalCharges` entries are blank, all with `tenure=0`; rows are retained and imputed to zero inside the pipeline. No duplicate customer identifiers were found in the verified file. See the [EDA](../reports/eda/EDA_REPORT.md) and [schema profile](../reports/eda/schema_profile.csv).

## Processing

1. Validate columns, labels, null/duplicate identifiers, and value domains.
2. Strip and parse `TotalCharges`; blanks outside the new-customer case fail validation.
3. Preserve structural categories `No phone service` and `No internet service`.
4. Split before fitting imputers, scalers, encoders, or models.
5. Use the frozen stratified [`split_manifest.csv`](../data/splits/split_manifest.csv).

## Observation timing

This illustrative snapshot lacks `snapshot_at`, feature timestamps, and event timestamps. Random splitting evaluates sample prediction rather than out-of-time performance. Application scores therefore have an unvalidated horizon.

The file has no offer assignment, delivery records, measured costs, or margins. IBM supports predictive benchmarking; campaign-effect analyses use separate treatment/outcome datasets. See [methods](METHODS.md).

```powershell
python -m telco_churn.data fetch
python -m telco_churn.eda
```

## Criteo Uplift v2.1

The [Criteo source](https://huggingface.co/datasets/criteo/criteo-uplift) contains 13,979,592 rows, 12 anonymized features, assignment, conversion, visit, and exposure fields. Compressed-file SHA-256: `2716e1bf0fd157a93b5bf86924d9088419dfbac2022c6cd90030220634f616dc`. The source states CC-BY-NC-SA-4.0 and nonuniform privacy subsampling; campaign identifiers and original design probabilities are unavailable.

The [frozen selection](../reports/criteo_cost_aware/SELECTION.json) records data roles and hashes. Models use only `f0`–`f11`; exposure is post-treatment and cannot filter the cohort or become a feature. Conversion is the primary outcome. The [protocol](FROZEN_POLICY_PROTOCOL.md) and [report](../reports/criteo_cost_aware/REPORT.md) state the benchmark's interpretation assumptions.
