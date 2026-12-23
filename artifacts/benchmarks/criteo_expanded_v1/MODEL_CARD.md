# Expanded Criteo benchmark bundle

This bundle contains the nine declared recipes from the [expanded-data study](../../../reports/criteo_expanded/REPORT.md): five original families, deeper S/T-CatBoost and R/X-CatBoost. Training used **5,257,767** rows and validation **2,021,994**. A fresh **3,557,419**-row confirmation excludes every original data role; the first study's **3,142,412** confirmation rows stay quarantined.

The result is **NO_PROMOTION**. Validation selected S-CatBoost, but its fresh-confirmation improvement over the adaptive control-Logistic reference was **+0.027 net/1,000**, simultaneous 95% interval **[−0.046, +0.100]**, below the declared replacement criterion. Scoring retains the expanded-data **control-Logistic reference** and its frozen threshold.

```powershell
python -m telco_churn.cost_aware_benchmark score --frozen artifacts/benchmarks/criteo_expanded_v1 --decision reports/criteo_expanded/RESULT.json --input examples/criteo_snapshot.csv --output runs/expanded-decisions.csv
```

The API-independent CPU command writes CSV decisions and metadata, preserves leading-zero identifiers and refuses a cohort exceeding the 20% contact cap. Reference scores are outcome rankings; they are not individual causal effects. Inputs must use the compatible anonymized `f0`–`f11` space. The IBM Campaign Planner uses a separate schema and model.

[SELECTION.json](SELECTION.json) records the bundle digest, source revision and dependency digests, all 54 validation rules, recipes, training times and versions. [Execution history](../../../reports/criteo_expanded/EXECUTION.json) and [validation interoperability](../../../reports/criteo_expanded/INTEROPERABILITY.json) preserve the operational checks. [The runner](../../../kaggle/EXPANDED.md) documents reproduction and fresh-cohort confirmation.

Source data: [Criteo Uplift v2.1](https://huggingface.co/datasets/criteo/criteo-uplift), Diemert et al., *A Large Scale Benchmark for Uplift Modeling*, AdKDD 2018. Source subsampling and pooled-design assumptions remain explicit in the report. This benchmark does not establish effectiveness on another customer population.

The bundle is provided under [CC-BY-NC-SA-4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Source-code licensing is separate from this artifact notice.
