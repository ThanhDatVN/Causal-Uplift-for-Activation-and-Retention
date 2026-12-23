# Causal Uplift for Activation & Retention

**English** | [Tiếng Việt](README.vi.md)

[![CI](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/actions/workflows/ci.yml/badge.svg)](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/FastAPI-campaign%20planner-009688?logo=fastapi&logoColor=white)](docs/USAGE.md)

**Evaluate customer contact policies and allocate campaign budgets from data.** This repository combines a churn prediction benchmark, uplift studies with separate confirmation cohorts, heterogeneous-cost allocation, CSV/API workflows, and a research console.

[Usage](docs/USAGE.md) · [Methods](docs/METHODS.md) · [Results](docs/RESULTS.md) · [Reproducibility](docs/REPRODUCIBILITY.md) · [Code map](docs/CODE_MAP.md)

## Components

| Component | Input | Output |
|---|---|---|
| Churn prediction and Campaign Planner | IBM customer snapshots, economic assumptions, contact eligibility | Churn scores, scenario-based plans, CSV exports, replay packets |
| Uplift policy evaluation | Treatment/outcome data with training, validation, and confirmation roles | Reference comparisons, confidence intervals, recorded policy decisions |
| Budget allocation | Estimated treatment effects, outcome values, individual contact costs | Plans satisfying monetary and contact limits, solver status, optimality gap |

Churn scores predict the label in the IBM sample. Uplift estimates describe differences between treatment and control under each dataset's identification assumptions. Monetary values in the Planner depend on user-supplied economic assumptions.

```mermaid
flowchart TB
    subgraph Research[Criteo policy evaluation]
        A[Data and feature groups] --> B[Training: fit models]
        B --> C[Validation: select model family and threshold]
        C --> D[Freeze selection and model digest]
        D --> E[Confirmation: compare fixed rules]
        E --> F[Recorded decision and CSV scoring]
    end
    subgraph Allocation[Allocation for a separate campaign]
        G[User-supplied treatment effect estimates] --> H[Individual outcome values and costs]
        H --> I[Optimize under money and contact limits]
        I --> J[Contact list, solver gap, metadata]
    end
```

IBM snapshots, anonymized Criteo features, and allocation inputs have separate schemas, described in the [usage guide](docs/USAGE.md).

## Primary confirmation results

Both Criteo studies selected the model and threshold on validation before reading confirmation outcomes. The reference is control-Logistic with its own validation-optimized threshold. At contact-cost/conversion-value ratio **`c/m = 0.001`**:

| Study | Confirmation rows | Frozen challenger | Net difference / 1,000 versus reference | Simultaneous 95% interval |
|---|---:|---|---:|---:|
| [Initial, 5 recipes](reports/criteo_cost_aware/REPORT.md) | 3,142,412 | T-Logistic | −0.003 | [−0.129, +0.122] |
| [Expanded, 9 recipes including R/X-learners](reports/criteo_expanded/REPORT.md) | 3,557,419 fresh | S-CatBoost | +0.027 | [−0.046, +0.100] |

![Challenger-reference net contrasts on two Criteo confirmation cohorts](docs/assets/criteo-confirmation.png)

**Both studies retain `NO_PROMOTION`.** Promotion requires positive lower bounds for both primary contrasts, a point improvement of at least +0.1 net/1,000 over the reference, and the contact-cap check. In the initial study, T-Logistic contacted 5.01% versus the reference's 10.01%; no noninferiority test establishes equal effectiveness.

Net value is measured in conversion-equivalents per **entire eligible cohort**, after contact costs. Clopper–Pearson/Bonferroni intervals share family-wise 95% coverage across the two primary contrasts **within each study**. Criteo pools experiments and applies nonuniform privacy subsampling; causal interpretation is conditional on IID and exchangeability assumptions for the released data. The confirmation cohorts differ, so absolute values across studies are not a learning curve. [Methods](docs/METHODS.md) · [Full results](docs/RESULTS.md) · [Figure data](docs/assets/criteo-confirmation.json).

## Additional benchmarks

| Analysis | Result | Report |
|---|---|---|
| IBM Telco, 1,409 test customers | Logistic: AP **0.6396**, ROC-AUC **0.8499**, Brier **0.1345** | [Benchmark](reports/benchmark/BENCHMARK_REPORT.md) |
| Development model selection | CatBoost improved repeated-CV AP by **0.0088** over Logistic, below the declared **0.010** replacement threshold | [Model table](reports/benchmark/benchmark_table.csv) |
| Orange, locked policy | DR uplift among contacted customers **+3.331 percentage points**, 95% CI **[−1.507, +8.269]**; **`NO_LAUNCH`** | [Decision](reports/uplift/locked_policy_decision.json) |
| Hillstrom, nested development | Selected recipe versus M01: **−1.373** conversions/1,000 for Mens, **+0.681** for Womens | [Learner comparison](reports/v4/learner_comparison/LEARNER_REPORT.md) |
| Lenta, 60,000-row development sample | Selected recipe versus M01: **+1.389** conversions/1,000; propensity **0.75 is assumed** | [Learner comparison](reports/v4/learner_comparison/LEARNER_REPORT.md) |
| Hillstrom cost sensitivity, 20% contact cap | M01 estimated break-even cost/value ratio: **0.01084** for Mens, **0.00714** for Womens | [Cost and capacity](reports/decision_sensitivity/REPORT.md) |
| Simulated temporal lab, 20% contact rate | Simulator truth: risk-HGB **−2,813**, S-HGB **+1,133**, oracle-value **+5,815** units | [Temporal lab](reports/temporal_lab/TEMPORAL_LAB_REPORT.md) |

