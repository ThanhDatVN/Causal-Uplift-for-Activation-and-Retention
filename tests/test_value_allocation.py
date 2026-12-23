import itertools
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from telco_churn import value_allocation as allocator
from telco_churn.api import create_app


def cohort():
    return pd.DataFrame(
        {
            "unit_id": ["0001", "0002", "0003"],
            "incremental_probability": [0.5, 0.5, 0.5],
            "outcome_value_minor": [12000, 20000, 24000],
            "contact_cost_minor": [1000, 2000, 3000],
            "eligible": [True] * 3,
        }
    )


def test_joint_budget_optimum_differs_from_density_greedy_and_is_order_invariant():
    frame = cohort()
    plan, summary = allocator.allocate_value(
        frame, budget_minor=5000, max_contacts=3, effect_source="illustrative_scenario"
    )
    assert plan.loc[plan.selected, "unit_id"].tolist() == ["0002", "0003"]
    assert summary["spend_minor"] == 5000
    assert summary["estimated_net_minor"] == 17000
    assert summary["solver_status"] == "optimal"
    assert summary["relative_gap"] == 0
    shuffled, _ = allocator.allocate_value(
        frame.iloc[::-1], budget_minor=5000, max_contacts=3, effect_source="illustrative_scenario"
    )
    assert set(shuffled.loc[shuffled.selected, "unit_id"]) == {"0002", "0003"}


def test_solver_matches_independent_exhaustive_oracle_with_eligibility_and_caps():
    rng = np.random.default_rng(812)
    for _ in range(12):
        n = 7
        effects = rng.uniform(-0.1, 0.4, n)
        value = rng.integers(10, 100, n)
        costs = rng.integers(0, 15, n)
        eligible = rng.integers(0, 2, n).astype(bool)
        frame = pd.DataFrame(
            {
                "unit_id": [str(i) for i in range(n)],
                "incremental_probability": effects,
                "outcome_value_minor": value,
                "contact_cost_minor": costs,
                "eligible": eligible,
            }
        )
        net = effects * value - costs
        candidates = []
        for bits in itertools.product((False, True), repeat=n):
            chosen = np.array(bits)
            if chosen.sum() <= 3 and costs[chosen].sum() <= 20 and not (chosen & ~eligible).any():
                candidates.append(float(net[chosen].sum()))
        plan, summary = allocator.allocate_value(
            frame, budget_minor=20, max_contacts=3, effect_source="known_oracle_fixture"
        )
        assert summary["estimated_net_minor"] == pytest.approx(max(candidates), abs=1e-8)
        assert plan.selected.sum() <= 3 and summary["spend_minor"] <= 20


def test_time_limit_is_not_reported_as_an_optimal_plan(monkeypatch):
    monkeypatch.setattr(
        allocator,
        "milp",
        lambda **kwargs: SimpleNamespace(
            x=np.zeros(3), status=1, mip_gap=0.5, mip_dual_bound=-17000
        ),
    )
    _, summary = allocator.allocate_value(
        cohort(), budget_minor=5000, max_contacts=3, effect_source="fixture"
    )
    assert summary["solver_status"] == "feasible_time_limit"
    assert summary["relative_gap"] == 0.5
    assert summary["spend_minor"] == 0


def test_fractional_money_is_rejected_and_no_negative_value_is_forced():
    frame = cohort()
    frame["contact_cost_minor"] = frame.contact_cost_minor.astype(float)
    frame.loc[0, "contact_cost_minor"] = 1000.5
    with pytest.raises(ValueError, match="integer minor"):
        allocator.allocate_value(frame, budget_minor=5000, max_contacts=3, effect_source="fixture")
    frame = cohort().assign(incremental_probability=-0.1)
    plan, summary = allocator.allocate_value(
        frame, budget_minor=5000, max_contacts=3, effect_source="fixture"
    )
    assert not plan.selected.any()
    assert summary["estimated_net_minor"] == 0


def test_solver_output_is_checked_against_integer_costs(monkeypatch):
    monkeypatch.setattr(
        allocator,
        "milp",
        lambda **kwargs: SimpleNamespace(x=np.ones(3), status=0, mip_gap=0, mip_dual_bound=-22000),
    )
    with pytest.raises(RuntimeError, match="exact budget"):
        allocator.allocate_value(
            cohort(), budget_minor=5000, max_contacts=3, effect_source="fixture"
        )


def test_api_allocation_works_without_a_churn_model_and_rejects_duplicate_ids():
    client = TestClient(create_app(bundle={}))
    body = {
        "records": cohort().to_dict(orient="records"),
        "budget_minor": 5000,
        "max_contacts": 3,
        "effect_source": "illustrative_scenario",
    }
    response = client.post("/v2/uplift/allocate", json=body)
    assert response.status_code == 200
    assert response.json()["summary"]["estimated_net_minor"] == 17000
    assert [r["unit_id"] for r in response.json()["records"] if r["selected"]] == ["0002", "0003"]
    body["records"][1]["unit_id"] = "0001"
    assert client.post("/v2/uplift/allocate", json=body).status_code == 422
