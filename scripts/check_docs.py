"""Check relative Markdown links in the published documentation tree."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)")


def _path_parts(node: ast.AST) -> list[str]:
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return _path_parts(node.left) + _path_parts(node.right)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    return []


def main() -> int:
    paths = sorted(ROOT.glob("README*.md"))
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
    references = set()
    for directory in ("src", "scripts", "kaggle"):
        for source in (ROOT / directory).rglob("*.py"):
            for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
                parts = _path_parts(node)
                if "docs" in parts and parts[-1].endswith(".md"):
                    references.add((source, Path(*parts[parts.index("docs") :])))
                if (
                    isinstance(node, ast.Constant)
                    and isinstance(node.value, str)
                    and node.value.startswith("docs/")
                    and node.value.endswith(".md")
                ):
                    references.add((source, Path(node.value)))
    for source, target in sorted(references):
        if not (ROOT / target).exists():
            errors.append(f"{source.relative_to(ROOT)}: missing document reference {target}")
    if errors:
        print("\n".join(errors))
        return 1
    print(
        f"Validated {len(paths)} Markdown files and {len(references)} source document references."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
