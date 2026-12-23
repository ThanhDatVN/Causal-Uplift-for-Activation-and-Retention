"""Check relative Markdown links in the published documentation tree."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)")


def main() -> int:
    paths = [ROOT / "README.md"]
    for directory in ("docs", "reports", "kaggle", "artifacts", "examples"):
        paths.extend(sorted((ROOT / directory).rglob("*.md")))
    errors = []
    for path in paths:
        for link in LINK.findall(path.read_text(encoding="utf-8-sig")):
            if link.startswith("file:"):
                errors.append(f"{path.relative_to(ROOT)}: local-machine URL {link}")
                continue
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", link):
                continue
            target = unquote(link.split("#", 1)[0])
            if target and not (path.parent / target).exists():
                errors.append(f"{path.relative_to(ROOT)}: missing {target}")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"Validated relative links in {len(paths)} Markdown files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
