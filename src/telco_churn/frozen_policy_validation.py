"""Known-truth validation of fixed-rule binomial policy contrasts."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from .frozen_policy import component_contrast

DESIGNS = (
    (
        "balanced_null",
        1000,
        0.5,
        [0.01, 0.05, 0.2, 0.5],
        [0, 0, 0, 0],
        [1, 1, 0, 0],
        [0, 1, 1, 0],
        0,
    ),
    (
        "rare_imbalanced_null",
        4000,
        0.9,
        [0.001, 0.002, 0.005, 0.01],
        [0, 0, 0, 0],
        [1, 1, 0, 0],
        [0, 1, 1, 0],
        0.001,
    ),
    (
        "rare_imbalanced_effect",
        4000,
        0.9,
        [0.001, 0.002, 0.005, 0.01],
        [0.001, 0.001, 0, -0.001],
        [1, 1, 0, 0],
        [0, 1, 1, 0],
        0.001,
    ),
    (
        "heterogeneous_harm",
        2000,
        0.75,
        [0.02, 0.04, 0.1, 0.15],
        [-0.005, 0.02, 0.04, -0.02],
        [0, 0, 1, 1],
        [1, 1, 0, 0],
        0.01,
    ),
    (
        "cost_exceeds_effect",
        2000,
        0.5,
        [0.02, 0.04, 0.1, 0.15],
        [0.01, 0.02, 0.03, 0.04],
        [1, 1, 1, 1],
        [0, 0, 0, 0],
        0.05,
    ),
    (
        "small_control_common_outcome",
        2000,
        0.95,
        [0.2, 0.4, 0.6, 0.8],
        [0.1, -0.1, 0.1, -0.1],
        [1, 0, 1, 0],
        [0, 1, 0, 1],
        0.02,
    ),
)


def validate(worlds: int = 2000, *, seed: int = 81061223) -> dict:
    if worlds < 100:
        raise ValueError("at least 100 worlds are required")
    results = []
    for index, (name, n, e, p0, effects, pi_a, pi_b, cost) in enumerate(DESIGNS):
        rng = np.random.default_rng(np.random.SeedSequence([seed, index]))
        baseline, effect = np.asarray(p0), np.asarray(effects)
        difference = np.asarray(pi_a) - np.asarray(pi_b)
        groups = rng.multinomial(n, np.full(4, 0.25), size=worlds)
        treated = rng.binomial(groups, e)
        control = groups - treated
        y1 = rng.binomial(treated, baseline + effect)
        y0 = rng.binomial(control, baseline)
        n1, n0 = treated.sum(axis=1), control.sum(axis=1)
        supported = (n1 > 1) & (n0 > 1)
        plus, minus = difference == 1, difference == -1
        counts = np.column_stack(
            (
                y1[:, plus].sum(axis=1),
                y1[:, minus].sum(axis=1),
                y0[:, plus].sum(axis=1),
                y0[:, minus].sum(axis=1),
                groups[:, plus].sum(axis=1),
                groups[:, minus].sum(axis=1),
            )
        )
        totals = np.column_stack((n1, n1, n0, n0, np.full(worlds, n), np.full(worlds, n)))
        truth = float(np.mean(difference * effect) - cost * np.mean(difference))
        estimate, lower, upper = component_contrast(
            counts[supported], totals[supported], np.array([1, -1, -1, 1, -cost, cost])
        )
        covered = int(((lower <= truth) & (truth <= upper)).sum())
        wilson = binomtest(covered, worlds).proportion_ci(method="wilson")
        promotions = int((lower > 0).sum())
        promotion_interval = binomtest(promotions, worlds).proportion_ci(method="wilson")
        mcse = float(np.std(estimate, ddof=1) / np.sqrt(len(estimate)))
        bias = float(np.mean(estimate) - truth)

        # Delta-method reference with the covariance between reward and contact
        # cost retained. Aggregate the influence squares by group and outcome.
        nt, nc = n1[supported], n0[supported]
        z1 = (y1[supported] * difference).sum(axis=1) / nt
        z0 = (y0[supported] * difference).sum(axis=1) / nc
        q = (groups[supported] * difference).sum(axis=1) / n
        phat = nt / n
        squares = np.zeros(len(nt))
        for arm_n, events, arm_mean, scale in (
            (treated[supported], y1[supported], z1, 1 / phat),
            (control[supported], y0[supported], z0, -1 / (1 - phat)),
        ):
            constant = -scale[:, None] * arm_mean[:, None] - cost * (difference - q[:, None])
            event_score = constant + scale[:, None] * difference
            squares += ((arm_n - events) * constant**2 + events * event_score**2).sum(axis=1)
        se = np.sqrt(squares / (n * (n - 1)))
        normal_coverage = float(np.sum(np.abs(estimate - truth) <= 1.959963984540054 * se) / worlds)
        bias_pass = abs(bias) <= 4 * mcse + 1e-12
        null_pass = truth > 0 or promotion_interval.high <= 0.05
        results.append(
            {
                "scenario": name,
                "n_units": n,
                "propensity": e,
                "cost_ratio": cost,
                "worlds": worlds,
                "truth": truth,
                "mean_estimate": float(np.mean(estimate)),
                "bias": bias,
                "mean_estimate_mcse": mcse,
                "coverage": covered / worlds,
                "coverage_wilson_low": wilson.low,
                "coverage_wilson_high": wilson.high,
                "mean_width_per_1000": float(np.mean(upper - lower) * 1000),
                "normal_reference_coverage": normal_coverage,
                "positive_lower_bound_rate": promotions / worlds,
                "promotion_wilson_high": promotion_interval.high,
                "unsupported_worlds": int((~supported).sum()),
                "passes": bool(wilson.low >= 0.93 and bias_pass and null_pass),
            }
        )
    return {
        "study": "fixed_rule_binomial_validation_v1",
        "seed": seed,
        "worlds_per_scenario": worlds,
        "scope": "IID customers, constant randomized assignment, independently frozen rules",
        "status": "SYNTHETIC_FIXED_RULE_VALIDATED"
        if all(r["passes"] for r in results) and worlds >= 2000
        else "NOT_VALIDATED",
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worlds", type=int, default=2000)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("output must be new or empty")
    args.output.mkdir(parents=True, exist_ok=True)
    report = validate(args.worlds)
    report["created_at_utc"] = datetime.now(UTC).isoformat()
    report["python"] = platform.python_version()
    report["source_sha256"] = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (Path(__file__), Path(__file__).with_name("frozen_policy.py"))
    }
    (args.output / "RESULT.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    lines = [
        "# Fixed-rule binomial policy validation",
        "",
        f"**Status:** `{report['status']}`. {args.worlds:,} independent worlds per design.",
        "",
        "| Design | Coverage | Wilson lower | Normal reference | Mean width / 1k | Positive lower bound | Pass |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in report["results"]:
        lines.append(
            f"| {row['scenario']} | {row['coverage']:.4f} | {row['coverage_wilson_low']:.4f} | {row['normal_reference_coverage']:.4f} | {row['mean_width_per_1000']:.3f} | {row['positive_lower_bound_rate']:.4f} | {row['passes']} |"
        )
    lines += [
        "",
        "Intervals use Clopper–Pearson components and a Bonferroni union bound. The normal reference retains reward/contact-cost covariance. Unsupported worlds count against coverage. The guarantee and this simulation concern fixed individual rules with IID randomized customers. Batch top-k, clustered observations, observational identification and the earlier R1 evaluator are outside this study's scope.",
        "",
        "[Machine-readable result](RESULT.json)",
        "",
    ]
    (args.output / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(report["status"])
    return 0 if report["status"] == "SYNTHETIC_FIXED_RULE_VALIDATED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
