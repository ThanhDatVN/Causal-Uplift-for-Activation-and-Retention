"""Budget-feasible allocation from supplied incremental-outcome estimates.

Uses SciPy/HiGHS mixed-integer optimization. It optimizes supplied estimates;
it does not estimate causal effects or measure realized campaign profit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

COLUMNS = (
    "unit_id",
    "incremental_probability",
    "outcome_value_minor",
    "contact_cost_minor",
    "eligible",
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def allocate_value(
    frame: pd.DataFrame,
    *,
    budget_minor: int,
    max_contacts: int,
    effect_source: str,
    time_limit: float = 5.0,
) -> tuple[pd.DataFrame, dict]:
    if (
        frame.empty
        or len(frame) > 5000
        or frame.columns.duplicated().any()
        or set(frame.columns) != set(COLUMNS)
    ):
        raise ValueError("require 1–5000 rows and exactly the declared allocation columns")
    if (
        isinstance(budget_minor, bool)
        or not isinstance(budget_minor, int)
        or not 0 <= budget_minor <= 10**12
    ):
        raise ValueError("budget_minor must be an integer in [0, 10^12]")
    if (
        isinstance(max_contacts, bool)
        or not isinstance(max_contacts, int)
        or not 0 <= max_contacts <= 5000
    ):
        raise ValueError("max_contacts must be an integer in [0, 5000]")
    if not isinstance(effect_source, str) or not effect_source.strip() or len(effect_source) > 256:
        raise ValueError("effect_source must identify the model or scenario supplying effects")
    if not math.isfinite(time_limit) or not 0 < time_limit <= 30:
        raise ValueError("time_limit must lie in (0, 30] seconds")
    if (
        frame.unit_id.isna().any()
        or frame.unit_id.astype(str).str.strip().eq("").any()
        or frame.unit_id.astype(str).duplicated().any()
    ):
        raise ValueError("unit_id must be unique, non-null and nonempty")
    ids = frame.unit_id.astype(str).to_numpy()
    effects = pd.to_numeric(frame.incremental_probability, errors="raise").to_numpy(dtype=float)
    if not np.isfinite(effects).all() or (np.abs(effects) > 1).any():
        raise ValueError("incremental_probability must be finite in [-1, 1]")
    amounts = []
    for name in ("outcome_value_minor", "contact_cost_minor"):
        values = pd.to_numeric(frame[name], errors="raise").to_numpy(dtype=float)
        if (
            not np.isfinite(values).all()
            or (values < 0).any()
            or (values > 10**9).any()
            or (values != np.floor(values)).any()
        ):
            raise ValueError(f"{name} must contain integer minor units in [0, 10^9]")
        amounts.append(values.astype("int64"))
    value, cost = amounts
    if not frame.eligible.isin((0, 1)).all():
        raise ValueError("eligible must contain binary 0/1 or Boolean values")
    eligible = frame.eligible.to_numpy(dtype=bool)
    net = effects * value - cost
    allowed = eligible & (net > 0)
    selected = np.zeros(len(frame), dtype=bool)
    started = time.perf_counter()
    status, gap, upper = "optimal", 0.0, 0.0
    if allowed.any() and max_contacts:
        # Canonical input order makes solver tie behavior independent of CSV order.
        order = np.argsort(ids, kind="stable")
        solved = milp(
            c=-net[order],
            integrality=np.ones(len(frame)),
            bounds=Bounds(np.zeros(len(frame)), allowed[order].astype(float)),
            constraints=LinearConstraint(
                np.vstack((cost[order], np.ones(len(frame)))),
                [-np.inf, -np.inf],
                [budget_minor, max_contacts],
            ),
            options={"time_limit": float(time_limit), "mip_rel_gap": 0.0},
        )
        if solved.x is not None:
            selected[order] = solved.x > 0.5
        if solved.status == 0:
            status = "optimal"
        elif solved.status == 1:
            status = "feasible_time_limit" if solved.x is not None else "no_incumbent_empty_plan"
        else:
            raise RuntimeError(f"allocation solver failed: {solved.message}")
        raw_gap = getattr(solved, "mip_gap", None)
        raw_bound = getattr(solved, "mip_dual_bound", None)
        gap = float(raw_gap) if raw_gap is not None and np.isfinite(raw_gap) else None
        upper = float(-raw_bound) if raw_bound is not None and np.isfinite(raw_bound) else None
    spent = int(cost[selected].sum())
    if spent > budget_minor or int(selected.sum()) > max_contacts or (selected & ~allowed).any():
        raise RuntimeError(
            "solver returned a plan that violates an exact budget or eligibility check"
        )
    plan = pd.DataFrame(
        {
            "unit_id": ids,
            "incremental_probability": effects,
            "outcome_value_minor": value,
            "contact_cost_minor": cost,
            "estimated_net_minor": net,
            "eligible": eligible,
            "selected": selected,
            "reason": np.where(
                selected,
                "selected",
                np.where(
                    ~eligible,
                    "not_eligible",
                    np.where(net <= 0, "non_positive_estimated_net", "budget_or_capacity_tradeoff"),
                ),
            ),
        }
    )
    summary = {
        "n_units": len(frame),
        "contacts": int(selected.sum()),
        "max_contacts": max_contacts,
        "effective_max_contacts": min(max_contacts, len(frame)),
        "budget_minor": budget_minor,
        "spend_minor": spent,
        "unspent_minor": budget_minor - spent,
        "estimated_net_minor": float(net[selected].sum()),
        "solver_status": status,
        "relative_gap": gap,
        "objective_upper_bound_minor": upper,
        "elapsed_seconds": time.perf_counter() - started,
        "effect_source": effect_source.strip(),
        "scipy": version("scipy"),
        "scope": "batch allocation conditional on supplied incremental probabilities and values; not a measured campaign outcome",
    }
    return plan, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--budget-minor", type=int, required=True)
    parser.add_argument("--max-contacts", type=int, required=True)
    parser.add_argument("--effect-source", required=True)
    parser.add_argument("--time-limit", type=float, default=5)
    args = parser.parse_args(argv)
    metadata = args.output.with_suffix(args.output.suffix + ".metadata.json")
    if args.output.exists() or metadata.exists():
        parser.error("output and metadata paths must be new")
    frame = pd.read_csv(args.input, dtype={"unit_id": str})
    plan, summary = allocate_value(
        frame,
        budget_minor=args.budget_minor,
        max_contacts=args.max_contacts,
        effect_source=args.effect_source,
        time_limit=args.time_limit,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    plan.to_csv(args.output, index=False, lineterminator="\n")
    summary.update(
        input_sha256=_sha256(args.input),
        output_sha256=_sha256(args.output),
        source_sha256=_sha256(Path(__file__)),
    )
    metadata.write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
