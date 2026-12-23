# Criteo: cost-aware policy confirmation

**Decision: `NO_PROMOTION`.** Evaluated once on 3,142,412 confirmation rows after freezing the validation-selected rules.

The challenger is **T-Logistic** (validation target 5.0%); the adaptive reference is **Control Logistic** (target 10.0%). The primary contact-cost/conversion-value ratio is **0.001**.

| Primary contrast | Net difference / 1,000 | Simultaneous 95% interval |
|---|---:|---:|
| Challenger versus adaptive reference | -0.003 | [-0.129, +0.122] |
| Challenger versus no contact | +0.898 | [+0.649, +1.148] |

Actual contacts: challenger **157,570 (5.01%)**, reference **314,442 (10.01%)**. Contact-cap check: **True**.

![Primary confirmation contrasts](primary_contrasts.png)

## Declared model comparison

Each row uses that family's best validation threshold at the primary cost. Confirmation values are descriptive; they cannot select a replacement for the frozen challenger.

| Recipe | Validation target share | Actual confirmation share | Net / 1,000 at primary cost |
|---|---:|---:|---:|
| Control Logistic | 10.0% | 10.01% | +0.901 |
| T-Logistic | 5.0% | 5.01% | +0.898 |
| DR-Ridge | 10.0% | 10.02% | +0.905 |
| S-CatBoost | 15.0% | 14.98% | +0.913 |
| T-CatBoost | 5.0% | 4.97% | +0.825 |

## Secondary activation readout

The frozen challenger gives **+7.136 visits/1,000** versus no contact; the reference gives **+7.774**. The difference is **-0.638 visits/1,000**. These are descriptive point estimates for the predeclared secondary visit outcome, with zero visit cost and no currency conversion; they do not change the primary conversion decision.


## Cost sensitivity

Thresholds stay frozen at their primary-cost validation choices. The curves change the cost of contacting the same rule-selected customers. Values use conversion-equivalents rather than an assumed currency or advertiser margin.

![Cost sensitivity of fixed policies](cost_frontier.png)

## Design and interpretation

Only f0–f11 enter the models. Exact feature groups stay in one data role. Exposure and both outcome labels are excluded from features. All training and threshold selection precede confirmation.

Training-only assignment diagnostic: CatBoost AUC **0.5060**, flag **False**, on a 500,000-row subsample with an independent 30% audit fold. Passing this diagnostic does not establish exchangeability.

Criteo describes pooled incrementality tests with nonuniform privacy subsampling. Campaign strata and original design probabilities are unavailable. These results concern the released benchmark under IID and exchangeability assumptions; they do not estimate original advertiser profit or establish effectiveness on telecom customers.

The two primary contrasts share a family-wise 95% Clopper–Pearson/Bonferroni construction. Promotion requires both lower bounds above zero, at least +0.1 net/1,000 versus the adaptive reference, and the contact-cap check. Secondary grids remain descriptive. The historical R1 and batch top-k results are unchanged.

## Artifacts and reproduction

- [Frozen selection and training environment](SELECTION.json)
- [Confirmation result](RESULT.json), [opening record](OPENED.json)
- [Validation grid](validation_grid.csv), [policy summary](policy_summary.csv), [cost scenarios](cost_scenarios.csv)
- [Protocol](../../docs/FROZEN_POLICY_PROTOCOL.md), [runner and CSV scoring](../../kaggle/COST_AWARE.md)
- [Execution history](EXECUTION.json), [original selection before artifact-transfer recovery](ORIGINAL_SELECTION.json)
- [Secondary visit readout](SECONDARY_VISIT.json), [evaluation environment and interoperability](EVALUATION_ENVIRONMENT.json)
- [CPU-ready bundle and example](../../artifacts/benchmarks/criteo_cost_aware_v1/MODEL_CARD.md)

The original training finished before an artifact-transfer connection failure. A recovery fit preserved both primary rule dictionaries exactly before confirmation; GPU tree fits can vary. The training/confirmation source is [commit 381106b](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/tree/381106be4f083a563380cc1b7581a8925d535bf4). Later CSV scoring changes retain the reference according to NO_PROMOTION and do not change the historical confirmation.

Source: [Criteo Uplift v2.1](https://huggingface.co/datasets/criteo/criteo-uplift), CC-BY-NC-SA-4.0; Diemert et al., *A Large Scale Benchmark for Uplift Modeling*, AdKDD 2018.
