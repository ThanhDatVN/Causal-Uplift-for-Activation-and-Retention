# Code map

**English** | [Tiếng Việt](vi/CODE_MAP.md)

Modules in `src/telco_churn/` are exposed through `python -m telco_churn.<module>`, entry points in `pyproject.toml`, research documentation, or a combination of these. Module names remain stable for command reproduction. `planner/` and `webui/` contain static assets included in the package.

| Workflow | Entry points and components |
|---|---|
| Risk prediction and planning | `api.py` serves `/planner/`; `schema.py`, `features.py`, `train.py`, `batch.py`, `policy.py`, and `allocation.py` handle data and decisions. `assistant.py` explains prediction contributions and rescores changed features; `replay.py` verifies exports. |
| Evidence inspection | `dashboard.py` serves `webui/`; `evidence.py` reads reports, the claim ledger, and gate status; `assistant.py` answers evidence queries with SHA-256 citations. |
| Data and benchmarks | `data.py`, `orange_data.py`, `hillstrom_data.py`, and `lenta_data.py` validate sources; `orange_benchmark.py`, `screening.py`, `model_tournament.py`, and `external_replication.py` run evaluation workflows. |
| Inference and experiments | `evaluation.py`, `uplift.py`, `policy_comparison.py`, `inference.py`, `validity_suite.py`, `r1_repair.py`, and `fresh_evaluator.py` implement estimators and validity studies. `decision_sensitivity.py` evaluates break-even costs and policy value across contact fractions. Research module names remain stable for published commands. |
| Operations | `environment.py` checks environment locks; `research_runner.py` orchestrates studies; `challenge_suite.py` checks declared faults; `deployment_smoke.py` checks services. |
| Fixed rules and Criteo | `criteo_data.py` assigns feature-group roles; `cost_aware_benchmark.py` trains, freezes thresholds, and confirms policies; `criteo_scoring.py` applies decisions and exports CSV/metadata; `frozen_policy.py` computes Clopper–Pearson/Bonferroni intervals; `frozen_policy_validation.py` measures coverage under known truth. |
| Expanded Criteo | `criteo_expanded_data.py` quarantines original confirmation and partitions unused groups; `criteo_expanded.py` compares deeper trees and R/X-learners on fresh confirmation. |
| Value allocation | `value_allocation.py` optimizes under monetary/contact limits and individual costs; `allocation_api.py` exposes allocation from user-supplied effects. |

`scripts/` contains reproduction and browser-check commands; `tests/` verifies their computational contracts. Files under `reports/` are recorded run outputs, not source modules.
