"""Train, freeze, confirm and apply cost-aware individual contact policies.

Training never opens confirmation.parquet. Confirmation is a separate command
requiring a previously written selection and model digest.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from importlib.metadata import version
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .criteo_data import FEATURES, sha256
from .frozen_policy import evaluate_frozen_policies

SEEDS = (20261223, 20261224, 20261225)
FAMILIES = ("control_logistic", "t_logistic", "dr_ridge", "s_catboost", "t_catboost")
SHARES = (0, 0.01, 0.025, 0.05, 0.10, 0.15)
COSTS = (0, 0.0005, 0.001, 0.0025, 0.005, 0.01)
PRIMARY_COST = 0.001


def write_json(path: Path, value: dict | list) -> None:
    path.write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n"
    )


def net_value(a: np.ndarray, y: np.ndarray, policy: np.ndarray, cost: float) -> float:
    """Arm-mean ITT reward minus contact cost, per eligible customer."""
    return float(
        np.mean((policy * y)[a == 1]) - np.mean((policy * y)[a == 0]) - cost * np.mean(policy)
    )


def threshold_grid(scores: np.ndarray) -> list[dict]:
    if not np.isfinite(scores).all() or not len(scores):
        raise ValueError("scores must be nonempty and finite")
    return [
        {
            "target_share": share,
            "threshold": None if share == 0 else float(np.quantile(scores, 1 - share)),
        }
        for share in SHARES
    ]


def decisions(scores: np.ndarray, threshold: float | None) -> np.ndarray:
    return (
        np.zeros(len(scores), dtype="int8")
        if threshold is None
        else (scores > threshold).astype("int8")
    )


def logistic() -> LogisticRegression:
    return LogisticRegression(C=1.0, max_iter=500, solver="lbfgs", random_state=SEEDS[0])


def tree(seed: int, device: str, iterations: int = 400) -> CatBoostClassifier:
    return CatBoostClassifier(
        iterations=iterations,
        depth=6,
        learning_rate=0.05,
        l2_leaf_reg=5,
        loss_function="Logloss",
        random_seed=seed,
        task_type=device,
        thread_count=4,
        verbose=False,
        allow_writing_files=False,
        **({"devices": "0"} if device == "GPU" else {}),
    )


def predict_scores(bundle: dict, features: pd.DataFrame) -> dict[str, np.ndarray]:
    if tuple(features.columns) != FEATURES or not np.isfinite(features.to_numpy()).all():
        raise ValueError("finite f0 through f11 in the declared order are required")
    x = bundle["preprocessor"].transform(features).astype("float32")
    raw = features.to_numpy(dtype="float32")
    models = bundle["models"]
    mu0 = models["control_logistic"].predict_proba(x)[:, 1]
    result = {
        "control_logistic": mu0,
        "t_logistic": models["treated_logistic"].predict_proba(x)[:, 1] - mu0,
        "dr_ridge": models["dr_ridge"].predict(x),
    }
    for family in ("s_catboost", "t_catboost"):
        effects = []
        for entry in models[family]:
            if family == "s_catboost":
                p0 = entry.predict_proba(
                    np.column_stack((raw, np.zeros(len(raw), dtype="float32")))
                )[:, 1]
                p1 = entry.predict_proba(
                    np.column_stack((raw, np.ones(len(raw), dtype="float32")))
                )[:, 1]
            else:
                p0, p1 = (entry[a].predict_proba(raw)[:, 1] for a in (0, 1))
            effects.append(p1 - p0)
        result[family] = np.mean(effects, axis=0)
    return result


def train_select(data: Path, output: Path, *, device: str = "CPU") -> dict:
    if output.exists() and any(output.iterdir()):
        raise ValueError("output must be new or empty")
    output.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((data / "MANIFEST.json").read_text())
    for role in ("train", "validation"):
        if sha256(data / f"{role}.parquet") != manifest["role_file_sha256"][role]:
            raise ValueError(f"changed {role} data")
    train = pd.read_parquet(data / "train.parquet")
    validation = pd.read_parquet(data / "validation.parquet")
    if set(train.feature_group) & set(validation.feature_group):
        raise ValueError("feature groups cross role boundary")
    xraw = train[list(FEATURES)]
    a, y = train.treatment.to_numpy(), train.conversion.to_numpy()
    av, yv = validation.treatment.to_numpy(), validation.conversion.to_numpy()
    preprocessor = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    x = preprocessor.fit_transform(xraw).astype("float32")
    models, timings = {}, {}
    start = time.perf_counter()
    for arm, key in ((0, "control_logistic"), (1, "treated_logistic")):
        models[key] = logistic().fit(x[a == arm], y[a == arm])
    timings["linear_arm_models"] = time.perf_counter() - start
    print("Linear arm models fitted", flush=True)
    start = time.perf_counter()
    mu = np.zeros((len(train), 2))
    folds = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEEDS[0])
    for fit, held in folds.split(x, 2 * a + y):
        for arm in (0, 1):
            use = fit[a[fit] == arm]
            nuisance = logistic().fit(x[use], y[use])
            mu[held, arm] = nuisance.predict_proba(x[held])[:, 1]
    e = float(a.mean())
    pseudo = mu[:, 1] - mu[:, 0] + a * (y - mu[:, 1]) / e - (1 - a) * (y - mu[:, 0]) / (1 - e)
    models["dr_ridge"] = Ridge(alpha=10).fit(x, pseudo)
    timings["dr_ridge_crossfit"] = time.perf_counter() - start
    del mu, pseudo, x
    raw = xraw.to_numpy(dtype="float32")
    for family in ("s_catboost", "t_catboost"):
        start = time.perf_counter()
        models[family] = []
        for seed in SEEDS:
            if family == "s_catboost":
                fitted = tree(seed, device).fit(np.column_stack((raw, a)), y)
            else:
                fitted = {arm: tree(seed, device).fit(raw[a == arm], y[a == arm]) for arm in (0, 1)}
            models[family].append(fitted)
            print(f"Fitted {family} seed {seed}", flush=True)
        timings[family] = time.perf_counter() - start
    # Assignment diagnostic uses only training features and assignment labels.
    audit_ids = np.random.default_rng(SEEDS[0]).choice(
        len(train), min(500_000, len(train)), replace=False
    )
    fit, held = train_test_split(
        audit_ids, test_size=0.3, random_state=SEEDS[0], stratify=a[audit_ids]
    )
    audit = tree(SEEDS[0], device, iterations=200).fit(raw[fit], a[fit])
    audit_auc = float(roc_auc_score(a[held], audit.predict_proba(raw[held])[:, 1]))
    bundle = {
        "preprocessor": preprocessor,
        "models": models,
        "features": FEATURES,
        "dataset": "criteo_uplift_v2.1",
        "seeds": SEEDS,
    }
    scores = predict_scores(bundle, validation[list(FEATURES)])
    rows = []
    for family in FAMILIES:
        for rule in threshold_grid(scores[family]):
            policy = decisions(scores[family], rule["threshold"])
            rows.append(
                dict(
                    family=family,
                    **rule,
                    contacts=int(policy.sum()),
                    contact_rate=float(policy.mean()),
                    validation_net=net_value(av, yv, policy, PRIMARY_COST),
                )
            )

    def best(allowed):
        candidates = [row for row in rows if row["family"] in allowed]
        return min(
            candidates,
            key=lambda r: (-r["validation_net"], r["contacts"], FAMILIES.index(r["family"])),
        )

    selection = {
        "study": "criteo_cost_aware_fixed_rule_v1",
        "primary_cost_ratio": PRIMARY_COST,
        "challenger": best(FAMILIES[1:]),
        "reference": best(FAMILIES[:1]),
        "validation_grid": rows,
        "data_manifest": manifest,
        "assignment_audit": {
            "training_only": True,
            "n": len(audit_ids),
            "auc": audit_auc,
            "flag": bool(audit_auc > 0.55),
            "note": "Predictability diagnostic; passing does not establish exchangeability.",
        },
        "training": {
            "rows": len(train),
            "validation_rows": len(validation),
            "training_propensity_working": e,
            "fit_seconds": timings,
            "device": device,
        },
        "environment": {
            p: version(p)
            for p in ("numpy", "scipy", "pandas", "scikit-learn", "catboost", "pyarrow")
        },
        "python": platform.python_version(),
        "source_sha256": sha256(Path(__file__)),
        "confirmation_opened": False,
    }
    joblib.dump(bundle, output / "policy_bundle.joblib", compress=3)
    selection["model_sha256"] = sha256(output / "policy_bundle.joblib")
    write_json(output / "SELECTION.json", selection)
    print(
        json.dumps(
            {k: selection[k] for k in ("challenger", "reference", "assignment_audit", "training")},
            indent=2,
        )
    )
    return selection


def confirm(data: Path, frozen: Path, output: Path) -> dict:
    if output.exists() and any(output.iterdir()):
        raise ValueError("confirmation output must be new or empty")
    selection = json.loads((frozen / "SELECTION.json").read_text())
    if selection["source_sha256"] != sha256(Path(__file__)):
        raise ValueError("benchmark source differs from the frozen selection")
    if sha256(frozen / "policy_bundle.joblib") != selection["model_sha256"]:
        raise ValueError("model differs from the frozen selection")
    if (
        sha256(data / "confirmation.parquet")
        != selection["data_manifest"]["role_file_sha256"]["confirmation"]
    ):
        raise ValueError("confirmation differs from the frozen data manifest")
    output.mkdir(parents=True, exist_ok=True)
    # A durable marker precedes reading outcomes; failed attempts remain visible.
    write_json(output / "OPENED.json", {"selection_sha256": sha256(frozen / "SELECTION.json")})
    frame = pd.read_parquet(data / "confirmation.parquet")
    bundle = joblib.load(frozen / "policy_bundle.joblib")
    scores = predict_scores(bundle, frame[list(FEATURES)])
    evaluation = pd.DataFrame(
        {
            "unit_id": frame.unit_id,
            "treatment": frame.treatment,
            "outcome": frame.conversion,
            "no_contact": 0,
        }
    )
    for key in ("challenger", "reference"):
        rule = selection[key]
        evaluation[key] = decisions(scores[rule["family"]], rule["threshold"])
    primary = {
        reference: evaluate_frozen_policies(
            evaluation,
            policy_a="challenger",
            policy_b=reference,
            cost_ratio=PRIMARY_COST,
            family_size=2,
        ).to_dict()
        for reference in ("reference", "no_contact")
    }
    cap_pass = bool(evaluation.challenger.mean() <= 0.2 and evaluation.reference.mean() <= 0.2)
    qualified = (
        cap_pass
        and all(p["ci_low"] > 0 for p in primary.values())
        and primary["reference"]["estimate"] >= 0.0001
    )
    descriptive = []
    for row in selection["validation_grid"]:
        policy = decisions(scores[row["family"]], row["threshold"])
        for cost in COSTS:
            descriptive.append(
                {
                    "family": row["family"],
                    "target_share": row["target_share"],
                    "cost_ratio": cost,
                    "contact_rate": float(policy.mean()),
                    "net_per_1000": 1000
                    * net_value(
                        evaluation.treatment.to_numpy(), evaluation.outcome.to_numpy(), policy, cost
                    ),
                }
            )
    report = {
        "study": selection["study"],
        "selection_sha256": sha256(frozen / "SELECTION.json"),
        "primary_contrasts": primary,
        "contact_cap_pass": cap_pass,
        "status": "BENCHMARK_RULE_QUALIFIED" if qualified else "NO_PROMOTION",
        "assignment_audit": selection["assignment_audit"],
        "causal_interpretation": "Conditional on released-benchmark exchangeability and IID assumptions; not verified advertiser effects.",
        "descriptive": descriptive,
        "confirmation_units": len(frame),
    }
    write_json(output / "RESULT.json", report)
    print(json.dumps({k: v for k, v in report.items() if k != "descriptive"}, indent=2))
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fit = commands.add_parser("train")
    fit.add_argument("--data", type=Path, required=True)
    fit.add_argument("--output", type=Path, required=True)
    fit.add_argument("--device", choices=("CPU", "GPU"), default="CPU")
    evaluate = commands.add_parser("confirm")
    evaluate.add_argument("--data", type=Path, required=True)
    evaluate.add_argument("--frozen", type=Path, required=True)
    evaluate.add_argument("--output", type=Path, required=True)
    score = commands.add_parser("score")
    score.add_argument("--frozen", type=Path, required=True)
    score.add_argument("--input", type=Path, required=True)
    score.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "train":
        train_select(args.data, args.output, device=args.device)
    elif args.command == "confirm":
        confirm(args.data, args.frozen, args.output)
    else:
        selection = json.loads((args.frozen / "SELECTION.json").read_text())
        if sha256(args.frozen / "policy_bundle.joblib") != selection["model_sha256"]:
            raise ValueError("changed model bundle")
        frame = pd.read_csv(args.input)
        if "unit_id" not in frame or frame.unit_id.isna().any() or frame.unit_id.duplicated().any():
            raise ValueError("input needs a unique, non-null unit_id")
        scores = predict_scores(
            joblib.load(args.frozen / "policy_bundle.joblib"), frame[list(FEATURES)]
        )
        rule = selection["challenger"]
        result = pd.DataFrame(
            {
                "unit_id": frame.unit_id,
                "score": scores[rule["family"]],
                "contact": decisions(scores[rule["family"]], rule["threshold"]),
            }
        )
        if result.contact.mean() > 0.2:
            raise ValueError(
                "frozen rule exceeds 20% contact cap on this cohort; recalibration required"
            )
        result.to_csv(args.output, index=False, lineterminator="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
