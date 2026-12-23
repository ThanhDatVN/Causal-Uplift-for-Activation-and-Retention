from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from scipy.stats import binomtest

from telco_churn.frozen_policy import clopper_pearson, evaluate_frozen_policies
from telco_churn.problem_contract import ContractViolation


@pytest.mark.parametrize("k,n", [(0, 20), (20, 20), (7, 50), (1, 1000)])
def test_component_interval_matches_scipy_exact_binomial(k, n):
    low, high = clopper_pearson(np.array([k]), np.array([n]), alpha=0.05)
    reference = binomtest(k, n).proportion_ci(method="exact")
    assert low[0] == pytest.approx(reference.low)
    assert high[0] == pytest.approx(reference.high)


def cohort():
    return pd.DataFrame(
        {
            "unit_id": list("abcdefgh"),
            "treatment": [1, 1, 1, 1, 0, 0, 0, 0],
            "outcome": [1, 0, 1, 0, 0, 1, 0, 0],
            "candidate": [1, 1, 0, 0, 1, 0, 0, 0],
            "baseline": [0, 0, 1, 0, 0, 1, 0, 0],
        }
    )


def test_point_estimate_uses_arm_means_and_charges_differential_contacts():
    result = evaluate_frozen_policies(
        cohort(), policy_a="candidate", policy_b="baseline", cost_ratio=0.1
    )
    # Reward contrast = (1-1)/4 - (0-1)/4. Differential contact share = 1/8.
    assert result.estimate == pytest.approx(0.25 - 0.1 / 8)
    assert result.ci_low <= result.estimate <= result.ci_high


def test_swapping_policies_negates_estimate_and_reverses_interval():
    a = evaluate_frozen_policies(
        cohort(), policy_a="candidate", policy_b="baseline", cost_ratio=0.1
    )
    b = evaluate_frozen_policies(
        cohort(), policy_a="baseline", policy_b="candidate", cost_ratio=0.1
    )
    assert b.estimate == pytest.approx(-a.estimate)
    assert b.ci_low == pytest.approx(-a.ci_high)
    assert b.ci_high == pytest.approx(-a.ci_low)


def test_no_observed_disagreement_does_not_assert_population_equality():
    frame = cohort()
    frame["candidate"] = frame["baseline"]
    result = evaluate_frozen_policies(
        frame, policy_a="candidate", policy_b="baseline", cost_ratio=0.1
    )
    assert result.estimate == 0
    assert result.ci_low < 0 < result.ci_high


def test_multiplicity_widens_instead_of_narrowing_interval():
    narrow = evaluate_frozen_policies(
        cohort(), policy_a="candidate", policy_b="baseline", cost_ratio=0.1
    )
    wide = evaluate_frozen_policies(
        cohort(), policy_a="candidate", policy_b="baseline", cost_ratio=0.1, family_size=5
    )
    assert wide.ci_low < narrow.ci_low
    assert wide.ci_high > narrow.ci_high


def test_repeated_customer_and_batch_top_k_are_rejected():
    frame = cohort()
    frame.loc[1, "unit_id"] = frame.loc[0, "unit_id"]
    with pytest.raises(ContractViolation, match="unique"):
        evaluate_frozen_policies(frame, policy_a="candidate", policy_b="baseline", cost_ratio=0.1)
    with pytest.raises(ContractViolation, match="top-k"):
        evaluate_frozen_policies(
            cohort(),
            policy_a="candidate",
            policy_b="baseline",
            cost_ratio=0.1,
            policy_scope="batch_top_k",
        )
