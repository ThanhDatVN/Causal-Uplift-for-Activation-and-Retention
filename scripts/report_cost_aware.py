"""Render a frozen cost-aware benchmark result without reopening customer data."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from telco_churn.criteo_data import sha256

NAMES = {
    "control_logistic": "Control Logistic",
    "t_logistic": "T-Logistic",
    "dr_ridge": "DR-Ridge",
    "s_catboost": "S-CatBoost",
    "t_catboost": "T-CatBoost",
    "s_catboost_deep": "S-CatBoost deep",
    "t_catboost_deep": "T-CatBoost deep",
    "r_catboost": "R-CatBoost",
    "x_catboost": "X-CatBoost",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--confirmation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    selection_path = args.frozen / "SELECTION.json"
    result_path = args.confirmation / "RESULT.json"
    selection = json.loads(selection_path.read_text())
    result = json.loads(result_path.read_text())
    if result["selection_sha256"] != sha256(selection_path):
        raise ValueError("result belongs to a different frozen selection")
    if args.output.exists():
        allowed = {
            "SELECTION.json",
            "EXECUTION.json",
            "ORIGINAL_SELECTION.json",
            "INTEROPERABILITY.json",
        }
        if {p.name for p in args.output.iterdir()} - allowed:
            raise ValueError("output must be new or contain only the pre-confirmation freeze")
        existing = args.output / "SELECTION.json"
        if existing.exists() and sha256(existing) != sha256(selection_path):
            raise ValueError("published frozen selection differs")
    args.output.mkdir(parents=True, exist_ok=True)
    for path in (selection_path, result_path, args.confirmation / "OPENED.json"):
        shutil.copyfile(path, args.output / path.name)
    for name in ("SECONDARY_VISIT.json", "EVALUATION_ENVIRONMENT.json"):
        path = args.confirmation / name
        if path.exists():
            sidecar = json.loads(path.read_text())
            if sidecar["selection_sha256"] != sha256(selection_path):
                raise ValueError(f"{name} belongs to a different frozen selection")
            shutil.copyfile(path, args.output / name)
    rows = pd.DataFrame(result["descriptive"])
    rows.to_csv(args.output / "cost_scenarios.csv", index=False, lineterminator="\n")
    validation = pd.DataFrame(selection["validation_grid"])
    validation.to_csv(args.output / "validation_grid.csv", index=False, lineterminator="\n")
    best = (
        validation.sort_values(["validation_net", "contacts"], ascending=[False, True])
        .groupby("family", sort=False)
        .head(1)
    )
    fixed = rows.merge(
        best[["family", "target_share"]], on=["family", "target_share"], validate="many_to_one"
    )
    primary_cost = selection["primary_cost_ratio"]
    summary = fixed[fixed.cost_ratio == primary_cost].copy()
    summary.to_csv(args.output / "policy_summary.csv", index=False, lineterminator="\n")

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(8.5, 4.8), layout="constrained")
    for family, label in NAMES.items():
        points = fixed[fixed.family == family].sort_values("cost_ratio")
        if points.empty:
            continue
        ax.plot(points.cost_ratio * 100, points.net_per_1000, marker="o", markersize=4, label=label)
    ax.axhline(0, color="#777777", lw=0.9, ls="--", label="No contact")
    ax.axvline(primary_cost * 100, color="#777777", lw=0.8, ls=":")
    ax.set(
        xlabel="Contact cost / conversion value (%)",
        ylabel="Net conversion-equivalent / 1,000 eligible",
        title="Frozen thresholds: descriptive cost sensitivity",
    )
    ax.legend(frameon=False, ncol=3 if len(summary) > 5 else 2, fontsize=8.5)
    ax.grid(alpha=0.15)
    fig.savefig(args.output / "cost_frontier.png", dpi=180)
    plt.close(fig)

    contrasts = result["primary_contrasts"]
    fig, ax = plt.subplots(figsize=(8.5, 3.1), layout="constrained")
    for i, (key, label) in enumerate(
        (
            ("reference", "Challenger - adaptive reference"),
            ("no_contact", "Challenger - no contact"),
        )
    ):
        row = contrasts[key]
        point, low, high = (1000 * row[k] for k in ("estimate", "ci_low", "ci_high"))
        ax.errorbar(
            point, i, xerr=[[point - low], [high - point]], fmt="o", color="#2968a3", capsize=5
        )
        ax.text(point, i + 0.16, f"{point:+.3f} [{low:+.3f}, {high:+.3f}]", fontsize=9, ha="center")
    ax.set_yticks([0, 1], ["vs adaptive reference", "vs no contact"])
    ax.axvline(0, color="#777777", lw=1, ls="--")
    ax.set(
        xlabel="Net difference / 1,000 eligible (simultaneous 95% intervals)",
        title="Primary confirmation contrasts",
        ylim=(-0.5, 1.5),
    )
    ax.grid(axis="x", alpha=0.15)
    fig.savefig(args.output / "primary_contrasts.png", dpi=180)
    plt.close(fig)

    challenger, reference = selection["challenger"], selection["reference"]
    count = result["confirmation_units"]
    selected = contrasts["reference"]
    expanded = selection["study"] == "criteo_expanded_v1"
    protocol = "CRITEO_EXPANDED_PROTOCOL.md" if expanded else "FROZEN_POLICY_PROTOCOL.md"
    runner = "EXPANDED.md" if expanded else "COST_AWARE.md"
    bundle_dir = "criteo_expanded_v1" if expanded else "criteo_cost_aware_v1"
    commit = selection.get("source_commit", "381106be4f083a563380cc1b7581a8925d535bf4")
    source_note = (
        f"Training/confirmation source: [commit {commit[:7]}](https://github.com/ThanhDatVN/Causal-Uplift-for-Activation-and-Retention/tree/{commit})."
        if len(commit) == 40 and all(c in "0123456789abcdef" for c in commit)
        else "The source commit was not recorded; source-file digests are in the selection record."
    )
    lines = [
        "# Criteo: expanded-data R/X confirmation"
        if expanded
        else "# Criteo: cost-aware policy confirmation",
        "",
        f"**Decision: `{result['status']}`.** Evaluated once on {count:,} confirmation rows after freezing the validation-selected rules.",
        "",
        f"The challenger is **{NAMES[challenger['family']]}** (validation target {challenger['target_share']:.1%}); the adaptive reference is **{NAMES[reference['family']]}** (target {reference['target_share']:.1%}). The primary contact-cost/conversion-value ratio is **{primary_cost:g}**.",
        "",
        "| Primary contrast | Net difference / 1,000 | Simultaneous 95% interval |",
        "|---|---:|---:|",
    ]
    for key, label in (
        ("reference", "Challenger versus adaptive reference"),
        ("no_contact", "Challenger versus no contact"),
    ):
        row = contrasts[key]
        lines.append(
            f"| {label} | {row['estimate'] * 1000:+.3f} | [{row['ci_low'] * 1000:+.3f}, {row['ci_high'] * 1000:+.3f}] |"
        )
    lines += [
        "",
        f"Actual contacts: challenger **{selected['contacts_a']:,} ({selected['contacts_a'] / count:.2%})**, reference **{selected['contacts_b']:,} ({selected['contacts_b'] / count:.2%})**. Contact-cap check: **{result['contact_cap_pass']}**.",
        "",
        "![Primary confirmation contrasts](primary_contrasts.png)",
        "",
        "## Declared model comparison",
        "",
        "Each row uses that family's best validation threshold at the primary cost. Confirmation values are descriptive; they cannot select a replacement for the frozen challenger.",
        "",
        "| Recipe | Validation target share | Actual confirmation share | Net / 1,000 at primary cost |",
        "|---|---:|---:|---:|",
    ]
    for row in summary.itertuples():
        lines.append(
            f"| {NAMES[row.family]} | {row.target_share:.1%} | {row.contact_rate:.2%} | {row.net_per_1000:+.3f} |"
        )
    audit = selection["assignment_audit"]
    secondary_path = args.confirmation / "SECONDARY_VISIT.json"
    if secondary_path.exists():
        secondary = json.loads(secondary_path.read_text())
        policies = secondary["policies"]
        lines += [
            "",
            "## Secondary activation readout",
            "",
            f"The frozen challenger gives **{policies['challenger']['incremental_visits_per_1000']:+.3f} visits/1,000** versus no contact; the reference gives **{policies['reference']['incremental_visits_per_1000']:+.3f}**. The difference is **{secondary['challenger_minus_reference_visits_per_1000']:+.3f} visits/1,000**. These are descriptive point estimates for the predeclared secondary visit outcome, with zero visit cost and no currency conversion; they do not change the primary conversion decision.",
            "",
        ]
    lines += [
        "",
        "## Cost sensitivity",
        "",
        "Thresholds stay frozen at their primary-cost validation choices. The curves change the cost of contacting the same rule-selected customers. Values use conversion-equivalents rather than an assumed currency or advertiser margin.",
        "",
        "![Cost sensitivity of fixed policies](cost_frontier.png)",
        "",
        "## Design and interpretation",
        "",
        "Only f0–f11 enter the models. Exact feature groups stay in one data role. Exposure and both outcome labels are excluded from features. All training and threshold selection precede confirmation.",
        "",
        f"Training-only assignment diagnostic: CatBoost AUC **{audit['auc']:.4f}**, flag **{audit['flag']}**, on a {audit['n']:,}-row subsample with an independent 30% audit fold. Passing this diagnostic does not establish exchangeability.",
        "",
        "Criteo describes pooled incrementality tests with nonuniform privacy subsampling. Campaign strata and original design probabilities are unavailable. These results concern the released benchmark under IID and exchangeability assumptions; they do not estimate original advertiser profit or establish effectiveness on telecom customers.",
        "",
        "The two primary contrasts share a family-wise 95% Clopper–Pearson/Bonferroni construction. Promotion requires both lower bounds above zero, at least +0.1 net/1,000 versus the adaptive reference, and the contact-cap check. Secondary grids remain descriptive. The historical R1 and batch top-k results are unchanged.",
        "",
        "## Artifacts and reproduction",
        "",
        "- [Frozen selection and training environment](SELECTION.json)",
        "- [Confirmation result](RESULT.json), [opening record](OPENED.json)",
        "- [Validation grid](validation_grid.csv), [policy summary](policy_summary.csv), [cost scenarios](cost_scenarios.csv)",
        f"- [Protocol](../../docs/{protocol}), [runner and CSV scoring](../../kaggle/{runner})",
        "- [Secondary visit readout](SECONDARY_VISIT.json), [evaluation environment and interoperability](EVALUATION_ENVIRONMENT.json)",
        f"- [CPU-ready bundle and example](../../artifacts/benchmarks/{bundle_dir}/MODEL_CARD.md)",
        "",
        source_note
        + " GPU tree fits can vary; exact replay uses the frozen model digest. CSV scoring follows the recorded confirmation decision.",
        "",
        "Source: [Criteo Uplift v2.1](https://huggingface.co/datasets/criteo/criteo-uplift), CC-BY-NC-SA-4.0; Diemert et al., *A Large Scale Benchmark for Uplift Modeling*, AdKDD 2018.",
        "",
    ]
    if (args.output / "EXECUTION.json").exists():
        lines += ["[Execution history](EXECUTION.json)", ""]
    if (args.output / "INTEROPERABILITY.json").exists():
        lines += [
            "[Validation replay before opening fresh confirmation](INTEROPERABILITY.json)",
            "",
        ]
    if (args.output / "ORIGINAL_SELECTION.json").exists():
        lines += [
            "The original training completed before an artifact-transfer failure. The recovery fit preserved both primary rule dictionaries exactly before confirmation. [Original selection](ORIGINAL_SELECTION.json).",
            "",
        ]
    if expanded:
        lines += [
            "The first study's 3,142,412 confirmation rows remain quarantined. Fresh confirmation includes only groups excluded from every original training, validation and confirmation role. Expanded development preserves the original train/validation groups and adds separate previously unused groups.",
            "",
        ]
    (args.output / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    manifest = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "reporter_sha256": sha256(Path(__file__)),
        "files": {p.name: sha256(p) for p in args.output.iterdir() if p.is_file()},
    }
    (args.output / "REPORT_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
