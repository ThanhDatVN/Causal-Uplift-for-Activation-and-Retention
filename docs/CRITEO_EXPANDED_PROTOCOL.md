# Expanded Criteo development and orthogonal learners

This follow-up is declared after [the first confirmation](../reports/criteo_cost_aware/REPORT.md), which did not establish superiority over the adaptive reference. That decision stays `NO_PROMOTION`. The new study tests additional data and declared learner recipes on a fresh confirmation cohort. The first confirmation cohort is quarantined from every fit, selection and new confirmation.

## Data roles

Reuse the pinned Criteo v2.1 raw file and float32 feature-group hash from [the first protocol](FROZEN_POLICY_PROTOCOL.md). Preserve the original training and validation rows in their respective roles. Quarantine every original confirmation group. For groups previously marked `excluded`, apply a third fixed integer hash: XOR group hash with `0xD1B54A32D192ED03`, then the same two-multiply integer mixing function used for retention. Modulo 100 assigns buckets 0–39 to additional training, 40–54 to additional validation, 55–99 to **new confirmation**.

Expected sizes are about 5.26M train, 2.02M validation and 3.55M fresh confirmation; actual counts and file/ID digests are recorded before fitting. Feature-identical groups never cross roles. The manifest verifies original-role counts and records the 3,142,412 quarantined rows. Label parsing during preparation is procedural; new confirmation outcomes are not summarized until the final freeze.

## Fixed recipes

Outcome remains `conversion`; features remain `f0`–`f11`. No exposure filtering, label feature or campaign-propensity claim is introduced. Recipes from the first study are refitted on expanded training: control-Logistic, T-Logistic, DR-Ridge and three-seed S/T-CatBoost (depth 6, 400 iterations). Baseline remains the **expanded-data control-Logistic with its own validation-selected threshold**.

Additional recipes, averaged across seeds 20261223, 20261224 and 20261225:

| Family | Fixed configuration |
|---|---|
| S-CatBoost deep | Depth 8, 1,200 iterations, learning rate 0.03, L2 10, Logloss; treatment is an additional input |
| T-CatBoost deep | Same classifier configuration, separate arms |
| R-CatBoost | Three-fold cross-fitted marginal outcome nuisance from depth-6/400-iteration CatBoost without treatment; regress `(Y-mu(X))/(W-e)` with weight `(W-e)^2` using depth 6, 800 iterations, learning rate 0.03, L2 20, RMSE |
| X-CatBoost | Existing three-seed depth-6 T-models impute opposite-arm outcomes. Regress `mu1(X)-Y` in control and `Y-mu0(X)` in treatment using the R-family regressor configuration; combine `e*tau0+(1-e)*tau1` |

The working constant `e` is the training treatment fraction. It is not an original logged design probability. R nuisance folds stratify by treatment/outcome and use seeds 20261223–20261225 for their three fits. No early stopping, class reweighting or post-result tuning is allowed. All fits and failures are recorded.

R-learning follows [Nie and Wager](https://arxiv.org/abs/1712.04912); X-learning follows [Künzel et al.](https://arxiv.org/abs/1706.03461). These are established methods, not new theoretical claims.

## Selection and decision

Keep the first study's contact-share grid `0, 1%, 2.5%, 5%, 10%, 15%`, strict individual rule `score > threshold`, primary `c/m=0.001`, secondary costs `0, 0.0005, 0.0025, 0.005, 0.01`, and 20% evaluation contact-cap check. Select the highest validation net value across all eight causal recipes and thresholds. Ties prefer fewer contacts, then T-Logistic, DR-Ridge, S-CatBoost, T-CatBoost, deep S, deep T, R, X.

Freeze the complete model bundle, source/configuration hashes, selection grid and exact challenger/reference before opening the fresh confirmation outcomes. Evaluate only two primary contrasts: selected challenger versus expanded-data adaptive control-ranking reference and versus no contact. Use the validated Clopper–Pearson/Bonferroni intervals with family size two. Qualifying requires both lower bounds above zero, at least +0.1 net conversion-equivalent/1,000 versus reference, and the contact-cap check.

Other families, thresholds and costs are descriptive. The predeclared secondary visit readout uses the same two frozen policies, reports point estimates with zero visit cost, and cannot change the primary decision. No alternative is substituted after confirmation. Source nonuniform subsampling, pooled campaigns and IID/exchangeability assumptions remain explicit.
