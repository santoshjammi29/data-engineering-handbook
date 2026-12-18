#!/usr/bin/env python3
"""Repository-wide property & invariant checker for data-engineering-handbook CI.

Encodes recurring past bug classes as fast (<0.5s) stdlib invariants:
1. Zero local file:/// URIs in Markdown files.
2. Mermaid syntax safety (no unquoted parens in link labels, no semicolons in sequenceDiagram notes).
3. Exact whiteboard gallery bijection (every assets/whiteboards/*.webp is indexed & >20 KB; zero sub-track duplicates).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".venv", ".ruff_cache", ".worktrees", "node_modules", "__pycache__"}


def iter_markdown_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*.md"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        files.append(path)
    return sorted(files)


def check_invariants() -> list[str]:
    violations: list[str] = []

    # 1 & 2: Markdown file:/// URI check + Mermaid safety
    for md in iter_markdown_files():
        rel = md.relative_to(ROOT).as_posix()
        text = md.read_text(encoding="utf-8", errors="ignore")
        if "file:///" in text:
            violations.append(f"Local file:/// URI found in {rel}")

        for match in re.finditer(r"```mermaid\n(.*?)```", text, re.DOTALL):
            block = match.group(1)
            lines = block.splitlines()
            is_seq = bool(lines) and "sequenceDiagram" in lines[0]
            for line in lines:
                for lbl in re.findall(r"-->\|([^|\"]+)\|", line):
                    if "(" in lbl or ")" in lbl:
                        violations.append(f"Unquoted parens in Mermaid link label ({rel}): {lbl[:60]}")
                if is_seq and re.match(r"^\s*Note\b", line) and ";" in line:
                    violations.append(f"Semicolon in sequenceDiagram Note ({rel}): {line.strip()[:60]}")

    # 3: Canonical root whiteboard gallery bijection & no duplicate sub-track folders
    wb_dir = ROOT / "assets" / "whiteboards"
    disk_webps = {p.name for p in wb_dir.glob("*.webp")}
    for wb in sorted(wb_dir.glob("*.webp")):
        if wb.stat().st_size <= 20_000:
            violations.append(f"Whiteboard asset too small (<20KB): {wb.name}")

    gallery_readme = (wb_dir / "README.md").read_text(encoding="utf-8")
    indexed_webps = set(re.findall(r"\b([\w-]+\.webp)\b", gallery_readme))
    missing_from_readme = sorted(disk_webps - indexed_webps)
    missing_from_disk = sorted(indexed_webps - disk_webps)
    if missing_from_readme:
        violations.append(f"Whiteboards missing from assets/whiteboards/README.md: {missing_from_readme}")
    if missing_from_disk:
        violations.append(f"Whiteboards indexed in README.md but missing on disk: {missing_from_disk}")

    for sub in ROOT.rglob("whiteboards"):
        if any(part in SKIP_DIRS for part in sub.parts):
            continue
        if sub.is_dir() and sub.parent.name == "assets" and sub != wb_dir:
            violations.append(f"Duplicate sub-track whiteboard folder prohibited: {sub.relative_to(ROOT)}")

    return violations


def main() -> int:
    violations = check_invariants()
    if violations:
        print(f"INVARIANT CHECK FAILED ({len(violations)} violations):")
        for v in violations:
            print(f"  - {v}")
        return 1
    print("All repository property invariants passed (0 violations).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
