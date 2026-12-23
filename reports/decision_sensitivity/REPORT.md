# Hillstrom: contact capacity and cost sensitivity

Exploratory development analysis. No confirmation outcomes were selected or scored. All values are per 1,000 eligible customers, relative to no contact. Costs are scenario ratios c/m; net values use conversion-equivalent units.

## Fixed readout: 20% contact cap, c/m = 0.01

| Branch | Policy | DR incremental / 1k | IPW incremental / 1k | Net / 1k | Break-even c/m | Fold net min to max |
|---|---|---:|---:|---:|---:|---:|
| hillstrom_mens | M01 | +2.167 | +2.229 | +0.168 | 0.01084 | -1.590 to +1.862 |
| hillstrom_mens | M03 | +1.833 | +1.877 | -0.166 | 0.00917 | -0.790 to +0.362 |
| hillstrom_mens | M05 | +1.192 | +1.232 | -0.807 | 0.00596 | -1.211 to -0.338 |
| hillstrom_mens | random | +1.269 | +1.291 | -0.731 | 0.00634 | -1.187 to -0.134 |
| hillstrom_mens | no_contact | +0.000 | +0.000 | +0.000 | n/a | +0.000 to +0.000 |
| hillstrom_womens | M01 | +1.429 | +1.346 | -0.571 | 0.00714 | -1.165 to +0.318 |
| hillstrom_womens | M03 | +1.058 | +1.053 | -0.942 | 0.00529 | -2.045 to -0.239 |
| hillstrom_womens | M05 | +0.723 | +0.702 | -1.276 | 0.00362 | -1.985 to -0.763 |
| hillstrom_womens | random | +0.610 | +0.585 | -1.390 | 0.00305 | -1.818 to -1.001 |
| hillstrom_womens | no_contact | +0.000 | +0.000 | +0.000 | n/a | +0.000 to +0.000 |

![Cost and capacity frontier](frontier.png)

## Interpretation

The 20% / 0.01 table is a fixed reporting view of this exploratory sweep. Positive estimated net value is a planning sensitivity result, not a launch decision. A positive break-even ratio is the largest contact cost / conversion value ratio supported by that point estimate; a negative ratio has no profitable nonnegative contact cost under that estimate.

Every ranked policy fills its hard cap in this study, including negative-score customers. This isolates ranking from cost thresholds. The deployed planner can leave slots empty; the no-contact row is the explicit zero-cost reference here.

Fold min/max describe split instability, not population confidence intervals. DR and IPW disagreement and low event support should be inspected in fold_metrics.csv. Mens and Womens share control customers; the scenario cells reuse observations. The study does not provide independent causal confirmation or measured profit.

[Full scenario summary](summary.csv) · [Fold metrics](fold_metrics.csv) · [Manifest](RUN_MANIFEST.json) · [Protocol](../../docs/DECISION_SENSITIVITY_PROTOCOL.md)
