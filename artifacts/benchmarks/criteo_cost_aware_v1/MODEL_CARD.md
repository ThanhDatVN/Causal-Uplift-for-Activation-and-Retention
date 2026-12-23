# Criteo fixed-rule benchmark bundle

This 1.4 MB bundle contains five declared model recipes, including three-seed S/T-CatBoost ensembles. The [confirmation decision](../../../reports/criteo_cost_aware/REPORT.md) is **NO_PROMOTION**: CSV scoring retains the control-outcome Logistic reference with its validation-frozen threshold. The challenger is not selected for use by the scoring command.

Inputs are anonymous Criteo `f0` through `f11`, cast to float32. The reference score is an outcome ranking, not an individual treatment-effect estimate. The frozen threshold targets 10% on validation; a new cohort exceeding the 20% contact envelope is rejected rather than silently truncated.

Training used 2,098,237 rows; threshold selection used 838,977 separate rows. Confirmation evaluated 3,142,412 rows once. Feature-identical groups do not cross roles. The [selection record](SELECTION.json) contains the model digest, recipes' validation results, package versions and data provenance. [Execution history](../../../reports/criteo_cost_aware/EXECUTION.json) records the artifact-transfer recovery before confirmation.

Run from the repository root:

```powershell
python -m telco_churn.cost_aware_benchmark score --frozen artifacts/benchmarks/criteo_cost_aware_v1 --decision reports/criteo_cost_aware/RESULT.json --input examples/criteo_snapshot.csv --output runs/criteo-decisions.csv
```

The CSV and `.metadata.json` record identifiers, decisions, the selected policy role, score kind and artifact/input/output digests. Identifiers retain leading zeros. This bundle uses Criteo's anonymized feature space; it is separate from the IBM Telco model and does not provide a mapping to telecom customer attributes.

Data source: [Criteo Uplift v2.1](https://huggingface.co/datasets/criteo/criteo-uplift), Diemert et al., *A Large Scale Benchmark for Uplift Modeling*, AdKDD 2018. Criteo's release describes nonuniform privacy subsampling. Benchmark estimates remain conditional on the released-data identification assumptions.

The bundle and the derived [example snapshot](../../../examples/criteo_snapshot.csv) are provided under [CC-BY-NC-SA-4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The example contains the first 200 validation feature rows with new demonstration identifiers; outcome, assignment and exposure columns are removed. Source-code licensing is separate from this artifact notice.
