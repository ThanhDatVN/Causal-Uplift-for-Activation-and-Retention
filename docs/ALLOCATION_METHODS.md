# Value allocation under two budget limits

**English** | [Tiếng Việt](vi/ALLOCATION_METHODS.md)

`value_allocation.py` accepts estimated differences in the probability of a **desirable outcome** under contact versus no contact. Users supply each customer's outcome value, contact cost, and eligibility. The tool supports one contact action per identifier.

## Objective and constraints

For effect estimate `tau_i`, outcome value `v_i`, and cost `c_i`, estimated net value is `tau_i × v_i − c_i`. Choose binary `x_i` to maximize total estimated net value subject to:

- Total `c_i × x_i` does not exceed `budget_minor`.
- Total `x_i` does not exceed `max_contacts`.
- Selected rows are eligible and have positive estimated net value.

Money uses integers in the same user-chosen minor unit. With cents, 5,000 means 50 currency units. Outcome values should reflect the campaign's relevant economic contribution. Do not mix units across rows.

[SciPy/HiGHS MILP](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html) solves the binary problem with a default five-second time limit and requested relative gap zero. Inputs are sorted by ID before solving to remove CSV row-order dependence. Integer spending, contact count, eligibility, and net-value sign are checked afterward. A time-limited incumbent is marked `feasible_time_limit` with its gap, rather than optimal. Without an incumbent, the tool returns an empty plan with a separate status.

This is batch allocation from supplied estimates. Exported net value depends on the model or scenario identified by `effect_source`; campaign effectiveness needs separate measurement. The Clopper–Pearson intervals for [fixed individual rules](FROZEN_POLICY_PROTOCOL.md) do not automatically become confidence intervals for this batch optimizer.

## CSV

| Column | Meaning |
|---|---|
| `unit_id` | Unique identifier; leading zeros are preserved |
| `incremental_probability` | `P(desirable outcome with contact) − P(without contact)`, within [−1, 1] |
| `outcome_value_minor` | Nonnegative integer value per outcome |
| `contact_cost_minor` | Nonnegative integer cost per contact |
| `eligible` | 0/1 |

A churn score or `outcome_ranking` is not an `incremental_probability`. Declare the effect source using `--effect-source`.

```powershell
python -m telco_churn.value_allocation --input examples/value_allocation.csv --output runs/value-plan.csv --budget-minor 5000 --max-contacts 3 --effect-source illustrative_scenario
```

Outputs include plan CSV and `.metadata.json`: spent/unspent budget, estimated net value, status/gap, solver version, effect source, and input/output/source digests. CSV input supports up to 5,000 rows; the API accepts up to 1,000 per request.

## API

With the API running on port 8000:

```powershell
$body = Get-Content examples/value_allocation_request.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/v2/uplift/allocate -ContentType application/json -Body $body
```

The endpoint accepts the same records and two limits; JSON `eligible` is Boolean. Allocation works independently of the IBM churn model. Interactive schemas are available at `/docs`.

## Example and verification

The [illustrative input](../examples/value_allocation.csv) has three customers with estimated net values 5,000, 8,000, and 9,000; costs 1,000, 2,000, and 3,000; and budget 5,000. Ranking by net/cost selects the first two for 13,000. The solver selects **0002 and 0003**, spends exactly **5,000**, and achieves estimated net **17,000**. This is an optimization fixture, not a measured campaign result.

Tests compare against independent exhaustive subset enumeration on small cohorts and check eligibility, budgets, time-limit behavior, identifiers, and API validation. See the [core](../src/telco_churn/value_allocation.py) and [tests](../tests/test_value_allocation.py).

## Historical two-price experiment

`exact_allocator_study.py` retains the synthetic R4 benchmark: 30 worlds, 50 batches/world, 20 rows/batch, 20% contact cap, two costs of 20/120 cents, and a 200-cent monetary cap. Its count-based solver applies to that configuration. The historical [R4 result](../reports/v4/exact_allocator_study/RESULT.json) remains unchanged; new runs use this public methods document as their reference and record its current hash in the manifest.
