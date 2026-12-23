"""Expanded-data Criteo comparison with R/X learners and fresh confirmation."""

from __future__ import annotations

import argparse
import json
import os
import platform
import time
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRegressor
from sklearn.model_selection import StratifiedKFold

from . import cost_aware_benchmark as base
from .criteo_data import FEATURES, sha256
from .frozen_policy import evaluate_frozen_policies

EXTRA = ("s_catboost_deep", "t_catboost_deep", "r_catboost", "x_catboost")
FAMILIES = base.FAMILIES + EXTRA


def classifier(seed: int, device: str) -> CatBoostClassifier:
    return CatBoostClassifier(
        iterations=1200,
        depth=8,
        learning_rate=0.03,
        l2_leaf_reg=10,
        loss_function="Logloss",
        random_seed=seed,
        task_type=device,
        thread_count=4,
        verbose=False,
        allow_writing_files=False,
        **({"devices": "0"} if device == "GPU" else {}),
    )


def regressor(seed: int, device: str) -> CatBoostRegressor:
    return CatBoostRegressor(
        iterations=800,
        depth=6,
        learning_rate=0.03,
        l2_leaf_reg=20,
        loss_function="RMSE",
        random_seed=seed,
        task_type=device,
        thread_count=4,
        verbose=False,
        allow_writing_files=False,
        **({"devices": "0"} if device == "GPU" else {}),
    )


def source_hashes() -> dict:
    return {
        name: sha256(Path(__file__).with_name(name))
        for name in (
            "criteo_expanded.py",
            "criteo_expanded_data.py",
            "criteo_data.py",
            "cost_aware_benchmark.py",
            "frozen_policy.py",
        )
    }


def predict_scores(bundle: dict, features: pd.DataFrame, families=None) -> dict:
    requested = FAMILIES if families is None else tuple(families)
    if set(requested) - set(FAMILIES):
        raise ValueError("unknown expanded recipe")
    if tuple(features.columns) != FEATURES or not np.isfinite(features.to_numpy()).all():
        raise ValueError("finite ordered f0 through f11 are required")
    result = {}
    if set(requested) & set(base.FAMILIES):
        result.update(
            {k: v for k, v in base.predict_scores(bundle, features).items() if k in requested}
        )
    raw = features.to_numpy(dtype="float32")
    for family in EXTRA:
        if family not in requested:
            continue
        effects = []
        for model in bundle["expanded_models"][family]:
            if family == "s_catboost_deep":
                p0 = model.predict_proba(
                    np.column_stack((raw, np.zeros(len(raw), dtype="float32")))
                )[:, 1]
                p1 = model.predict_proba(
                    np.column_stack((raw, np.ones(len(raw), dtype="float32")))
                )[:, 1]
                effects.append(p1 - p0)
            elif family == "t_catboost_deep":
                effects.append(
                    model[1].predict_proba(raw)[:, 1] - model[0].predict_proba(raw)[:, 1]
                )
            elif family == "r_catboost":
                effects.append(model.predict(raw))
            else:
                e = bundle["working_propensity"]
                effects.append(e * model[0].predict(raw) + (1 - e) * model[1].predict(raw))
        result[family] = np.mean(effects, axis=0)
    return result


