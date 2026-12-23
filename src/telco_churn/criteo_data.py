"""Pinned, streaming Criteo v2.1 preparation with feature-group role isolation."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

FEATURES = tuple(f"f{i}" for i in range(12))
LABELS = ("treatment", "conversion", "visit", "exposure")
RAW_SHA256 = "2716e1bf0fd157a93b5bf86924d9088419dfbac2022c6cd90030220634f616dc"
SOURCE = "https://huggingface.co/datasets/criteo/criteo-uplift/resolve/main/criteo-research-uplift-v2.1.csv.gz"
ROLES = ("train", "validation", "confirmation")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def fetch(destination: Path) -> None:
    """Download the publisher file atomically and verify its pinned digest."""
    if destination.exists():
        if sha256(destination) != RAW_SHA256:
            raise ValueError("existing raw file has an unexpected checksum")
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".download")
    with urlopen(SOURCE + "?download=true", timeout=60) as response, temporary.open("wb") as stream:
        for block in iter(lambda: response.read(4 << 20), b""):
            stream.write(block)
    if sha256(temporary) != RAW_SHA256:
        raise ValueError("download checksum differs from the pinned publisher file")
    temporary.replace(destination)


def feature_roles(features: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Feature-identical rows share both the role and its retention decision.

    Hashing is a deterministic partition, not an identity or privacy guarantee.
    Normalize signed zero before hashing. Pin pandas in the resulting manifest.
    """
    if tuple(features.columns) != FEATURES:
        raise ValueError("exactly f0 through f11, in order, are required")
    normalized = features.astype("float32").copy()
    if not np.isfinite(normalized.to_numpy()).all():
        raise ValueError("Criteo features must be finite")
    normalized[normalized == 0] = 0.0
    groups = pd.util.hash_pandas_object(normalized, index=False).to_numpy(dtype="uint64")
    bucket = groups % np.uint64(100)
    # A fixed second integer hash controls retention independently of row order.
    mixed = groups ^ np.uint64(0x9E3779B97F4A7C15)
    with np.errstate(over="ignore"):
        mixed = (mixed ^ (mixed >> 30)) * np.uint64(0xBF58476D1CE4E5B9)
        mixed = (mixed ^ (mixed >> 27)) * np.uint64(0x94D049BB133111EB)
    keep_bucket = (mixed ^ (mixed >> 31)) % np.uint64(100)
    role = np.full(len(features), "excluded", dtype="U12")
    role[(bucket < 50) & (keep_bucket < 30)] = "train"
    role[(bucket >= 50) & (bucket < 70) & (keep_bucket < 30)] = "validation"
    role[(bucket >= 70) & (keep_bucket < 75)] = "confirmation"
    return role, groups


def prepare(raw: Path, output: Path, *, chunksize: int = 250_000) -> dict:
    if output.exists() and any(output.iterdir()):
        raise ValueError("output must be new or empty")
    if sha256(raw) != RAW_SHA256:
        raise ValueError("raw file does not match the pinned publisher file")
    output.mkdir(parents=True, exist_ok=True)
    counts = dict.fromkeys((*ROLES, "excluded"), 0)
    id_hashes = {role: hashlib.sha256() for role in ROLES}
    writers = {}
    offset = 0
    try:
        for chunk in pd.read_csv(
            raw,
            dtype={**dict.fromkeys(FEATURES, "float32"), **dict.fromkeys(LABELS, "int8")},
            chunksize=chunksize,
        ):
            if set(chunk.columns) != set(FEATURES + LABELS):
                raise ValueError("unexpected publisher schema")
            role, groups = feature_roles(chunk[list(FEATURES)])
            chunk["unit_id"] = np.arange(offset, offset + len(chunk), dtype="int64")
            chunk["feature_group"] = groups
            offset += len(chunk)
            for name in ROLES:
                selected = chunk.loc[role == name].copy()
                counts[name] += len(selected)
                id_hashes[name].update(selected.unit_id.to_numpy(dtype="<i8").tobytes())
                table = pa.Table.from_pandas(selected, preserve_index=False)
                if name not in writers:
                    writers[name] = pq.ParquetWriter(output / f"{name}.parquet", table.schema)
                writers[name].write_table(table)
            counts["excluded"] += int((role == "excluded").sum())
            print(f"Prepared {offset:,} rows (confirmation outcomes not summarized)", flush=True)
    finally:
        for writer in writers.values():
            writer.close()
    manifest = {
        "dataset": "criteo_uplift_v2.1",
        "source": SOURCE,
        "raw_sha256": RAW_SHA256,
        "raw_rows": offset,
        "role_counts": counts,
        "role_unit_id_sha256": {k: v.hexdigest() for k, v in id_hashes.items()},
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "source_sha256": sha256(Path(__file__)),
        "protocol_sha256": sha256(Path("docs/FROZEN_POLICY_PROTOCOL.md")),
        "role_file_sha256": {r: sha256(output / f"{r}.parquet") for r in ROLES},
        "confirmation_outcomes_inspected": False,
    }
    (output / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=Path("data/raw/criteo-uplift-v2.1.csv.gz"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/criteo-v2.1"))
    parser.add_argument("--fetch", action="store_true", help="fetch the pinned raw file if absent")
    args = parser.parse_args(argv)
    if args.fetch:
        fetch(args.raw)
    manifest = prepare(args.raw, args.output)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
