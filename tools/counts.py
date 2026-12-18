#!/usr/bin/env python3
"""Generate inventory counts from tracked files. `--write` updates, `--check` fails on drift."""
from __future__ import annotations
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEGIN, END = "<!-- AUTO:counts -->", "<!-- /AUTO:counts -->"
TRACKS = ["databricks", "pyspark", "sql", "data-system-design", "dataops-cicd", "python-fullstack-engineering"]

def files() -> list[str]:
    out = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    return [f for f in out if (ROOT / f).is_file()]

def table() -> str:
    fs = files()
    def count(prefix: str, suffix: str, contains: str = "", skip_readme: bool = False) -> int:
        return sum(
            1
            for f in fs
            if f.startswith(prefix)
            and f.endswith(suffix)
            and contains in f
            and not (skip_readme and f.endswith("README.md"))
        )

    rows = []
    for t in TRACKS:
        p = t + "/"
        rows.append((t, count(p, ".md"), count(p, ".py"), count(p, ".ipynb"), count(p, ".sql"),
                     count(p, ".md", "/runbooks/", skip_readme=True)))
    lines = ["| Track | Markdown | Python | Notebooks | SQL | Runbooks |", "| :--- | ---: | ---: | ---: | ---: | ---: |"]
    lines += [f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in rows]
    wb = count("assets/whiteboards/", ".webp")
    lines += ["", f"Whiteboard diagrams in `assets/whiteboards/`: **{wb}**."]
    return "\n".join(lines)

def render(text: str) -> str:
    a, b = text.index(BEGIN), text.index(END)
    return text[:a] + BEGIN + "\n" + table() + "\n" + text[b:]

if __name__ == "__main__":
    target = ROOT / "docs" / "INVENTORY.md"
    old = target.read_text("utf-8")
    new = render(old)
    if "--check" in sys.argv:
        if old != new:
            print("docs/INVENTORY.md is stale: run python3 tools/counts.py --write")
            sys.exit(1)
        print("inventory up to date")
    else:
        target.write_text(new, "utf-8")
        print("inventory written")
