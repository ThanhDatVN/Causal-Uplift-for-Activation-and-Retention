# Fixed-rule policy evaluation and cost-aware learning

## Evaluation design

This protocol is fixed before evaluating the new Criteo confirmation role. Existing Hillstrom and Lenta development data remain exploratory; their original confirmation roles remain unopened in this study.

The Criteo Uplift v2.1 file is supplied by [Criteo](https://huggingface.co/datasets/criteo/criteo-uplift). Raw SHA-256: `2716e1bf0fd157a93b5bf86924d9088419dfbac2022c6cd90030220634f616dc`. Only `f0`–`f11` are features. `treatment`, `conversion`, `visit` and `exposure` never enter the feature representation. The publisher describes pooled randomized incrementality tests and nonuniform subsampling; results describe this released benchmark under exchangeability assumptions, not original advertiser profitability.

Identical pre-treatment feature vectors share a deterministic role, preventing exact-feature duplicates from crossing train, validation and confirmation. A version-pinned pandas feature hash assigns 50% of groups to training, 20% to validation and 30% to confirmation. A second hash bucket retains 30% of training groups, 30% of validation groups and 75% of confirmation groups. The selected population and all row counts are recorded. Parsing and encoding raw labels is procedural; confirmation labels are not summarized or scored during model selection.

## Fixed recipes and selection

- Outcome: `conversion`. `visit` is a secondary activation readout.
- Reference ranking: control-outcome Logistic. Causal comparators: T-Logistic and DR-Ridge (Ridge alpha 10; three stratified train-side nuisance folds; training treatment fraction is a working propensity for pseudo-outcomes).
- Challengers: S-CatBoost and T-CatBoost; depth 6, learning rate 0.05, 400 iterations, L2 regularization 5, Logloss, no class reweighting.
- Seeds: `20261223`, `20261224`, `20261225`. Tree-model probabilities/effects are averaged across seeds before selecting a threshold.
- Logistic uses median imputation and standardization fitted on training data, `C=1`, maximum 500 iterations. DR-Ridge uses train-side cross-fitting.
- Policy thresholds are selected exclusively on validation data. Candidate contact shares are `0, 0.01, 0.025, 0.05, 0.10, 0.15`; `score > threshold` is the frozen individual rule. The same selection grid applies to the control-ranking baseline.
- Primary cost ratio is `contact cost / conversion value = 0.001`. Secondary scenarios are `0, 0.0005, 0.0025, 0.005, 0.01`.
- A 20% evaluation contact-cap check is required. Validation's 15% maximum target leaves room for sampling variation. A rule exceeding the observed 20% cap is ineligible for promotion; it is not silently converted into a batch top-k rule.
- Selectable challenger families, in tie order: T-Logistic, DR-Ridge, S-CatBoost, T-CatBoost. The family and threshold with highest validation net value are frozen before confirmation. Ties prefer fewer contacts, then this family order. Confirmation results cannot substitute a different challenger.

## Confidence intervals

`frozen_policy.py` implements established Clopper–Pearson binomial intervals with a Bonferroni union bound. For two frozen rules, split their disagreement into positive and negative action differences. Four arm-specific binary-event probabilities identify the reward contrast. Two further probabilities identify differential contact cost. Combine the component intervals using their coefficient signs.

This evaluation requires independent customers, randomized constant-probability assignment, and individual rules frozen independently of evaluation outcomes. It does not estimate the assignment probability or fit an outcome nuisance model on confirmation. It does not license batch top-k, clustered sampling, variable-propensity observational identification or arbitrary economic rewards. The old R1 evaluator retains its historical result.

Synthetic validation uses six fixed designs covering null effects, rare events, treatment imbalance, heterogeneous benefit/harm and different contact costs. Each design runs 2,000 independent worlds. Every 95% coverage readout must have Wilson lower bound at least 0.93. Invalid intervals count as noncoverage. Null false promotion is also reported. New validation seeds are disjoint from the implementation examples.

## Confirmation rule and reporting

Two primary contrasts share a Bonferroni family of size two: the selected challenger versus the adaptive control-ranking baseline, and the selected challenger versus no contact. A challenger qualifies only if both lower confidence bounds exceed zero, its net gain versus the baseline is at least 0.1 conversion-equivalent per 1,000 eligible customers, and the contact-cap check passes. This is a benchmark policy decision under the dataset assumptions.

All declared families and cost scenarios retain point estimates, contact counts, fit times and failures. Secondary tables are descriptive and cannot select a replacement after confirmation. The report records train/validation/confirmation hashes, source, configuration, environment and model digests. Each confirmation run writes to a fresh directory and preserves its frozen selection record.

References: [SciPy exact binomial intervals](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats._result_classes.BinomTestResult.proportion_ci.html), [Criteo benchmark implementation](https://github.com/criteo-research/large-scale-ITE-UM-benchmark).