def train_select(data: Path, output: Path, device: str) -> dict:
    if output.exists() and any(output.iterdir()):
        raise ValueError("output must be new or empty")
    output.mkdir(parents=True, exist_ok=True)
    base.write_json(
        output / "RUNNING.json",
        {"started_utc": datetime.now(UTC).isoformat(), "study": "criteo_expanded_v1"},
    )
    initial = base.train_select(data, output / "base_stage", device=device)
    bundle = joblib.load(output / "base_stage/policy_bundle.joblib")
    train = pd.read_parquet(data / "train.parquet")
    validation = pd.read_parquet(data / "validation.parquet")
    raw = train[list(FEATURES)].to_numpy(dtype="float32")
    a, y = train.treatment.to_numpy(), train.conversion.to_numpy()
    e = float(a.mean())
    bundle["working_propensity"] = e
    models, timings = {}, {}
    for family in EXTRA[:2]:
        start = time.perf_counter()
        models[family] = []
        for seed in base.SEEDS:
            if family == "s_catboost_deep":
                fitted = classifier(seed, device).fit(np.column_stack((raw, a)), y)
            else:
                fitted = {
                    arm: classifier(seed, device).fit(raw[a == arm], y[a == arm]) for arm in (0, 1)
                }
            models[family].append(fitted)
            print(f"Fitted expanded {family} seed {seed}", flush=True)
        timings[family] = time.perf_counter() - start
    start = time.perf_counter()
    marginal = np.zeros(len(train))
    for fold, (fit, held) in enumerate(
        StratifiedKFold(3, shuffle=True, random_state=base.SEEDS[0]).split(raw, 2 * a + y)
    ):
        nuisance = base.tree(base.SEEDS[0] + fold, device).fit(raw[fit], y[fit])
        marginal[held] = nuisance.predict_proba(raw[held])[:, 1]
    residual = a - e
    pseudo = (y - marginal) / residual
    weights = residual**2
    models["r_catboost"] = []
    for seed in base.SEEDS:
        models["r_catboost"].append(regressor(seed, device).fit(raw, pseudo, sample_weight=weights))
        print(f"Fitted R-CatBoost seed {seed}", flush=True)
    timings["r_catboost_with_crossfit"] = time.perf_counter() - start
    del marginal, residual, pseudo, weights
    start = time.perf_counter()
    x_pseudo = np.zeros(len(train))
    for arm in (0, 1):
        other_predictions = np.mean(
            [m[1 - arm].predict_proba(raw[a == arm])[:, 1] for m in bundle["models"]["t_catboost"]],
            axis=0,
        )
        x_pseudo[a == arm] = (
            y[a == arm] - other_predictions if arm else other_predictions - y[a == arm]
        )
    models["x_catboost"] = []
    for seed in base.SEEDS:
        models["x_catboost"].append(
            {arm: regressor(seed, device).fit(raw[a == arm], x_pseudo[a == arm]) for arm in (0, 1)}
        )
        print(f"Fitted X-CatBoost seed {seed}", flush=True)
    timings["x_catboost"] = time.perf_counter() - start
    bundle["expanded_models"] = models
    scores = predict_scores(bundle, validation[list(FEATURES)])
    av, yv = validation.treatment.to_numpy(), validation.conversion.to_numpy()
    rows = []
    for family in FAMILIES:
        for rule in base.threshold_grid(scores[family]):
            policy = base.decisions(scores[family], rule["threshold"])
            rows.append(
                dict(
                    family=family,
                    **rule,
                    contacts=int(policy.sum()),
                    contact_rate=float(policy.mean()),
                    validation_net=base.net_value(av, yv, policy, base.PRIMARY_COST),
                )
            )

    def best(allowed):
        return min(
            (r for r in rows if r["family"] in allowed),
            key=lambda r: (-r["validation_net"], r["contacts"], FAMILIES.index(r["family"])),
        )

    selection = {
        **initial,
        "study": "criteo_expanded_v1",
        "challenger": best(FAMILIES[1:]),
        "reference": best(FAMILIES[:1]),
        "validation_grid": rows,
        "training": {**initial["training"], "extra_fit_seconds": timings},
        "source_sha256": sha256(Path(__file__)),
        "dependency_sha256": source_hashes(),
        "source_commit": os.environ.get("CAUSAL_SOURCE_COMMIT", "unrecorded"),
        "protocol": "docs/CRITEO_EXPANDED_PROTOCOL.md",
        "confirmation_opened": False,
    }
    joblib.dump(bundle, output / "policy_bundle.joblib", compress=3)
    selection["model_sha256"] = sha256(output / "policy_bundle.joblib")
    base.write_json(output / "SELECTION.json", selection)
    print(
        json.dumps({k: selection[k] for k in ("challenger", "reference", "training")}, indent=2),
        flush=True,
    )
    return selection


