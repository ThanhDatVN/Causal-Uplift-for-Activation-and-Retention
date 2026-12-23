"""Build a private-upload Kaggle input from checksum-pinned local artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KAGGLE = ROOT / "kaggle"
DEST = ROOT / "dist" / "kaggle_nested_learner_cpu_20261002.zip"
FILES = {
    "data/raw/lenta.csv.gz": (ROOT / "data/raw/lenta.csv.gz", "b531544f6c072d22f232d91e20ffcaca265acf224e02687502a40e6d56135682"),
    "data/raw/hillstrom.csv": (ROOT / "data/raw/hillstrom.csv", "0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece"),
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", type=Path, required=True, help="Wheel built from this checkout")
    args = parser.parse_args()
    wheel = args.wheel.resolve()
    if not wheel.is_file() or wheel.suffix != ".whl":
        parser.error("--wheel must name an existing Python wheel")
    with zipfile.ZipFile(wheel) as archive:
        source = archive.read("telco_churn/learner_comparison.py")
    if hashlib.sha256(source).hexdigest() != "709cdc7cb859756e28c34942b41d0d12e7ece6315742f1b3779c650a66b0bcdd":
        raise RuntimeError("wheel learner source differs from the frozen R4 protocol")
    files = {**FILES, wheel.name: (wheel, sha(wheel))}
    for name, (path, expected) in files.items():
        if not path.is_file() or sha(path) != expected:
            raise RuntimeError(f"missing or changed input: {name} ({path})")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(DEST, "w") as bundle:
        for name, (path, _) in files.items():
            bundle.write(path, name, compress_type=zipfile.ZIP_STORED if name.endswith(".gz") else zipfile.ZIP_DEFLATED)
        for path in (KAGGLE / "run_learner.py", KAGGLE / "verify_return.py", KAGGLE / "requirements.txt", KAGGLE / "README.md", KAGGLE / "full_lenta_cpu.ipynb"):
            bundle.write(path, path.name, compress_type=zipfile.ZIP_DEFLATED)
        bundle.writestr("INPUT_MANIFEST.json", json.dumps({name: expected for name, (_, expected) in files.items()}, indent=2) + "\n")
    with zipfile.ZipFile(DEST) as bundle:
        bad = bundle.testzip()
        if bad:
            raise RuntimeError(f"corrupt bundle member: {bad}")
    print(json.dumps({"path": str(DEST), "bytes": DEST.stat().st_size, "sha256": sha(DEST)}, indent=2))


if __name__ == "__main__":
    main()
