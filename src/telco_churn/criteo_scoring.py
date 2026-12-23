"""Apply the policy retained by a recorded benchmark decision to a compatible CSV."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .cost_aware_benchmark import decisions, predict_scores
from .criteo_data import FEATURES, sha256


def score_snapshot(frozen: Path, decision: Path, source: Path, output: Path) -> dict:
    selection_path = frozen / "SELECTION.json"
    selection = json.loads(selection_path.read_text())
    result = json.loads(decision.read_text())
    if result["selection_sha256"] != sha256(selection_path):
        raise ValueError("decision and frozen selection do not match")
    if result["status"] not in {"BENCHMARK_RULE_QUALIFIED", "NO_PROMOTION"}:
        raise ValueError("unknown benchmark decision status")
    if sha256(frozen / "policy_bundle.joblib") != selection["model_sha256"]:
        raise ValueError("model differs from the frozen selection")
    metadata_path = output.with_suffix(output.suffix + ".metadata.json")
    if output.exists() or metadata_path.exists():
        raise ValueError("output and metadata paths must be new")
    frame = pd.read_csv(
        source,
        dtype={"unit_id": str, **dict.fromkeys(FEATURES, "float32")},
        keep_default_na=False,
    )
    if set(frame.columns) != {"unit_id", *FEATURES} or frame.empty:
        raise ValueError("CSV must contain unit_id and f0 through f11 only, with at least one row")
    if frame.unit_id.str.strip().eq("").any() or frame.unit_id.duplicated().any():
        raise ValueError("unit_id must be nonempty and unique; leading zeros are preserved")
    if not np.isfinite(frame[list(FEATURES)].to_numpy()).all():
        raise ValueError("features must be finite")
    role = "challenger" if result["status"] == "BENCHMARK_RULE_QUALIFIED" else "reference"
    rule = selection[role]
    bundle = joblib.load(frozen / "policy_bundle.joblib")
    if rule["family"] in {"control_logistic", "t_logistic", "dr_ridge"}:
        # A retained linear rule does not need to run the tree ensembles.
        x = bundle["preprocessor"].transform(frame[list(FEATURES)]).astype("float32")
        if rule["family"] == "dr_ridge":
            scores = bundle["models"]["dr_ridge"].predict(x)
        else:
            p0 = bundle["models"]["control_logistic"].predict_proba(x)[:, 1]
            scores = (
                p0
                if rule["family"] == "control_logistic"
                else bundle["models"]["treated_logistic"].predict_proba(x)[:, 1] - p0
            )
    else:
        if rule["family"] in {"s_catboost", "t_catboost"}:
            scores = predict_scores(bundle, frame[list(FEATURES)])[rule["family"]]
        else:
            from .criteo_expanded import predict_scores as expanded_scores

            scores = expanded_scores(bundle, frame[list(FEATURES)], families=(rule["family"],))[
                rule["family"]
            ]
    contact = decisions(scores, rule["threshold"])
    if contact.mean() > 0.2:
        raise ValueError("frozen rule exceeds the 20% cohort contact cap; recalibration required")
    scored = pd.DataFrame(
        {
            "unit_id": frame.unit_id,
            "score": scores,
            "contact": contact,
            "reason": np.where(contact, "above_frozen_threshold", "below_frozen_threshold"),
        }
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    scored.to_csv(output, index=False, lineterminator="\n")
    metadata = {
        "status": result["status"],
        "policy_role": role,
        "family": rule["family"],
        "score_kind": "outcome_ranking"
        if rule["family"] == "control_logistic"
        else "reward_difference",
        "threshold": rule["threshold"],
        "n_units": len(frame),
        "contacts": int(contact.sum()),
        "contact_rate": float(contact.mean()),
        "model_sha256": selection["model_sha256"],
        "selection_sha256": sha256(selection_path),
        "decision_sha256": sha256(decision),
        "input_sha256": sha256(source),
        "output_sha256": sha256(output),
        "scope": "compatible Criteo benchmark features; effectiveness on a new population is unverified",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8", newline="\n")
    return metadata


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--decision", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    print(json.dumps(score_snapshot(args.frozen, args.decision, args.input, args.output), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
