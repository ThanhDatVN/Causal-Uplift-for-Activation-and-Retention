# Hillstrom confirmation split

**English** | [Tiếng Việt](vi/R09_CONFIRMATION_DECISION.md)

## Data roles

Hillstrom uses a hashed 80% development / 20% confirmation split assigned before outcome access. Screening, nested learner comparison, and cost-sensitivity reports use development only. Mens and Womens are each compared with No Email and share control customers.

## Analysis status

Confirmation has not been used for policy evaluation. Development comparisons vary across branches and folds, and R1 still has failed coverage cells. Published results therefore remain development analyses.

| Check | Source |
|---|---|
| Hashes, row counts, roles | [Dataset manifest](../reports/hillstrom/dataset_manifest.json) |
| Nested comparison | [Learner report](../reports/v4/learner_comparison/LEARNER_REPORT.md) |
| Evaluator coverage | [R1 repair](../reports/v4/r1_repair_20261002/REPORT.md) |
| Reproduction | [Reproduction report](../reports/v4/learner_reproduction_20261002/REPRODUCTION_REPORT.md) |

Opening a confirmation comparison requires fixing the policy, estimand, evaluator, and decision rule before reading those outcomes. Adding a cost grid on development data does not change the split's role.
