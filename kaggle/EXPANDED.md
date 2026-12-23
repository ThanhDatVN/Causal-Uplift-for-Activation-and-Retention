# Expanded Criteo R/X comparison

The [follow-up protocol](../docs/CRITEO_EXPANDED_PROTOCOL.md) adds training data, deeper S/T-CatBoost models and R/X-learners. Original confirmation groups are quarantined. Only previously unused groups can enter the fresh confirmation role.

```mermaid
flowchart LR
    A[Original train and validation] --> D[Expanded development]
    B[Previously unused groups] --> H[Third feature-group hash]
    H --> D
    H --> F[Fresh confirmation: 3.56M]
    C[Original confirmation: 3.14M] --> Q[Quarantined]
    D --> M[Nine recipes]
    M --> S[Freeze challenger and reference]
    S --> E[Two primary contrasts]
    F --> E
```

## Prepare and train

First prepare the original role manifest as described in the [initial runner](COST_AWARE.md). Then:

```powershell
python -m telco_churn.criteo_expanded_data --output data/processed/criteo-expanded-v1
python kaggle/build_cost_aware.py --expanded --owner YOUR_KAGGLE_USERNAME --data data/processed/criteo-expanded-v1 --output runs/expanded-kit
```

The builder uploads only train, validation and the manifest. Follow the initial runner's private dataset and GPU steps, using dataset slug `criteo-expanded-development-v1` and kernel slug `criteo-expanded-gpu-v1`. Numerical dependencies stay pinned in `cost_aware.requirements.txt`.

For a local GPU:

```powershell
python -m telco_churn.criteo_expanded train --data data/processed/criteo-expanded-v1 --output runs/expanded-frozen --device GPU
```

The output retains the five-recipe `base_stage/`, then writes the complete nine-recipe bundle and selection. The final selection, rather than the intermediate base stage, is frozen before confirmation. Source and dependency digests are checked again when evaluating the fresh cohort.

## Fresh confirmation

Preserve the returned `SELECTION.json`, model bundle and execution log before running:

```powershell
python scripts/check_frozen_validation.py --data data/processed/criteo-expanded-v1 --frozen runs/expanded-frozen --output runs/expanded-interop.json
python -m telco_churn.criteo_expanded confirm --data data/processed/criteo-expanded-v1 --frozen runs/expanded-frozen --output runs/expanded-confirmation
python scripts/report_cost_aware.py --frozen runs/expanded-frozen --confirmation runs/expanded-confirmation --output runs/expanded-report
```

The evaluator writes an opening record before loading fresh outcomes, keeps two multiplicity-adjusted primary contrasts, and reports the predeclared secondary visit readout. Every role and attempt remains distinct from the first study. Training on a different GPU can change tree artifacts; exact confirmation replay requires the frozen model and the source revision in its selection record.

The interoperability check reads validation only and requires the two frozen rules to reproduce their training-environment contact counts and net values before confirmation is opened.

## Apply the recorded decision

```powershell
python -m telco_churn.cost_aware_benchmark score --frozen runs/expanded-frozen --decision runs/expanded-confirmation/RESULT.json --input snapshot.csv --output decisions.csv
```

The same CSV schema, contact-cap check and metadata apply. A `NO_PROMOTION` result retains the expanded-data control-Logistic reference. Confirmation results cannot choose a replacement model after seeing the outcomes.
