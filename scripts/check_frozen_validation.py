"""Check cross-environment frozen policy parity without reading confirmation."""

from __future__ import annotations

import argparse
import json
import platform
from importlib.metadata import version
from pathlib import Path

import joblib
import pandas as pd

from telco_churn.cost_aware_benchmark import decisions, net_value, predict_scores
from telco_churn.criteo_data import FEATURES, sha256


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("output must be new")
    selection_path = args.frozen / "SELECTION.json"
    selection = json.loads(selection_path.read_text())
    if sha256(args.frozen / "policy_bundle.joblib") != selection["model_sha256"]:
        raise ValueError("changed model")
    if (
        sha256(args.data / "validation.parquet")
        != selection["data_manifest"]["role_file_sha256"]["validation"]
    ):
        raise ValueError("changed validation data")
    validation = pd.read_parquet(args.data / "validation.parquet")
    scorer = predict_scores
    if selection["study"] == "criteo_expanded_v1":
        from telco_churn.criteo_expanded import predict_scores as expanded_scores

        scorer = expanded_scores
    scores = scorer(joblib.load(args.frozen / "policy_bundle.joblib"), validation[list(FEATURES)])
    checks = {}
    for key in ("challenger", "reference"):
        rule = selection[key]
        policy = decisions(scores[rule["family"]], rule["threshold"])
        value = net_value(
            validation.treatment.to_numpy(),
            validation.conversion.to_numpy(),
            policy,
            selection["primary_cost_ratio"],
        )
        if int(policy.sum()) != rule["contacts"] or abs(value - rule["validation_net"]) > 1e-12:
            raise ValueError(f"{key} decisions differ from frozen validation")
        checks[key] = {
            "family": rule["family"],
            "contacts": int(policy.sum()),
            "validation_net": value,
            "matches": True,
        }
    record = {
        "selection_sha256": sha256(selection_path),
        "source_sha256": sha256(Path(__file__)),
        "confirmation_read": False,
        "checks": checks,
        "python": platform.python_version(),
        "packages": {
            p: version(p)
            for p in ("numpy", "scipy", "pandas", "scikit-learn", "catboost", "pyarrow", "joblib")
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
