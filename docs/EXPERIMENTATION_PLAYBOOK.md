# Campaign experiment recording and evaluation

**English** | [Tiếng Việt](vi/EXPERIMENTATION_PLAYBOOK.md)

## Analysis contract

Record the randomization unit, eligible population, treatment/control definitions, assignment time, outcome window, and reward unit for each experiment. Freeze the policy, capacity, costs, and contrasts before reading outcomes reserved for confirmation.

## Event log

| Group | Fields |
|---|---|
| Identifiers | `experiment_id`, `customer_id`, `campaign_id` |
| Eligibility | `eligible_at`, `consent_status`, `cooldown_days` |
| Assignment | `assigned_at`, `assigned_action`, `assignment_probability`, `randomization_unit` |
| Delivery | `delivered_at`, `delivered_action`, `delivery_status` |
| Outcome | `outcome_window_start`, `outcome_window_end`, `outcome_matured_at`, `outcome_value` |
| Economics | `contact_cost`, `offer_cost`, `gross_margin`, `reward_unit` |
| Provenance | `policy_version`, `model_digest`, `feature_snapshot_id` |

Keep assignment separate from delivery to estimate intention-to-treat by assigned arm. Immature outcomes must not become negative labels. Feature snapshots contain only information available at decision time.

## Analysis

1. Check integrity: identifiers, support, probabilities, sample ratios, and missingness.
2. Estimate average effects for the declared unit and outcome.
3. Cross-fit nuisance models to evaluate policies on rows excluded from fitting.
4. Compare candidate and reference policies with paired contributions on the same cohort.
5. Subtract costs in reward units; check contact limits, monetary limits, and prespecified slices.
6. Record failed criteria, failed fits, and protocol deviations.

[Methods](METHODS.md) defines DR scores; [cost sensitivity](DECISION_SENSITIVITY_PROTOCOL.md) illustrates conversion-equivalent break-even ratios. Manifests record commands, seeds, environments, and digests for run comparisons.
