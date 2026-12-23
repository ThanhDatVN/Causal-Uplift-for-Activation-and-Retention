# Fixed-rule binomial policy validation

**Status:** `SYNTHETIC_FIXED_RULE_VALIDATED`. 2,000 independent worlds per design.

| Design | Coverage | Wilson lower | Normal reference | Mean width / 1k | Positive lower bound | Pass |
|---|---:|---:|---:|---:|---:|---|
| balanced_null | 1.0000 | 0.9981 | 0.9470 | 130.822 | 0.0000 | True |
| rare_imbalanced_null | 1.0000 | 0.9981 | 0.8220 | 35.970 | 0.0000 | True |
| rare_imbalanced_effect | 1.0000 | 0.9981 | 0.8040 | 36.027 | 0.0000 | True |
| heterogeneous_harm | 1.0000 | 0.9981 | 0.9545 | 145.315 | 0.0000 | True |
| cost_exceeds_effect | 1.0000 | 0.9981 | 0.9435 | 108.473 | 0.0000 | True |
| small_control_common_outcome | 1.0000 | 0.9981 | 0.9440 | 570.668 | 0.0030 | True |

Intervals use Clopper–Pearson components and a Bonferroni union bound. The normal reference retains reward/contact-cost covariance. Unsupported worlds count against coverage. The guarantee and this simulation concern fixed individual rules with IID randomized customers. Batch top-k, clustered observations, observational identification and the earlier R1 evaluator are outside this study's scope.

[Machine-readable result](RESULT.json)