Hillstrom and Lenta results are development analyses; fold variation is not a population confidence interval. Orange has assignment-design concerns and few selected control events. The [results guide](docs/RESULTS.md) explains each design and measurement unit.

## Campaign Planner

Upload a customer snapshot, adjust economic assumptions, inspect contact limits, and review why each customer was selected or skipped. Export the plan as CSV and a replay packet tied to the model bundle.

![Campaign Planner using synthetic customer records](docs/assets/planner.png)

## Run the application

Use Python **3.11 or 3.12** from the repository root. PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python scripts/reproduce_benchmark.py --fetch --output runs/quick --model-dir runs/quick/model
$env:TELCO_MODEL_PATH = "runs/quick/model/champion.joblib"
python -m uvicorn telco_churn.api:app --host 127.0.0.1 --port 8000
```

On Linux/macOS, activate with `source .venv/bin/activate` and set `export TELCO_MODEL_PATH=runs/quick/model/champion.joblib`.

- **Campaign Planner:** <http://127.0.0.1:8000/planner/> — upload CSV, set contact fraction, costs, and cooldown; export decisions and audit records.
- **API:** <http://127.0.0.1:8000/docs> — interactive schemas and `/v2` endpoints.
- **Research Console:** run `python -m telco_churn.dashboard`, then open <http://127.0.0.1:8050> to inspect saved reports.

The quick run checks the pipeline with a smaller search budget than the full benchmark. See [usage](docs/USAGE.md) for CSV, batch scoring, and replay.

## Score CSV using the confirmation decision

The [Criteo model bundle](artifacts/benchmarks/criteo_cost_aware_v1/MODEL_CARD.md) and example CSV run on CPU:

```powershell
python -m telco_churn.cost_aware_benchmark score --frozen artifacts/benchmarks/criteo_cost_aware_v1 --decision reports/criteo_cost_aware/RESULT.json --input examples/criteo_snapshot.csv --output runs/criteo-decisions.csv
```

The command retains the reference under `NO_PROMOTION`, preserves leading-zero identifiers, and exports decisions with threshold/checksum metadata. This bundle requires Criteo features `f0`–`f11`; the IBM Planner has a separate schema. The [training and reproduction guide](kaggle/COST_AWARE.md) covers data roles, GPU execution, and confirmation.

For the [expanded bundle](artifacts/benchmarks/criteo_expanded_v1/MODEL_CARD.md), use `--frozen artifacts/benchmarks/criteo_expanded_v1` and `--decision reports/criteo_expanded/RESULT.json`. The [R/X protocol](docs/CRITEO_EXPANDED_PROTOCOL.md) and [runner](kaggle/EXPANDED.md) document the fresh cohort and quarantine of the original confirmation data.

## Allocate with individual contact costs

Supply incremental probabilities for a desirable outcome, outcome values, contact costs, and eligibility. SciPy/HiGHS maximizes estimated net value under **both monetary and contact limits**, reporting spending, solver gap, and reproduction metadata.

```powershell
python -m telco_churn.value_allocation --input examples/value_allocation.csv --output runs/value-plan.csv --budget-minor 5000 --max-contacts 3 --effect-source illustrative_scenario
```

API: **`POST /v2/uplift/allocate`**. The [allocation guide and schema](docs/ALLOCATION_METHODS.md) describe campaign-specific inputs. Optimization uses the supplied estimates; exported net value is not measured campaign profit.

## Reproduce experiments

```powershell
# Full benchmark on the fixed IBM split
python scripts/reproduce_benchmark.py --full --fetch --output runs/benchmark --model-dir runs/benchmark/model

# Cost and contact-rate sensitivity on Hillstrom development data
python -m telco_churn.hillstrom_data fetch
python -m telco_churn.decision_sensitivity --output runs/decision-sensitivity

# Code and computational checks
python -m ruff check src tests scripts
python -m pytest -m "not locked_environment"
```

The [reproduction guide](docs/REPRODUCIBILITY.md) covers environments, data, and output comparisons. The [sensitivity protocol](docs/DECISION_SENSITIVITY_PROTOCOL.md) fixes learners, folds, and the cost grid before report generation.

## Repository structure

```text
src/telco_churn/
  api.py, planner/              API and Campaign Planner
  dashboard.py, webui/          Research Console
  criteo_data.py                Criteo data roles and validation
  cost_aware_benchmark.py       Training, rule freezing, confirmation
  criteo_expanded.py            Expanded R/X-learner comparison
  frozen_policy.py              Confidence intervals for fixed rules
  criteo_scoring.py             CSV scoring using the recorded decision
  value_allocation.py           Monetary and contact budget allocation
artifacts/benchmarks/           Criteo model bundles and model cards
configs/, data/                 Data contracts and split manifests
examples/                       Example CSV inputs and API requests
docs/                           Methods, results, usage, reproduction
docs/vi/, README.vi.md          Separate Vietnamese documentation
reports/                        Reports, tables, run manifests
scripts/, tests/                Reproduction and software checks
kaggle/                         Criteo GPU and Lenta CPU runners
locks/, notebooks/, sql/        Environments, analyses, data queries
```

See the [code map](docs/CODE_MAP.md) for modules. External data and methods are attributed in the [data card](docs/DATA_CARD.md), [Orange data card](docs/ORANGE_UPLIFT_DATA_CARD.md), and [references](docs/RELATED_WORK.md).

**Author:** [ThanhDatVN](https://github.com/ThanhDatVN).

Software citation metadata: [CITATION.cff](CITATION.cff).
