"""Build an explicit-file private Kaggle training kit; never includes holdout labels."""

from __future__ import annotations

import argparse
import base64
import io
import json
import shutil
import subprocess
import zipfile
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expanded", action="store_true", help="build the R/X expanded-data study")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output must be new")
    dataset = args.output / "dataset"
    kernel = args.output / "kernel"
    dataset.mkdir(parents=True)
    kernel.mkdir()
    for name in ("train.parquet", "validation.parquet", "MANIFEST.json"):
        shutil.copyfile(args.data / name, dataset / name)
    dataset_slug = (
        "criteo-expanded-development-v1" if args.expanded else "criteo-fixed-rule-development-v1"
    )
    kernel_slug = "criteo-expanded-gpu-v1" if args.expanded else "criteo-cost-aware-gpu-v1"
    title = "Criteo expanded" if args.expanded else "Criteo fixed rule"
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    metadata = {
        "id": f"{args.owner}/{dataset_slug}",
        "title": f"{title} development v1",
        "licenses": [{"name": "CC-BY-NC-SA-4.0"}],
        "description": "Private train/validation transformation of Criteo Uplift v2.1. Original source: https://huggingface.co/datasets/criteo/criteo-uplift ; Diemert et al., A Large Scale Benchmark for Uplift Modeling, AdKDD 2018. Features cast to float32; deterministic feature-group role assignment and retention. Confirmation rows are excluded. See MANIFEST.json for provenance. Original data license CC-BY-NC-SA-4.0.",
    }
    (dataset / "dataset-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w", zipfile.ZIP_DEFLATED) as archive:
        sources = (
            "__init__.py",
            "criteo_data.py",
            "cost_aware_benchmark.py",
            "frozen_policy.py",
            "problem_contract.py",
        ) + (("criteo_expanded.py", "criteo_expanded_data.py") if args.expanded else ())
        for name in sources:
            archive.write(Path("src/telco_churn") / name, f"telco_churn/{name}")
    requirements = Path("kaggle/cost_aware.requirements.txt").read_text().splitlines()
    script = f"""import base64, json, os, pathlib, subprocess, sys, traceback, zipfile, io
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"
os.environ["CAUSAL_SOURCE_COMMIT"] = {commit!r}
subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", {", ".join(repr(p) for p in requirements if p)}], check=True)
zipfile.ZipFile(io.BytesIO(base64.b64decode({base64.b64encode(payload.getvalue()).decode()!r}))).extractall("/kaggle/working/source")
sys.path.insert(0, "/kaggle/working/source")
from telco_churn.{"criteo_expanded" if args.expanded else "cost_aware_benchmark"} import train_select
data = next(p.parent for p in pathlib.Path("/kaggle/input").rglob("MANIFEST.json") if (p.parent / "train.parquet").exists())
try:
    train_select(data, pathlib.Path("/kaggle/working/frozen"), device="GPU")
except Exception:
    pathlib.Path("/kaggle/working/FAILURE.txt").write_text(traceback.format_exc())
    raise
"""
    (kernel / "train.py").write_text(script, encoding="utf-8", newline="\n")
    (kernel / "kernel-metadata.json").write_text(
        json.dumps(
            {
                "id": f"{args.owner}/{kernel_slug}",
                "title": "Criteo expanded GPU v1" if args.expanded else "Criteo cost aware GPU v1",
                "code_file": "train.py",
                "language": "python",
                "kernel_type": "script",
                "is_private": True,
                "enable_gpu": True,
                "enable_internet": True,
                "dataset_sources": [metadata["id"]],
                "competition_sources": [],
                "kernel_sources": [],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "dataset": metadata["id"],
                "kernel": f"{args.owner}/{kernel_slug}",
                "confirmation_uploaded": False,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
