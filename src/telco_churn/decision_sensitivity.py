"""Development-only Hillstrom contact-cap and cost sensitivity analysis.

Recipes and the scenario grid are fixed in docs/DECISION_SENSITIVITY_PROTOCOL.md.
Fold ranges are descriptive; this module does not estimate a population CI or
select a deployable policy from the inspected development outcomes.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from .allocation import allocate_batch
from .candidates import build_candidate
from .learner_comparison import load_domain
from .screening import _fold_nuisance

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = "docs/DECISION_SENSITIVITY_PROTOCOL.md"
SEED = 20261223
FOLDS = 3
RECIPES = ("M01", "M03", "M05")
DOMAINS = ("hillstrom_mens", "hillstrom_womens")
CAPACITIES = (0.05, 0.10, 0.20, 0.30, 0.50)
COST_RATIOS = (0.0, 0.0025, 0.005, 0.01, 0.02)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in sorted((root / "src/telco_churn").rglob("*.py"))
    }


def evaluate_policy(
    selected: np.ndarray,
    action: np.ndarray,
    reward: np.ndarray,
    mu0: np.ndarray,
    mu1: np.ndarray,
    *,
    propensity: float,
    cost_ratio: float,
) -> dict[str, Any]:
    """Value relative to no contact, normalized by the entire eligible fold."""
    arrays = [np.asarray(v) for v in (selected, action, reward, mu0, mu1)]
    if not arrays[0].size or any(v.ndim != 1 or v.shape != arrays[0].shape for v in arrays):
        raise ValueError("policy, outcomes and nuisance predictions must align on a nonempty fold")
    if any(not np.isfinite(v).all() for v in arrays):
        raise ValueError("policy evaluation requires finite inputs")
    take, arm, y, m0, m1 = arrays
    if any(not np.isin(v, [0, 1]).all() for v in (take, arm, y)):
        raise ValueError("policy, treatment and conversion must be binary")
    if any(((v < 0) | (v > 1)).any() for v in (m0, m1)):
        raise ValueError("outcome probabilities must lie in [0, 1]")
    if not np.isfinite(propensity) or not 0 < propensity < 1:
        raise ValueError("propensity must lie strictly in (0, 1)")
    if not np.isfinite(cost_ratio) or cost_ratio < 0:
        raise ValueError("cost ratio must be finite and nonnegative")
    ipw = arm * y / propensity - (1 - arm) * y / (1 - propensity)
    dr = m1 - m0 + arm * (y - m1) / propensity - (1 - arm) * (y - m0) / (1 - propensity)
    n = len(y)
    contacts = int(take.sum())
    dr_total, ipw_total = float(np.dot(take, dr)), float(np.dot(take, ipw))
    return {
        "n_units": n,
        "contacts": contacts,
        "selected_control_events": int(((take == 1) & (arm == 0) & (y == 1)).sum()),
        "selected_treated_events": int(((take == 1) & (arm == 1) & (y == 1)).sum()),
        "dr_total": dr_total,
        "ipw_total": ipw_total,
        "dr_incremental_per_1000": 1000 * dr_total / n,
        "ipw_incremental_per_1000": 1000 * ipw_total / n,
        "net_per_1000": 1000 * (dr_total - cost_ratio * contacts) / n,
        "ipw_net_per_1000": 1000 * (ipw_total - cost_ratio * contacts) / n,
        "break_even_cost_ratio": dr_total / contacts if contacts else None,
    }


def run_domain(data: dict, domain: str) -> list[dict]:
    x, a, y = (data[key] for key in ("features", "action", "reward"))
    ids = np.asarray(data["ids"])
    e = data["propensity"]
    strata = 2 * a + y
    if len(np.unique(ids)) != len(ids) or pd.Series(strata).value_counts().min() < FOLDS:
        raise ValueError("unique unit IDs and at least three units per arm/outcome are required")
    splitter = StratifiedKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    rows = []
    for fold, (train, valid) in enumerate(splitter.split(x, strata)):
        mu0, mu1 = _fold_nuisance(x.iloc[train], a[train], y[train], x.iloc[valid], SEED)
        scores = {}
        for recipe in RECIPES:
            model = build_candidate(recipe, seed=SEED)
            model.fit(x.iloc[train], a[train], y[train], propensity=e)
            scores[recipe] = model.score(x.iloc[valid])
        scores["random"] = np.array(
            [
                int(hashlib.sha256(f"{SEED}:{key}".encode()).hexdigest()[:13], 16)
                for key in ids[valid]
            ],
            dtype=float,
        )
        scores["no_contact"] = np.zeros(len(valid))
        for fraction in CAPACITIES:
            for policy, score in scores.items():
                selected = (
                    np.zeros(len(valid), dtype=bool)
                    if policy == "no_contact"
                    else allocate_batch(
                        ids[valid], score, fraction=fraction, require_positive=False
                    ).frame.selected.to_numpy(dtype=bool)
                )
                for cost in COST_RATIOS:
                    rows.append(
                        {
                            "domain": domain,
                            "fold": fold,
                            "policy": policy,
                            "capacity_fraction": fraction,
                            "cost_ratio": cost,
                            **evaluate_policy(
                                selected,
                                a[valid],
                                y[valid],
                                mu0,
                                mu1,
                                propensity=e,
                                cost_ratio=cost,
                            ),
                        }
                    )
        print(f"{domain}: fold {fold + 1}/{FOLDS} complete", flush=True)
    return rows


def summarize(folds: pd.DataFrame) -> pd.DataFrame:
    """Pool totals by fold size; never treat repeated scenarios as new units."""
    rows = []
    keys = ["domain", "policy", "capacity_fraction", "cost_ratio"]
    for values, group in folds.groupby(keys, sort=True):
        n = int(group.n_units.sum())
        contacts = int(group.contacts.sum())
        dr_total = float(group.dr_total.sum())
        ipw_total = float(group.ipw_total.sum())
        cost = float(values[-1])
        rows.append(
            {
                **dict(zip(keys, values, strict=True)),
                "n_units": n,
                "contacts": contacts,
                "contact_fraction": contacts / n,
                "dr_incremental_per_1000": 1000 * dr_total / n,
                "ipw_incremental_per_1000": 1000 * ipw_total / n,
                "net_per_1000": 1000 * (dr_total - cost * contacts) / n,
                "ipw_net_per_1000": 1000 * (ipw_total - cost * contacts) / n,
                "break_even_cost_ratio": dr_total / contacts if contacts else None,
                "fold_min_net_per_1000": float(group.net_per_1000.min()),
                "fold_max_net_per_1000": float(group.net_per_1000.max()),
            }
        )
    result = pd.DataFrame(rows)
    match = ["domain", "capacity_fraction", "cost_ratio"]
    for baseline in ("M01", "random"):
        reference = result.loc[result.policy == baseline, [*match, "net_per_1000"]].rename(
            columns={"net_per_1000": f"{baseline}_net_per_1000"}
        )
        result = result.merge(reference, on=match, validate="many_to_one")
        result[f"delta_vs_{baseline}_per_1000"] = result.net_per_1000 - result.pop(
            f"{baseline}_net_per_1000"
        )
    return result


def write_report(summary: pd.DataFrame, output: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    domains = summary.domain.unique()
    fig, axes = plt.subplots(len(domains), 2, figsize=(11, 4 * len(domains)), squeeze=False)
    lines = [
        "# Hillstrom: contact capacity and cost sensitivity",
        "",
        "Exploratory development analysis. No confirmation outcomes were selected or scored. "
        "All values are per 1,000 eligible customers, relative to no contact. "
        "Costs are scenario ratios c/m; net values use conversion-equivalent units.",
        "",
        "## Fixed readout: 20% contact cap, c/m = 0.01",
        "",
        "| Branch | Policy | DR incremental / 1k | IPW incremental / 1k | Net / 1k | "
        "Break-even c/m | Fold net min to max |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for i, domain in enumerate(domains):
        view = summary.loc[(summary.domain == domain) & (summary.cost_ratio == 0.01)]
        for policy in (*RECIPES, "random", "no_contact"):
            curve = view.loc[view.policy == policy].sort_values("capacity_fraction")
            axes[i, 0].plot(curve.capacity_fraction, curve.net_per_1000, marker="o", label=policy)
            if policy != "no_contact":
                axes[i, 1].plot(
                    curve.capacity_fraction, curve.break_even_cost_ratio, marker="o", label=policy
                )
            row = curve.loc[curve.capacity_fraction == 0.2].iloc[0]
            threshold = (
                f"{row.break_even_cost_ratio:.5f}" if pd.notna(row.break_even_cost_ratio) else "n/a"
            )
            lines.append(
                f"| {domain} | {policy} | {row.dr_incremental_per_1000:+.3f} | "
                f"{row.ipw_incremental_per_1000:+.3f} | {row.net_per_1000:+.3f} | "
                f"{threshold} | {row.fold_min_net_per_1000:+.3f} to "
                f"{row.fold_max_net_per_1000:+.3f} |"
            )
        for j, title in enumerate(("Net value at c/m = 0.01", "Estimated break-even c/m")):
            axes[i, j].set(title=f"{domain}: {title}", xlabel="Contact capacity fraction")
            axes[i, j].set_ylabel(
                "Conversion equivalents / 1,000 eligible"
                if j == 0
                else "Contact cost / conversion value"
            )
            axes[i, j].axhline(0, color="black", linewidth=0.7)
            axes[i, j].grid(alpha=0.2)
            axes[i, j].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(output / "frontier.png", dpi=160)
    plt.close(fig)
    lines += [
        "",
        "![Cost and capacity frontier](frontier.png)",
        "",
        "## Interpretation",
        "",
        "The 20% / 0.01 table is a fixed reporting view of this exploratory sweep. "
        "Positive estimated net value is a planning sensitivity "
        "result, not a launch decision. A positive break-even ratio is the largest contact "
        "cost / conversion value ratio supported by that point estimate; a negative ratio "
        "has no profitable nonnegative contact cost under that estimate.",
        "",
        "Every ranked policy fills its hard cap in this study, including negative-score "
        "customers. This isolates ranking from cost thresholds. The deployed planner can "
        "leave slots empty; the no-contact row is the explicit zero-cost reference here.",
        "",
        "Fold min/max describe split instability, not population confidence intervals. "
        "DR and IPW disagreement and low event support should be inspected in fold_metrics.csv. "
        "Mens and Womens share control customers; the scenario cells reuse observations. "
        "The study does not provide independent causal confirmation or measured profit.",
        "",
        "[Full scenario summary](summary.csv) · [Fold metrics](fold_metrics.csv) · "
        "[Manifest](RUN_MANIFEST.json) · "
        "[Protocol](../../docs/DECISION_SENSITIVITY_PROTOCOL.md)",
        "",
    ]
    (output / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--domain", choices=DOMAINS, action="append")
    args = parser.parse_args(argv)
    root, output = args.root.resolve(), args.output.resolve()
    if output.exists() and any(output.iterdir()):
        parser.error("output must be new or empty; preserve previous runs")
    source_before = source_hashes(root)
    protocol_hash = sha256(root / PROTOCOL)
    output.mkdir(parents=True, exist_ok=True)
    manifest = {
        "study": "hillstrom_decision_sensitivity_v1",
        "evidence_role": "exploratory_development_only",
        "status": "RUNNING",
        "started_utc": datetime.now(UTC).isoformat(),
        "argv": argv if argv is not None else sys.argv[1:],
        "configuration": {
            "seed": SEED,
            "outer_folds": FOLDS,
            "recipes": list(RECIPES),
            "capacities": list(CAPACITIES),
            "cost_ratios": list(COST_RATIOS),
            "propensity": 0.5,
            "readout_capacity": 0.2,
            "readout_cost_ratio": 0.01,
        },
        "source_sha256": source_before,
        "protocol_sha256": protocol_hash,
        "environment": {
            "python": platform.python_version(),
            **{
                p: importlib.metadata.version(p)
                for p in ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib")
            },
        },
        "domains": {},
    }
    manifest_path = output / "RUN_MANIFEST.json"

    def save_manifest() -> None:
        manifest_path.write_text(
            json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n"
        )

    save_manifest()
    try:
        rows = []
        for domain in dict.fromkeys(args.domain or DOMAINS):
            data = load_domain(root, domain, outcomes=True)
            manifest["domains"][domain] = {
                "raw_sha256": data["raw_sha256"],
                "development_id_sha256": data["split_id_sha256"],
                "role_counts": data["roles"],
                "development_pair_rows": len(data["ids"]),
                "development_conversion_events": int(data["reward"].sum()),
                "propensity_note": data["propensity_note"],
            }
            rows.extend(run_domain(data, domain))
        folds = pd.DataFrame(rows)
        summary = summarize(folds)
        folds.to_csv(output / "fold_metrics.csv", index=False, lineterminator="\n")
        summary.to_csv(output / "summary.csv", index=False, lineterminator="\n")
        write_report(summary, output)
        if source_before != source_hashes(root) or protocol_hash != sha256(root / PROTOCOL):
            raise RuntimeError("producer or protocol changed during the run")
        manifest["outputs_sha256"] = {
            name: sha256(output / name)
            for name in ("fold_metrics.csv", "summary.csv", "frontier.png", "REPORT.md")
        }
        manifest["status"] = "COMPLETED"
    except Exception as exc:
        manifest.update(status="FAILED", error=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        manifest["completed_utc"] = datetime.now(UTC).isoformat()
        save_manifest()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