def confirm(data: Path, frozen: Path, output: Path) -> dict:
    if output.exists() and any(output.iterdir()):
        raise ValueError("confirmation output must be new or empty")
    selection = json.loads((frozen / "SELECTION.json").read_text())
    if source_hashes() != selection["dependency_sha256"]:
        raise ValueError("expanded source changed after selection")
    if sha256(frozen / "policy_bundle.joblib") != selection["model_sha256"]:
        raise ValueError("expanded model changed")
    if (
        sha256(data / "confirmation.parquet")
        != selection["data_manifest"]["role_file_sha256"]["confirmation"]
    ):
        raise ValueError("fresh confirmation changed")
    output.mkdir(parents=True, exist_ok=True)
    selected_sha = sha256(frozen / "SELECTION.json")
    base.write_json(
        output / "OPENED.json",
        {"selection_sha256": selected_sha, "opened_utc": datetime.now(UTC).isoformat()},
    )
    frame = pd.read_parquet(data / "confirmation.parquet")
    scores = predict_scores(joblib.load(frozen / "policy_bundle.joblib"), frame[list(FEATURES)])
    evaluation = pd.DataFrame(
        {
            "unit_id": frame.unit_id,
            "treatment": frame.treatment,
            "outcome": frame.conversion,
            "no_contact": 0,
        }
    )
    policies = {}
    for role in ("challenger", "reference"):
        rule = selection[role]
        policies[role] = base.decisions(scores[rule["family"]], rule["threshold"])
        evaluation[role] = policies[role]
    primary = {
        reference: evaluate_frozen_policies(
            evaluation,
            policy_a="challenger",
            policy_b=reference,
            cost_ratio=base.PRIMARY_COST,
            family_size=2,
        ).to_dict()
        for reference in ("reference", "no_contact")
    }
    cap = bool(evaluation.challenger.mean() <= 0.2 and evaluation.reference.mean() <= 0.2)
    passed = (
        cap
        and all(r["ci_low"] > 0 for r in primary.values())
        and primary["reference"]["estimate"] >= 0.0001
    )
    descriptive = []
    for rule in selection["validation_grid"]:
        policy = base.decisions(scores[rule["family"]], rule["threshold"])
        gross = base.net_value(frame.treatment.to_numpy(), frame.conversion.to_numpy(), policy, 0)
        for cost in base.COSTS:
            descriptive.append(
                {
                    "family": rule["family"],
                    "target_share": rule["target_share"],
                    "cost_ratio": cost,
                    "contact_rate": float(policy.mean()),
                    "net_per_1000": 1000 * (gross - cost * policy.mean()),
                }
            )
    report = {
        "study": selection["study"],
        "selection_sha256": selected_sha,
        "primary_contrasts": primary,
        "contact_cap_pass": cap,
        "status": "BENCHMARK_RULE_QUALIFIED" if passed else "NO_PROMOTION",
        "assignment_audit": selection["assignment_audit"],
        "descriptive": descriptive,
        "confirmation_units": len(frame),
        "causal_interpretation": "Released-benchmark IID/exchangeability assumptions; original confirmation quarantined.",
    }
    base.write_json(output / "RESULT.json", report)
    visits = {
        role: {
            "family": selection[role]["family"],
            "contacts": int(policy.sum()),
            "incremental_visits_per_1000": 1000
            * base.net_value(frame.treatment.to_numpy(), frame.visit.to_numpy(), policy, 0),
        }
        for role, policy in policies.items()
    }
    base.write_json(
        output / "SECONDARY_VISIT.json",
        {
            "role": "predeclared_secondary_visit_readout_descriptive_only",
            "selection_sha256": selected_sha,
            "policies": visits,
            "challenger_minus_reference_visits_per_1000": visits["challenger"][
                "incremental_visits_per_1000"
            ]
            - visits["reference"]["incremental_visits_per_1000"],
            "affects_primary_decision": False,
        },
    )
    base.write_json(
        output / "EVALUATION_ENVIRONMENT.json",
        {
            "selection_sha256": selected_sha,
            "python": platform.python_version(),
            "packages": {
                p: version(p)
                for p in (
                    "numpy",
                    "scipy",
                    "pandas",
                    "scikit-learn",
                    "catboost",
                    "pyarrow",
                    "joblib",
                )
            },
        },
    )
    print(json.dumps({k: v for k, v in report.items() if k != "descriptive"}, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("train", "confirm"))
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--frozen", type=Path)
    parser.add_argument("--device", choices=("CPU", "GPU"), default="CPU")
    args = parser.parse_args()
    if args.command == "train":
        train_select(args.data, args.output, args.device)
    elif args.frozen is None:
        parser.error("confirm requires --frozen")
    else:
        confirm(args.data, args.frozen, args.output)


if __name__ == "__main__":
    main()
