from __future__ import annotations

from itertools import product

import numpy as np
import pandas as pd
import pytest

from telco_churn.decision_sensitivity import evaluate_policy, summarize


def test_policy_value_uses_eligible_population_and_charges_only_contacts():
    # Zero outcome nuisance makes DR exactly IPW. One selected treated
    # conversion contributes 2, one selected control conversion contributes -2.
    arm = np.array([1, 0, 1, 0])
    reward = np.array([1, 1, 0, 0])
    mu = np.zeros(4)
    result = evaluate_policy(
        np.array([1, 0, 0, 0]), arm, reward, mu, mu, propensity=0.5, cost_ratio=0.1
    )
    assert result["dr_incremental_per_1000"] == 500
    assert result["net_per_1000"] == 475
    assert result["break_even_cost_ratio"] == 2
    assert result["selected_treated_events"] == 1
    cancelled = evaluate_policy(
        np.array([1, 1, 0, 0]), arm, reward, mu, mu, propensity=0.5, cost_ratio=0.1
    )
    assert cancelled["net_per_1000"] == -50
    assert cancelled["ipw_incremental_per_1000"] == 0


def test_no_contact_remains_zero_and_has_no_break_even_cost():
    zero = np.zeros(4)
    result = evaluate_policy(zero, zero, zero, zero, zero, propensity=0.5, cost_ratio=100)
    assert result["net_per_1000"] == 0
    assert result["break_even_cost_ratio"] is None


def test_dr_and_ipw_recover_known_effect_over_all_random_assignments():
    y0 = np.array([0, 1, 0, 1])
    y1 = np.array([1, 0, 1, 1])
    selected = np.array([1, 0, 1, 0])
    # Deliberately incorrect nuisance probabilities: known randomization must
    # still give an unbiased mean over all 2**4 equally likely assignments.
    results = []
    for assignment in product((0, 1), repeat=4):
        arm = np.asarray(assignment)
        reward = np.where(arm == 1, y1, y0)
        results.append(
            evaluate_policy(
                selected,
                arm,
                reward,
                np.full(4, 0.8),
                np.full(4, 0.2),
                propensity=0.5,
                cost_ratio=0.1,
            )
        )
    truth = 1000 * np.mean(selected * (y1 - y0))
    assert np.mean([r["dr_incremental_per_1000"] for r in results]) == pytest.approx(truth)
    assert np.mean([r["ipw_incremental_per_1000"] for r in results]) == pytest.approx(truth)
    assert np.mean([r["net_per_1000"] for r in results]) == pytest.approx(truth - 50)


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), -1])
def test_invalid_cost_is_rejected(invalid):
    zero = np.zeros(4)
    with pytest.raises(ValueError, match="cost ratio"):
        evaluate_policy(zero, zero, zero, zero, zero, propensity=0.5, cost_ratio=invalid)


def test_fold_aggregation_weights_customers_instead_of_averaging_rates():
    rows = []
    for policy, totals in (("M01", [1, 0]), ("random", [0, 0]), ("M03", [1, 2])):
        for n, total in zip((10, 30), totals, strict=True):
            rows.append(
                {
                    "domain": "sample",
                    "policy": policy,
                    "capacity_fraction": 0.2,
                    "cost_ratio": 0.1,
                    "n_units": n,
                    "contacts": n // 5,
                    "dr_total": total,
                    "ipw_total": total,
                    "net_per_1000": 1000 * (total - 0.1 * (n // 5)) / n,
                }
            )
    result = summarize(pd.DataFrame(rows)).set_index("policy")
    assert result.loc["M03", "dr_incremental_per_1000"] == 75
    assert result.loc["M03", "net_per_1000"] == 55
    assert result.loc["M03", "delta_vs_M01_per_1000"] == 50
    assert result.loc["M01", "contacts"] == 8
