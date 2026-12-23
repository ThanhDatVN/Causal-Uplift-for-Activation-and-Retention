# Criteo: expanded-data R/X confirmation

**Decision: `NO_PROMOTION`.** Evaluated once on 3,557,419 confirmation rows after freezing the validation-selected rules.

The challenger is **S-CatBoost** (validation target 15.0%); the adaptive reference is **Control Logistic** (target 10.0%). The primary contact-cost/conversion-value ratio is **0.001**.

| Primary contrast | Net difference / 1,000 | Simultaneous 95% interval |
|---|---:|---:|
| Challenger versus adaptive reference | +0.027 | [-0.046, +0.100] |
| Challenger versus no contact | +1.018 | [+0.759, +1.277] |

Actual contacts: challenger **532,596 (14.97%)**, reference **354,506 (9.97%)**. Contact-cap check: **True**.

![Primary confirmation contrasts](primary_contrasts.png)

## Declared model comparison

Each row uses that family's best validation threshold at the primary cost. Confirmation values are descriptive; they cannot select a replacement for the frozen challenger.

| Recipe | Validation target share | Actual confirmation share | Net / 1,000 at primary cost |
|---|---:|---:|---:|
| Control Logistic | 10.0% | 9.97% | +0.991 |
| T-Logistic | 10.0% | 9.99% | +0.967 |
| DR-Ridge | 10.0% | 9.99% | +0.973 |
| S-CatBoost | 15.0% | 14.97% | +1.018 |
| T-CatBoost | 15.0% | 15.01% | +0.963 |
| S-CatBoost deep | 15.0% | 14.96% | +1.013 |
| T-CatBoost deep | 15.0% | 14.97% | +0.912 |
| R-CatBoost | 10.0% | 10.00% | +0.974 |
| X-CatBoost | 10.0% | 10.00% | +0.979 |

## Secondary activation readout

The frozen challenger gives **+9.558 visits/1,000** versus no contact; the reference gives **+7.708**. The difference is **+1.851 visits/1,000**. These are descriptive point estimates for the predeclared secondary visit outcome, with zero visit cost and no currency conversion; they do not change the primary conversion decision.


## Cost sensitivity

Thresholds stay frozen at their primary-cost validation choices. The curves change the cost of contacting the same rule-selected customers. Values use conversion-equivalents rather than an assumed currency or advertiser margin.

![Cost sensitivity of fixed policies](cost_frontier.png)

## Design and interpretation

Only f0–f11 enter the models. Exact feature groups stay in one data role. Exposure and both outcome labels are excluded from features. All training and threshold selection precede confirmation.

Training-only assignment diagnostic: CatBoost AUC **0.5068**, flag **False**, on a 500,000-row subsample with an independent 30% audit fold. Passing this diagnostic does not establish exchangeability.

Criteo describes pooled incrementality tests with nonuniform privacy subsampling. Campaign strata and original design probabilities are unavailable. These results concern the released benchmark under IID and exchangeability assumptions; they do not estimate original advertiser profit or establish effectiveness on telecom customers.

The two primary contrasts share a family-wise 95% Clopper–Pearson/Bonferroni construction. Promotion requires both lower bounds above zero, at least +0.1 net/1,000 versus the adaptive reference, and the contact-cap check. Secondary grids remain descriptive. The historical R1 and batch top-k results are unchanged.

## Artifacts and reproduction

- [Frozen selection and training environment](SELECTION.json)
- [Confirmation result](RESULT.json), [opening record](OPENED.json)
- [Validation grid](validation_grid.csv), [policy summary](policy_summary.csv), [cost scenarios](cost_scenarios.csv)
- [Protocol](../../docs/CRITEO_EXPANDED_PROTOCOL.md), [runner and CSV scoring](../../kaggle/EXPANDED.md)
- [Secondary visit readout](SECONDARY_VISIT.json), [evaluation environment and interoperability](EVALUATION_ENVIRONMENT.json)
- [CPU-ready bundle and example](../../artifacts/benchmarks/criteo_expanded_v1/MODEL_CARD.md)

Training/confirmation source: [commit ee1d0be](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/tree/ee1d0be42ea74a11fdaf96d3fe3fc52f54298792). GPU tree fits can vary; exact replay uses the frozen model digest. CSV scoring follows the recorded confirmation decision.

Source: [Criteo Uplift v2.1](https://huggingface.co/datasets/criteo/criteo-uplift), CC-BY-NC-SA-4.0; Diemert et al., *A Large Scale Benchmark for Uplift Modeling*, AdKDD 2018.

[Execution history](EXECUTION.json)

[Validation replay before opening fresh confirmation](INTEROPERABILITY.json)

The first study's 3,142,412 confirmation rows remain quarantined. Fresh confirmation includes only groups excluded from every original training, validation and confirmation role. Expanded development preserves the original train/validation groups and adds separate previously unused groups.
