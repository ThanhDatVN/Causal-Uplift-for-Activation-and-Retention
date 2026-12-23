"""Descriptive visit readout for the already frozen primary Criteo policies."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd

from telco_churn.cost_aware_benchmark import decisions, net_value, predict_scores
from telco_churn.criteo_data import FEATURES, sha256


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--primary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    selection_path = args.frozen / "SELECTION.json"
    selection = json.loads(selection_path.read_text())
    primary = json.loads(args.primary.read_text())
    if args.output.exists():
        raise ValueError("output must be new")
    if primary["selection_sha256"] != sha256(selection_path):
        raise ValueError("primary result and frozen selection differ")
    if sha256(args.frozen / "policy_bundle.joblib") != selection["model_sha256"]:
        raise ValueError("changed model")
    raw = args.data / "confirmation.parquet"
    if sha256(raw) != selection["data_manifest"]["role_file_sha256"]["confirmation"]:
        raise ValueError("changed confirmation file")
    frame = pd.read_parquet(raw)
    scores = predict_scores(
        joblib.load(args.frozen / "policy_bundle.joblib"), frame[list(FEATURES)]
    )
    values = {}
    for key, expected in (("challenger", "contacts_a"), ("reference", "contacts_b")):
        rule = selection[key]
        policy = decisions(scores[rule["family"]], rule["threshold"])
        if int(policy.sum()) != primary["primary_contrasts"]["reference"][expected]:
            raise ValueError("primary decisions do not replay")
        values[key] = {
            "family": rule["family"],
            "contacts": int(policy.sum()),
            "incremental_visits_per_1000": 1000
            * net_value(frame.treatment.to_numpy(), frame.visit.to_numpy(), policy, 0),
        }
    report = {
        "role": "predeclared_secondary_visit_readout_descriptive_only",
        "selection_sha256": sha256(selection_path),
        "primary_result_sha256": sha256(args.primary),
        "source_sha256": sha256(Path(__file__)),
        "n_units": len(frame),
        "cost_ratio": 0,
        "unit": "incremental visits per 1000 eligible; no monetary conversion",
        "policies": values,
        "challenger_minus_reference_visits_per_1000": values["challenger"][
            "incremental_visits_per_1000"
        ]
        - values["reference"]["incremental_visits_per_1000"],
        "affects_primary_decision": False,
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
