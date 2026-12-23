# Research runners

| Study | Runner | Inputs | Output |
|---|---|---|---|
| Criteo cost-aware policies | [GPU kit](COST_AWARE.md) | Feature-group-isolated train and validation; confirmation excluded | Frozen model bundle, validation selection, training times and environment |
| Expanded Criteo R/X | [Expanded GPU kit](EXPANDED.md) | Expanded development; original confirmation quarantined | Nine recipes and a fresh confirmation decision |
| Lenta nested learner comparison | `full_lenta_cpu.ipynb`, `run_learner.py` | Pinned Lenta development; original confirmation excluded | Three outer-fold comparisons and provenance manifest |

Both kits use private inputs and private notebooks/scripts. Authentication stays in the local Kaggle CLI configuration or environment. Credentials are excluded from the input bundles.

## Lenta CPU comparison

This extends the archived [60,000-row development comparison](../reports/v4/learner_comparison/LEARNER_REPORT.md) to all 549,867 development rows. The full fit has not been executed. Its propensity `e=0.75` remains a working assumption rather than a logged randomizer probability.

Fetch the raw files through the project loaders, then build the wheel and bundle:

```powershell
python -m pip wheel . --no-deps --wheel-dir dist
python kaggle/build_bundle.py --wheel dist/telcochurn_decision_system-0.1.0-py3-none-any.whl
```

The builder checks both raw checksums and the frozen learner source inside the wheel. Upload the generated ZIP as a private Kaggle Dataset. Open `full_lenta_cpu.ipynb`, attach the Dataset and choose CPU. The logistic/Ridge pipeline does not use GPU acceleration.

The notebook runs a label-free preflight, then writes `/kaggle/working/r4_full_lenta/`. Download that directory and verify it:

```powershell
python kaggle/verify_return.py runs/full-lenta --study full-lenta
```

Keep `RUN_MANIFEST.json`, `lenta_sms.json` and the notebook execution log together. The verifier checks role and source hashes, all outer folds and the output digest. A failed or interrupted fit remains a failed or incomplete run; use a new directory for a retry.

## Reproduce the archived development run

```powershell
python kaggle/run_learner.py preflight --study local-reproduction --input-root . --output runs/learner-preflight
python kaggle/run_learner.py run --study local-reproduction --input-root . --output runs/learner-reproduction
```

The [recorded reproduction](../reports/v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md) documents the comparison with the original result. See [Kaggle's CLI documentation](https://github.com/Kaggle/kaggle-cli/tree/main/docs) for private datasets, execution status and artifact downloads.
