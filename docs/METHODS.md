# Methods

**English** | [Tiếng Việt](vi/METHODS.md)

## Data and units of analysis

| Source | Unit / outcome | Role |
|---|---|---|
| IBM Telco, 7,043 rows | Customer; `Churn` label | Snapshot-based risk prediction |
| Orange/OpenML 45580, 11,896 rows | Customer record; churn and treatment | Uplift conditional on assignment assumptions |
| Hillstrom, 64,000 rows | Customer; conversion within two weeks of email | Separate Mens/No Email and Womens/No Email contrasts |
| Lenta, 687,029 source rows | Customer; SMS response | Exploratory 60,000-row development sample |
| Criteo Uplift v2.1, 13,979,592 source rows | Anonymized record; primary conversion, secondary visit | Two studies with feature-group data roles and frozen policies before confirmation |
| Temporal lab | Customer-month; simulated churn | Policy evaluation with known truth and drift |

Each study retains its original label, observation window, and measurement unit. Email conversions, SMS responses, and churn are distinct endpoints and are reported separately.

## Risk prediction

The stored IBM manifest fixes 5,634 development rows and 1,409 test rows. Imputation, scaling, and one-hot encoding remain inside the pipeline and fit only on each training fold. `customerID` identifies records and split membership.

Logistic L2, HistGradientBoosting, and CatBoost are compared using average precision (AP). Hyperparameter search and calibration use development data; 5 × 3 repeated CV measures fold variation. A more complex model replaces Logistic only with at least 0.010 development AP improvement. Calibration is chosen by out-of-fold (OOF) Brier score when AP decreases by no more than 0.005.

`churn_risk_probability` predicts the label in the IBM sample. The source lacks timestamps to validate a 30-day prediction horizon. Changing a feature and rescoring describes the model's response, not the effect of an offer.

## Uplift and policy value

For an outcome where larger values are desirable:

$$\tau(x)=\mathbb{E}[Y(1)-Y(0)\mid X=x].$$

For churn labels, effects are oriented as churn prevented. Identification assumptions include consistency, no interference, pre-treatment covariates, and assignment probabilities appropriate to the design. Treatment predictability is a diagnostic on the pooled data, not a verification of the full experimental design.

Recipes in [`candidates.py`](../src/telco_churn/candidates.py):

| Recipe | Ranking model |
|---|---|
| M01 | Control-outcome Logistic |
| M02 | Control-outcome HistGradientBoosting |
| M03 | S-learner Logistic |
| M04 | S-learner HistGradientBoosting |
| M05 | T-learner Logistic |
| M06 | T-learner HistGradientBoosting |
| M07 | DR-learner, Ridge final stage |
| M08 | DR-learner, HistGradientBoosting final stage |

The Orange benchmark uses separate names such as `risk_logistic` and `s_hgb`; its labels do not define the M-series identifiers.

Outcome nuisance models fit training folds and predict held-out evaluation folds. With propensity $e_i$ and outcome predictions $\hat\mu_w(X_i)$, the incremental doubly robust score is:

$$\hat\psi_i=\hat\mu_1(X_i)-\hat\mu_0(X_i)+\frac{W_i(Y_i-\hat\mu_1(X_i))}{e_i}-\frac{(1-W_i)(Y_i-\hat\mu_0(X_i))}{1-e_i}.$$

The population-normalized incremental value of policy $\pi$ is $n^{-1}\sum_i\pi_i\hat\psi_i$. Two policies are compared using paired contributions $(\pi_{A,i}-\pi_{B,i})\hat\psi_i$ on the same rows. Whole-cohort value and mean uplift among contacted customers have different denominators; reports state the convention.

Hillstrom uses a hashed 80% development / 20% confirmation split. Published comparisons and sensitivity analyses use development only. Both email contrasts share No Email customers and are not independent datasets. Lenta uses `e=0.75` as a working assumption; logged randomizer probabilities are unavailable.

## Allocation and economics

The operational contact cap is $K=\lfloor b n\rfloor$. `allocate_batch` sorts scores descending, breaks ties by ID, and can leave slots unused when value is nonpositive. The Planner also checks eligibility, cooldown, and spending limits.

Planner scenario values combine churn probability with user-supplied save rate, revenue, gross margin, horizon, and cost. These parameters are not treatment effects learned from IBM data.

The [cost-sensitivity study](DECISION_SENSITIVITY_PROTOCOL.md) uses Hillstrom conversions. With conversion value $m$, contact cost $c$, and ratio $r=c/m$:

$$\hat V_{net}(\pi;r)=\frac1n\sum_i\pi_i\hat\psi_i-r\frac1n\sum_i\pi_i.$$

The estimated break-even ratio $r^*=\sum_i\pi_i\hat\psi_i/\sum_i\pi_i$ describes contact cost relative to conversion value. Each cost cell is a scenario applied to the same policy.

## Reliability checks

Synthetic validity studies evaluate bias, coverage, false promotion, and clustering under known truth. R1 recorded undercoverage in 5/6 cells. Its bounded reference had high coverage but intervals too wide to support deployment claims. Cross-validation results therefore remain development analyses.

Operational tests cover schemas, hard caps, row-key alignment, API/batch parity, and replay. They verify software behavior within the tested cases.

## Criteo and fixed individual rules

The [Criteo protocol](FROZEN_POLICY_PROTOCOL.md) assigns roles by hashing float32-normalized `f0`–`f11`. Identical feature groups stay in one role. `treatment`, `conversion`, `visit`, and `exposure` are excluded from features. Models fit training data; family and threshold selection use validation only. Decisions apply `score > threshold`, allowing unused contacts; confirmation does not rerank customers into batch top-k.

The [expanded study](CRITEO_EXPANDED_PROTOCOL.md) adds development data, deeper trees, and R/X-learners. All 3,142,412 original confirmation rows remain quarantined; the 3,557,419 fresh confirmation rows come from previously unused feature groups. The [initial selection](../reports/criteo_cost_aware/SELECTION.json) and [expanded selection](../reports/criteo_expanded/SELECTION.json) record model digests, thresholds, and environments before their respective evaluations. Absolute values across these cohorts are not a learning curve.

Net value uses the difference between arm means of `policy × conversion`, minus `c/m × contact rate`, normalized over the whole eligible cohort. Constant-probability randomized assignment and IID customers are assumptions of this evaluation; assignment predictability remains a diagnostic.

For two frozen rules, disagreements are separated into +1 and −1 action differences. Four arm-specific binomial event probabilities determine the reward contrast; two further probabilities determine the cost contrast. `frozen_policy.py` combines Clopper–Pearson intervals with Bonferroni correction, including zero-event cases. The two primary contrasts share family-wise 95% coverage. [Simulation validation](../reports/frozen_policy_validation/REPORT.md) reports coverage and width; these results do not extend to batch top-k or clustered observations.

CSV scoring reads the confirmation decision: `NO_PROMOTION` retains the reference; `BENCHMARK_RULE_QUALIFIED` selects the challenger. Outputs distinguish `outcome_ranking` from `reward_difference`; control-outcome ranking scores are not treatment effects.

[Value allocation](ALLOCATION_METHODS.md) accepts individual effects, values, and costs. SciPy/HiGHS chooses binary contact decisions to maximize estimated net value under integer monetary and contact limits. Cost, eligibility, and contact counts are checked after solving. Optimal/incumbent status and gap are exported; input-estimate quality and campaign effectiveness require separate evaluation.
