#!/usr/bin/env python3
"""Validate required community files and local Markdown links."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md",
    "LICENSE",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "GOVERNANCE.md",
    "MAINTAINERS.md",
    "SECURITY.md",
    "SUPPORT.md",
    "docs/WHY.md",
    "docs/PROJECT_PLAN.md",
    "docs/WORKLOAD_MATRIX.md",
)
LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")


def main() -> int:
    errors: list[str] = []

    for relative in REQUIRED:
        if not (ROOT / relative).is_file():
            errors.append(f"missing required file: {relative}")

    for path in sorted(ROOT.rglob("*.md")):
        relative = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8")

        for number, line in enumerate(text.splitlines(), start=1):
            if line.rstrip() != line:
                errors.append(f"{relative}:{number}: trailing whitespace")
            if HAN.search(line):
                errors.append(
                    f"{relative}:{number}: public project documentation "
                    "must use English"
                )

        for match in LINK.finditer(text):
            target = match.group(1).split("#", 1)[0]
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"{relative}: broken local link: {target}")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    print("community files and local Markdown links are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
