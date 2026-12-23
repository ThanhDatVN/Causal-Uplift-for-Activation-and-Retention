"""Conservative binomial inference for independently evaluated fixed policies.

This uses established Clopper--Pearson component intervals and a Bonferroni
union bound. It applies to IID customers with randomized, constant-probability
assignment and policies frozen before evaluation outcomes. It does not license
batch top-k policies, clustered observations, or observational identification.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import beta

from .problem_contract import ContractViolation


def clopper_pearson(
    successes: np.ndarray, totals: np.ndarray, *, alpha: float
) -> tuple[np.ndarray, np.ndarray]:
    """Two-sided exact binomial intervals, including zero/all-event samples."""
    k, n = np.broadcast_arrays(np.asarray(successes), np.asarray(totals))
    if not 0 < alpha < 1:
        raise ValueError("alpha must lie in (0, 1)")
    if (
        not np.isfinite(k).all()
        or not np.isfinite(n).all()
        or (n <= 0).any()
        or (k < 0).any()
        or (k > n).any()
        or (k != np.floor(k)).any()
        or (n != np.floor(n)).any()
    ):
        raise ContractViolation("binomial counts must be integers with 0 <= successes <= totals")
    low, high = np.zeros(k.shape, dtype=float), np.ones(k.shape, dtype=float)
    positive = k > 0
    incomplete = k < n
    low[positive] = beta.ppf(alpha / 2, k[positive], n[positive] - k[positive] + 1)
    high[incomplete] = beta.ppf(1 - alpha / 2, k[incomplete] + 1, n[incomplete] - k[incomplete])
    return low, high


def component_contrast(
    successes: np.ndarray,
    totals: np.ndarray,
    coefficients: np.ndarray,
    *,
    alpha: float = 0.05,
    family_size: int = 1,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Combine simultaneous component intervals; the last axis indexes components."""
    k, n = np.broadcast_arrays(np.asarray(successes), np.asarray(totals))
    c = np.asarray(coefficients, dtype=float)
    if k.ndim < 1 or c.ndim != 1 or not len(c) or k.shape[-1] != len(c) or not np.isfinite(c).all():
        raise ContractViolation("one finite coefficient is required per component")
    if isinstance(family_size, bool) or not isinstance(family_size, int) or family_size < 1:
        raise ContractViolation("family_size must be a positive integer")
    if not np.any(c):
        raise ContractViolation("at least one component must have a nonzero coefficient")
    active = c != 0
    k, n, c = k[..., active], n[..., active], c[active]
    low, high = clopper_pearson(k, n, alpha=alpha / (len(c) * family_size))
    estimate = np.sum(c * k / n, axis=-1)
    lower = np.sum(np.where(c > 0, c * low, c * high), axis=-1)
    upper = np.sum(np.where(c > 0, c * high, c * low), axis=-1)
    return estimate, lower, upper


@dataclass(frozen=True)
class FrozenPolicyContrast:
    estimate: float
    ci_low: float
    ci_high: float
    confidence_level: float
    family_size: int
    n_units: int
    n_treated: int
    n_control: int
    contacts_a: int
    contacts_b: int
    disagreement_units: int
    cost_ratio: float
    components: tuple[dict[str, Any], ...]
    method: str = "clopper_pearson_bonferroni"
    target: str = "iid_population_net_conversion_contrast_per_eligible_customer"
    policy_scope: str = "fixed_rule"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def evaluate_frozen_policies(
    frame: pd.DataFrame,
    *,
    policy_a: str,
    policy_b: str,
    cost_ratio: float,
    outcome: str = "outcome",
    treatment: str = "treatment",
    unit_id: str = "unit_id",
    alpha: float = 0.05,
    family_size: int = 1,
    policy_scope: str = "fixed_rule",
) -> FrozenPolicyContrast:
    """Evaluate two binary fixed rules on one keyed, independent randomized cohort.

    Decompose (pi_a - pi_b)*Y into positive/negative disagreement events in
    each randomized arm. Four binomial components identify the reward
    contrast; two further components identify the difference in contact cost.
    This construction does not use an estimated propensity or outcome model.
    """
    if policy_scope != "fixed_rule":
        raise ContractViolation("binomial inference supports fixed rules, not batch top-k policies")
    if {policy_a, policy_b} & {outcome, treatment, unit_id}:
        raise ContractViolation(
            "policy decisions must be separate from outcomes, treatment and IDs"
        )
    required = {policy_a, policy_b, outcome, treatment, unit_id}
    if frame.empty or frame.columns.duplicated().any() or not required.issubset(frame.columns):
        raise ContractViolation("a nonempty frame with all required, unique columns is required")
    if frame[unit_id].isna().any() or frame[unit_id].astype(str).duplicated().any():
        raise ContractViolation("each independent customer needs one unique, non-null unit ID")
    if not np.isfinite(cost_ratio) or cost_ratio < 0:
        raise ContractViolation("cost_ratio must be finite and nonnegative")
    for column in {policy_a, policy_b, outcome, treatment}:
        if not frame[column].isin((0, 1)).all():
            raise ContractViolation(f"{column} must contain only binary values")
    a = frame[treatment].to_numpy(dtype=int)
    y = frame[outcome].to_numpy(dtype=int)
    difference = frame[policy_a].to_numpy(dtype=int) - frame[policy_b].to_numpy(dtype=int)
    positive, negative = difference == 1, difference == -1
    n1, n0 = int(a.sum()), int((1 - a).sum())
    if min(n1, n0) < 1:
        raise ContractViolation("both randomized arms need evaluation observations")
    labels = ("treated_positive", "treated_negative", "control_positive", "control_negative")
    counts = [
        int(np.sum((a == arm) & region & (y == 1)))
        for arm, region in ((1, positive), (1, negative), (0, positive), (0, negative))
    ]
    totals = [n1, n1, n0, n0]
    coefficients = [1.0, -1.0, -1.0, 1.0]
    if cost_ratio:
        labels += ("contact_positive", "contact_negative")
        counts += [int(positive.sum()), int(negative.sum())]
        totals += [len(frame), len(frame)]
        coefficients += [-float(cost_ratio), float(cost_ratio)]
    estimate, low, high = component_contrast(
        np.asarray(counts),
        np.asarray(totals),
        np.asarray(coefficients),
        alpha=alpha,
        family_size=family_size,
    )
    return FrozenPolicyContrast(
        estimate=float(estimate),
        ci_low=float(low),
        ci_high=float(high),
        confidence_level=1 - alpha,
        family_size=family_size,
        n_units=len(frame),
        n_treated=n1,
        n_control=n0,
        contacts_a=int(frame[policy_a].sum()),
        contacts_b=int(frame[policy_b].sum()),
        disagreement_units=int((difference != 0).sum()),
        cost_ratio=float(cost_ratio),
        components=tuple(
            {"name": name, "successes": k, "trials": n, "coefficient": c}
            for name, k, n, c in zip(labels, counts, totals, coefficients, strict=True)
        ),
    )
