# Reproducibility

**English** | [Tiếng Việt](vi/REPRODUCIBILITY.md)

## Environment

Use a Python 3.11 or 3.12 virtual environment from the repository root. Install with `python -m pip install -e ".[dev]"`. Scripts use the active environment's interpreter.

`pyproject.toml` declares supported version ranges. `locks/research.lock.txt` is a historical research snapshot checked separately with Python 3.11:

```powershell
python -m pip install -r locks/research.lock.txt
python -m pip install -e . --no-deps
python -m telco_churn.environment --lock locks/research.lock.txt --output runs/environment.json
```

Installing version ranges does not reproduce the exact snapshot. Run the `locked_environment` marker only after installing its lock. API and Console locks are used by the container configuration.

## Data

| Source | Command | Checks |
|---|---|---|
| IBM | `python -m telco_churn.data fetch` | SHA-256, schema, identifiers |
| Orange | `python -m telco_churn.orange_data --help` | OpenML 45580, checksum, schema |
| Hillstrom | `python -m telco_churn.hillstrom_data fetch` | SHA-256, hashed split |
| Lenta | `python -m telco_churn.lenta_data --help` | SHA-256, schema, split |
| Criteo | `python -m telco_churn.criteo_data --fetch --output data/processed/criteo-v2.1` | Source SHA-256, feature groups, roles, pandas version; requires the `research` extra |

Loaders place raw files in `data/raw/`; the repository stores manifests and validation code. Hillstrom roles are assigned before development outcomes are accessed, and its published comparisons use development only. The two Criteo studies have separate confirmation results, opened after freezing selection.

## IBM benchmark

```powershell
python scripts/reproduce_benchmark.py --fetch --output runs/quick --model-dir runs/quick/model
python scripts/reproduce_benchmark.py --full --fetch --output runs/full --model-dir runs/full/model
```

Quick checks the workflow with a smaller search budget. Full follows the complete protocol. Each run creates `RUN_MANIFEST.json` with source, input, split, model, and report digests. Compare with the [original report](../reports/benchmark/BENCHMARK_REPORT.md) under the [reproduction protocol](FULL_BENCHMARK_REPRODUCTION_PROTOCOL_EN.md): identical champion/calibration choices, absolute AP/AUC/Brier differences at most 0.005, and 1,409 test rows.

## Policy analyses

```powershell
python -m telco_churn.hillstrom_data fetch
python -m telco_churn.decision_sensitivity --output runs/decision-sensitivity
```

Read the [protocol](DECISION_SENSITIVITY_PROTOCOL.md) and output `REPORT.md`. Outputs include fold values, summary tables, figures, and a manifest. Net values use conversion-equivalents without assigning an assumed currency to public data.

Historical studies have separate CLIs:

```powershell
python -m telco_churn.learner_comparison --help
python -m telco_churn.temporal_lab --help
python -m telco_churn.r1_repair --help
python -m telco_churn.research_runner --help
```

Find seeds, source digests, and configuration in manifests linked from the [report index](../reports/README.md). [Kaggle runners](../kaggle/README.md) cover Criteo GPU and Lenta CPU execution.

## Fixed rules and the Criteo benchmark

```powershell
python -m pip install -e ".[dev,research]"
python -m telco_churn.frozen_policy_validation --worlds 2000 --output runs/fixed-rule-validation
python -m telco_churn.criteo_data --fetch --output data/processed/criteo-v2.1
```

Criteo splitting groups identical `f0`–`f11` features; a group cannot cross data roles. The manifest records source checksums, role files, identifiers, and pandas version. Preparation does not summarize confirmation labels.

The [GPU runner guide](../kaggle/COST_AWARE.md) separates training, artifact retrieval, selection freezing, and confirmation commands. The [protocol](FROZEN_POLICY_PROTOCOL.md) fixes the separately threshold-optimized reference, costs, seeds, and two primary contrasts. Clopper–Pearson/Bonferroni intervals apply to frozen individual rules and do not replace the historical batch top-k evaluation.

The [expanded R/X study](../kaggle/EXPANDED.md) has its own [protocol](CRITEO_EXPANDED_PROTOCOL.md). Preparation preserves original training/validation groups, quarantines original confirmation, and partitions previously unused groups into additional development and fresh confirmation. `scripts/check_frozen_validation.py` checks validation decisions across training and receiving environments before opening fresh labels.

## Software checks

```powershell
python -m ruff check src tests scripts
python -m ruff format --check src tests scripts
python -m pytest -m "not locked_environment"
```

With the API running, check the browser workflow:

```powershell
python -m pip install -e ".[browser]"
python -m playwright install chromium
python scripts/browser_smoke.py --model runs/quick/model/champion.joblib
```

Write new runs under `runs/` for comparison with `reports/`. Digests identify exact artifacts; byte differences from serialization or metadata require metric and prediction comparisons too.

The README confirmation figure is rendered directly from the published `SELECTION.json` / `RESULT.json` pairs:

```powershell
python scripts/build_confirmation_figure.py
python scripts/check_docs.py
```

The renderer checks selection digests before plotting. [Figure metadata](assets/criteo-confirmation.json) stores source values and input, renderer, and PNG checksums. Rendering does not refit or reselect policies.

The [2026-12-23 validation record](../reports/verification/VALIDATION.md) stores test results, environment versions, and Chrome checks on the reproduced model.

The [Criteo/allocation verification record](../reports/verification/DECISION_SYSTEM_20261223.md) records 689 tests, both bundle replays, Research Console checks in Chrome, and two-budget fixtures. These are software checks; confirmation results and identification assumptions are recorded separately.
