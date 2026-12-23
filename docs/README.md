# Documentation

**English** | [Tiếng Việt](vi/README.md)

English is the default documentation language. Vietnamese editions live under `docs/vi/`, with `README.vi.md` at the repository root. Use the language links at the top of each translated page. Existing experiment reports are preserved as recorded run artifacts; their original prose can contain both languages.

| Document | Contents |
|---|---|
| [Usage](USAGE.md) | Installation, CSV, Planner, API, batch, replay |
| [Methods](METHODS.md) | Data, estimands, cross-fitting, evaluation |
| [Results](RESULTS.md) | Quantitative results and source reports |
| [Reproducibility](REPRODUCIBILITY.md) | Environments, data, commands, comparisons |
| [Sensitivity protocol](DECISION_SENSITIVITY_PROTOCOL.md) | Hillstrom development contact/cost grid |
| [Fixed rules and Criteo](FROZEN_POLICY_PROTOCOL.md) | Feature groups, frozen thresholds, primary contrasts, simultaneous intervals |
| [Expanded Criteo](CRITEO_EXPANDED_PROTOCOL.md) | Additional data, deeper trees, R/X-learners, quarantined confirmation |
| [Cost-aware allocation](ALLOCATION_METHODS.md) | CSV/API inputs, estimated value, two budget limits |
| [Code map](CODE_MAP.md) | Modules by workflow |
| [Data card](DATA_CARD.md) | IBM source, schema, preprocessing; Criteo source notes |
| [Orange data card](ORANGE_UPLIFT_DATA_CARD.md) | Campaign data and assignment audit |
| [Model card](MODEL_CARD.md) | Risk pipeline and model selection |
| [Deployment](DEPLOYMENT.md) | Services, containers, parity checks |
| [API migration](RISK_FIELD_MIGRATION_EN.md) | Risk fields in `/v1` and `/v2` |
| [References](RELATED_WORK.md) | Established methods and implementation links |
| [Claim ledger](CLAIM_LEDGER_V4.md) | Observed and conditional results |

[Experiment reports](../reports/README.md) are organized by dataset and design. Notebooks support exploration and result inspection; CLIs provide the primary reproduction path.

## Trace a result from design to use

| Study | Design and execution | Selection before confirmation | Results | Usable bundle |
|---|---|---|---|---|
| Initial Criteo | [Protocol](FROZEN_POLICY_PROTOCOL.md), [runner](../kaggle/COST_AWARE.md) | [Selection](../reports/criteo_cost_aware/SELECTION.json) | [Report](../reports/criteo_cost_aware/REPORT.md), [JSON](../reports/criteo_cost_aware/RESULT.json) | [Model card](../artifacts/benchmarks/criteo_cost_aware_v1/MODEL_CARD.md) |
| Expanded Criteo | [Protocol](CRITEO_EXPANDED_PROTOCOL.md), [runner](../kaggle/EXPANDED.md) | [Selection](../reports/criteo_expanded/SELECTION.json) | [Report](../reports/criteo_expanded/REPORT.md), [JSON](../reports/criteo_expanded/RESULT.json) | [Model card](../artifacts/benchmarks/criteo_expanded_v1/MODEL_CARD.md) |

`RESULT.json` links the selection checksum; scoring checks the bundle's model digest. `NO_PROMOTION` retains the frozen reference. [Software verification](../reports/verification/DECISION_SYSTEM_20261223.md) records tests, bundle replay, and browser checks separately.
