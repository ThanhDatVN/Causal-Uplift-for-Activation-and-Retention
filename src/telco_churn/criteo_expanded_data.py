"""Expanded development with an outcome-uninspected second Criteo confirmation."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from .criteo_data import FEATURES, LABELS, RAW_SHA256, ROLES, feature_roles, sha256


def expanded_roles(features: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    original, groups = feature_roles(features)
    mixed = groups ^ np.uint64(0xD1B54A32D192ED03)
    with np.errstate(over="ignore"):
        mixed = (mixed ^ (mixed >> 30)) * np.uint64(0xBF58476D1CE4E5B9)
        mixed = (mixed ^ (mixed >> 27)) * np.uint64(0x94D049BB133111EB)
    bucket = (mixed ^ (mixed >> 31)) % np.uint64(100)
    roles = original.copy()
    roles[original == "confirmation"] = "quarantined"
    fresh = original == "excluded"
    roles[fresh & (bucket < 40)] = "train"
    roles[fresh & (bucket >= 40) & (bucket < 55)] = "validation"
    roles[fresh & (bucket >= 55)] = "confirmation"
    return roles, groups, original


def prepare(raw: Path, previous: Path, output: Path) -> dict:
    if output.exists() and any(output.iterdir()):
        raise ValueError("output must be new or empty")
    prior = json.loads(previous.read_text())
    if sha256(raw) != RAW_SHA256 or prior["raw_sha256"] != RAW_SHA256:
        raise ValueError("raw data differs from pinned source")
    if prior["pandas"] != pd.__version__:
        raise ValueError("feature-group hashing requires the original pandas version")
    output.mkdir(parents=True, exist_ok=True)
    counts = dict.fromkeys((*ROLES, "quarantined"), 0)
    old_counts = dict.fromkeys((*ROLES, "excluded"), 0)
    hashes = {r: hashlib.sha256() for r in ROLES}
    writers = {}
    offset = 0
    try:
        for chunk in pd.read_csv(
            raw,
            dtype={**dict.fromkeys(FEATURES, "float32"), **dict.fromkeys(LABELS, "int8")},
            chunksize=250_000,
        ):
            roles, groups, old_roles = expanded_roles(chunk[list(FEATURES)])
            chunk["unit_id"] = np.arange(offset, offset + len(chunk), dtype="int64")
            chunk["feature_group"] = groups
            offset += len(chunk)
            for name in old_counts:
                old_counts[name] += int((old_roles == name).sum())
            counts["quarantined"] += int((roles == "quarantined").sum())
            for name in ROLES:
                selected = chunk.loc[roles == name].copy()
                counts[name] += len(selected)
                hashes[name].update(selected.unit_id.to_numpy(dtype="<i8").tobytes())
                table = pa.Table.from_pandas(selected, preserve_index=False)
                if name not in writers:
                    writers[name] = pq.ParquetWriter(output / f"{name}.parquet", table.schema)
                writers[name].write_table(table)
            print(f"Prepared {offset:,}; fresh confirmation labels not summarized", flush=True)
    finally:
        for writer in writers.values():
            writer.close()
    if old_counts != prior["role_counts"] or offset != prior["raw_rows"]:
        raise ValueError("original roles changed; expanded outputs are invalid")
    manifest = {
        "dataset": "criteo_uplift_v2.1_expanded",
        "raw_sha256": RAW_SHA256,
        "raw_rows": offset,
        "role_counts": counts,
        "original_role_counts": old_counts,
        "previous_manifest_sha256": sha256(previous),
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "role_unit_id_sha256": {k: v.hexdigest() for k, v in hashes.items()},
        "role_file_sha256": {r: sha256(output / f"{r}.parquet") for r in ROLES},
        "source_sha256": sha256(Path(__file__)),
        "protocol_sha256": sha256(Path("docs/CRITEO_EXPANDED_PROTOCOL.md")),
        "confirmation_outcomes_inspected": False,
    }
    (output / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=Path("data/raw/criteo-uplift-v2.1.csv.gz"))
    parser.add_argument(
        "--previous", type=Path, default=Path("data/processed/criteo-v2.1/MANIFEST.json")
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.raw, args.previous, args.output), indent=2))


if __name__ == "__main__":
    main()
