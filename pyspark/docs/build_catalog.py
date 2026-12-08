"""Render the module catalog from manifest.json."""

import argparse
from itertools import groupby
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render_catalog():
    entries = json.loads((ROOT / "manifest.json").read_text())["entries"]
    modules = sorted(
        (entry for entry in entries if entry["type"] == "pattern_module"),
        key=lambda entry: entry["relative_path"],
    )
    lines = ["# PySpark module catalog", "", "[Handbook home](README.md) · [Structured entries](manifest.json)", ""]
    for directory, group in groupby(modules, key=lambda entry: entry["relative_path"].split("/")[0]):
        lines.extend([f"## {directory}", ""])
        for entry in group:
            lines.append(f"- [{entry['title']}]({entry['relative_path']})")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    target = ROOT / "MODULES.md"
    catalog = render_catalog()
    if parser.parse_args().check:
        if target.read_text() != catalog:
            raise SystemExit("Run python3 docs/build_catalog.py to update MODULES.md")
    else:
        target.write_text(catalog)
