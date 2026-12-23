"""Render the README figure from recorded Criteo confirmation artifacts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
STUDIES = (
    ("criteo_cost_aware", "Initial study", "T-Logistic"),
    ("criteo_expanded", "Expanded study", "S-CatBoost"),
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    rows = []
    sources = {}
    for directory, label, model in STUDIES:
        folder = ROOT / "reports" / directory
        result_path = folder / "RESULT.json"
        selection_path = folder / "SELECTION.json"
        result = json.loads(result_path.read_text(encoding="utf-8"))
        if result["selection_sha256"] != digest(selection_path):
            raise ValueError(f"Selection/result mismatch: {directory}")
        contrast = result["primary_contrasts"]["reference"]
        rows.append(
            {
                "study": directory,
                "label": label,
                "challenger": model,
                "status": result["status"],
                **{key: contrast[key] for key in ("estimate", "ci_low", "ci_high", "n_units")},
            }
        )
        for path in (result_path, selection_path):
            sources[path.relative_to(ROOT).as_posix()] = digest(path)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    fig, ax = plt.subplots(figsize=(11.5, 4.3))
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#f6f8fa")
    for position, row in zip((1, 0), rows, strict=True):
        estimate = 1000 * row["estimate"]
        low, high = 1000 * row["ci_low"], 1000 * row["ci_high"]
        ax.errorbar(
            estimate,
            position,
            xerr=[[estimate - low], [high - estimate]],
            fmt="o",
            color="#0969da",
            markersize=8,
            capsize=6,
            linewidth=2.5,
            zorder=3,
        )
        ax.text(
            0.175,
            position,
            f"{estimate:+.3f}  [{low:+.3f}, {high:+.3f}]\n{row['status']}",
            va="center",
            fontsize=10,
            color="#24292f",
        )
    ax.axvline(0, color="#57606a", linewidth=1.3)
    ax.axvline(0.1, color="#9a6700", linestyle="--", linewidth=1.4)
    ax.set_yticks(
        [1, 0],
        [f"{r['label']} / {r['challenger']}\nn = {r['n_units']:,}" for r in rows],
    )
    ax.set(xlim=(-0.17, 0.17), ylim=(-0.55, 1.55))
    ax.set_xlabel("Net conversion-equivalents per 1,000 eligible customers", labelpad=12)
    ax.grid(axis="x", color="#d8dee4", linewidth=0.6)
    ax.tick_params(axis="y", length=0, pad=12)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.suptitle(
        "Criteo: frozen-policy confirmation", x=0.04, y=0.98, ha="left", weight="bold", size=16
    )
    fig.legend(
        handles=[
            Line2D([0], [0], color="#57606a", label="No difference"),
            Line2D([0], [0], color="#9a6700", linestyle="--", label="Practical threshold: +0.1"),
        ],
        loc="upper left",
        bbox_to_anchor=(0.03, 0.91),
        ncol=2,
        frameon=False,
        fontsize=10,
    )
    fig.text(
        0.04,
        0.025,
        "Points: challenger minus reference. Bars: simultaneous 95% intervals within each study."
        "\nDistinct confirmation cohorts; absolute values across studies are not a learning curve.",
        color="#57606a",
        size=9,
    )
    fig.subplots_adjust(left=0.29, right=0.74, top=0.74, bottom=0.26)
    destination = ROOT / "docs" / "assets"
    destination.mkdir(parents=True, exist_ok=True)
    output = destination / "criteo-confirmation.png"
    fig.savefig(output, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    metadata = {
        "description": "Recorded challenger-reference contrasts; no refitting or reselection.",
        "source_sha256": sources,
        "figure_sha256": digest(output),
        "renderer_sha256": digest(Path(__file__)),
        "matplotlib": matplotlib.__version__,
        "studies": rows,
    }
    (destination / "criteo-confirmation.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(output.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
