# R1 evaluator protocol

**English** | [Tiếng Việt](vi/R1_REPAIR_DESIGN_EN.md)

## Evaluated design

R1 compares paired DR intervals for fixed rules, reallocation bootstrap intervals for batch top-20%, and repeated-customer data. Each cell uses 2,000 worlds with known truth. The [report](../reports/v4/r1_repair_20261002/REPORT.md) records coverage, Wilson bounds, interval widths, and failures.

| Cell | Unit / policy | Outcome |
|---|---|---|
| F1 | Independent customer, fixed rule | Sharp null |
| F2 | Independent customer, fixed rule | Rare effect |
| B1 | Independent customer, batch top-20% | Sharp null |
| B2 | Independent customer, batch top-20% | Rare effect |
| C1 | Customer cluster | Sharp null |
| C2 | Customer cluster | Nonzero effect |

The fixed-rule candidate uses a paired DR normal interval. The batch candidate resamples whole customers, reallocates the top 20% in every bootstrap draw, and studentizes using the standard error of selected contributions. The cluster control preserves the unique-customer decision set to compare customer-level and row-IID intervals.

## Quantities and criteria

Coverage is evaluated against closed-form or exact-binomial truth. Failed intervals count as noncoverage. Each cell requires a 95% Wilson coverage lower bound of at least 0.92; sharp-null cells additionally require a 95% Wilson upper bound on false promotion no greater than 0.05. Monte Carlo error in oracle truth is compared with interval width.

The bounded-difference reference uses the maximum change from replacing one customer in the synthetic oracle design. Its half-width is reported to show the precision cost. The [implementation](../src/telco_churn/r1_repair.py) records generators, seeds, truth formulas, and interval constructions.

## Results

The candidate meets coverage criteria only in F2; the other five cells fail. The bounded reference covers 100% but has half-widths around 182–466 conversions/1,000. Customer-level cluster control reaches 95.5% coverage versus 84.4% for row-IID control. These measurements concern the declared synthetic design; campaign development results appear separately in [results](RESULTS.md).

```powershell
python -m telco_churn.r1_repair --help
```

The [original recorded wording](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/blob/cc16b7b494da510c9522edacd490d713f599e80c/docs/R1_REPAIR_DESIGN_EN.md) remains available for historical document-digest comparisons.
