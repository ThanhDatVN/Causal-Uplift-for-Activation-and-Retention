# Criteo cost-aware GPU runner

The [protocol](../docs/FROZEN_POLICY_PROTOCOL.md) fixes model families, seeds, validation thresholds, costs and the confirmation decision. Training compares control-outcome Logistic, T-Logistic, cross-fitted DR-Ridge, S-CatBoost and T-CatBoost. CatBoost uses one GPU; three seeds are averaged before threshold selection.

## Prepare and train

Use Python 3.11 or 3.12 from the repository root. Install the research extra, fetch the pinned Criteo file and prepare role-isolated Parquet files:

```powershell
python -m pip install -e ".[dev,research]"
python -m telco_churn.criteo_data --fetch --output data/processed/criteo-v2.1
python kaggle/build_cost_aware.py --owner YOUR_KAGGLE_USERNAME --data data/processed/criteo-v2.1 --output runs/criteo-kit
```

The kit copies only `train.parquet`, `validation.parquet` and the manifest into the dataset directory. The script embeds an explicit list of five Python modules; it never bundles the repository root or confirmation data. Numerical dependencies are pinned in [cost_aware.requirements.txt](cost_aware.requirements.txt).

After configuring the [Kaggle CLI](https://github.com/Kaggle/kaggle-cli/blob/main/docs/README.md), inspect available quota and upload privately:

```powershell
kaggle quota --format json
kaggle datasets create -p runs/criteo-kit/dataset --keep-tabular
kaggle datasets status YOUR_KAGGLE_USERNAME/criteo-fixed-rule-development-v1
```

Wait until the dataset is `ready`, then submit:

```powershell
kaggle kernels push -p runs/criteo-kit/kernel --timeout 3600 --accelerator NvidiaTeslaT4
kaggle kernels status YOUR_KAGGLE_USERNAME/criteo-cost-aware-gpu-v1
kaggle kernels logs YOUR_KAGGLE_USERNAME/criteo-cost-aware-gpu-v1
kaggle kernels output YOUR_KAGGLE_USERNAME/criteo-cost-aware-gpu-v1 -p runs/criteo-return
```

The output includes `frozen/SELECTION.json` and `frozen/policy_bundle.joblib`. Preserve the script version and execution log. The selection records the full validation grid, exact selected challenger/reference, model digest, fit times, package versions and a training-only assignment diagnostic. Confirmation data are never opened by this command.

CPU execution uses the same statistical recipes, with a different CatBoost backend:

```powershell
python -m telco_churn.cost_aware_benchmark train --data data/processed/criteo-v2.1 --output runs/criteo-cpu --device CPU
```

## Confirm the frozen selection

Evaluate only after preserving the selection record. This command writes an opening marker before reading confirmation outcomes. It refuses changed source, model or confirmation-file digests. Use a fresh output directory and retain failed attempts.

```powershell
python -m telco_churn.cost_aware_benchmark confirm --data data/processed/criteo-v2.1 --frozen runs/criteo-return/frozen --output runs/criteo-confirmation
```

`RESULT.json` reports two multiplicity-adjusted primary contrasts, the contact-cap check and descriptive cost tables. `NO_PROMOTION` retains the reference decision. The anonymized benchmark and its released-data assumptions do not establish effectiveness on a different customer population.

## Score a compatible snapshot

Input CSV requires unique `unit_id` and finite `f0` through `f11`. Scoring reads the matching confirmation decision: `NO_PROMOTION` retains the reference; `BENCHMARK_RULE_QUALIFIED` uses the challenger. It uses the frozen individual threshold and rejects a cohort exceeding the 20% contact cap. It does not silently switch to batch top-k.

```powershell
python -m telco_churn.cost_aware_benchmark score --frozen runs/criteo-return/frozen --decision runs/criteo-confirmation/RESULT.json --input snapshot.csv --output decisions.csv
```

The output contains identifiers, scores and contact decisions. A sidecar metadata JSON records the retained policy, score kind and model/input/output digests. Identifiers preserve leading zeros. Criteo's feature mapping is anonymized; this model is for compatible benchmark data. The IBM Campaign Planner has its own schema and scenario-based economics.

The [published bundle](../artifacts/benchmarks/criteo_cost_aware_v1/MODEL_CARD.md) can score the example immediately on CPU. Its original training/confirmation source is commit `381106be4f083a563380cc1b7581a8925d535bf4`; later scoring-interface changes do not alter that archived result. Exact archived confirmation requires that checkout because the confirmation command checks source digests. A new training run uses the current checkout and must keep its own source and selection together.
