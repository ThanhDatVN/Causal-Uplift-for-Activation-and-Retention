# Hillstrom: cost and contact-rate sensitivity

**English** | [Tiếng Việt](vi/DECISION_SENSITIVITY_PROTOCOL.md)

## Design

Exploratory analysis on previously used Hillstrom development data. Mens/No Email and Womens/No Email are handled separately; confirmation outcomes are excluded from fitting, evaluation, and policy selection.

- Input: checksum-pinned Hillstrom file and existing hashed role split.
- Outcome: `conversion`, oriented so that larger values are desirable.
- Propensity: `e=0.5` for each treatment/control contrast under the balanced three-arm design.
- Recipes: M01 control-outcome Logistic, M03 S-Logistic, M05 T-Logistic, random, and no-contact.
- Three outer folds, stratified by treatment/outcome, seed `20261223`; no tuning or learner selection.
- Learners and both outcome nuisance models fit training folds only.
- Contact fractions: `0.05, 0.10, 0.20, 0.30, 0.50`.
- Each ranking policy selects exactly `floor(fraction × n_fold)` customers, breaking ties by ID. Evaluation outcomes cannot change thresholds.
- Random ranking is fixed by ID and seed; no-contact has zero incremental value and cost.
- Contact-cost/conversion-value ratios: `0, 0.0025, 0.005, 0.01, 0.02`. These are scenarios, not measured campaign prices.
- The report's reading table uses contact fraction `0.20` and `c/m=0.01`; the complete grid is exported. This is an exploratory presentation choice, not a preregistered analysis on fresh data.

## Reported quantities

DR and IPW estimate incremental conversions per 1,000 eligible customers. Cost ratios are subtracted using actual contact rates. Break-even cost is estimated incremental conversion per contact; a negative estimate means no nonnegative contact cost yields positive estimated net value.

Retain all folds and aggregate with row-count weights; fold minima/maxima describe instability. Do not calculate population confidence intervals for top-k, interpret positive-cell fractions as success probabilities, or select the best cell as confirmation. The two contrasts share controls, and grid cells reuse observations; they are not independent experiments.

## Outputs

`fold_metrics.csv`, `summary.csv`, `frontier.png`, `REPORT.md`, `RUN_MANIFEST.json`. The manifest records argv, seed, configuration, library versions, source/protocol/input/split/output digests, and role counts. The destination must be new or empty. Select a branch with `--domain hillstrom_mens` or `--domain hillstrom_womens`.

```powershell
python -m telco_churn.decision_sensitivity --output runs/decision-sensitivity
```

This English edition preserves the settings in the [original recorded protocol](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/blob/cc16b7b494da510c9522edacd490d713f599e80c/docs/DECISION_SENSITIVITY_PROTOCOL.md). Historical protocol digests refer to that revision.
