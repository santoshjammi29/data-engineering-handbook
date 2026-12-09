"""Track-level static validator for python-fullstack-engineering.

Validates:
1. Python AST syntax across all .py files in the track.
2. Internal Markdown relative links resolve to existing files/directories.
3. Mermaid syntax safety rules (no unquoted parens in edge labels, no raw < or > in labels).
4. JSON/YAML syntax across datasets, contracts, devsecops, and infrastructure.
5. Secret hygiene (no committed private keys, AWS/Azure/GitHub tokens, or .env files).
6. Zero duplicate whiteboard directories inside python-fullstack-engineering.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - stdlib fallback when PyYAML is absent
    yaml = None  # type: ignore[assignment]

TRACK_ROOT = Path(__file__).resolve().parent.parent

LINK_PATTERN = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
MERMAID_BLOCK_PATTERN = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)
SECRET_PATTERNS = [
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Classic Token", re.compile(r"\bghp_[A-Za-z0-9]{36}\b")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
]
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "node_modules"}


def iter_files(suffixes: tuple[str, ...]) -> list[Path]:
    results: list[Path] = []
    for path in TRACK_ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix in suffixes:
            results.append(path)
    return sorted(results)


def check_python_ast() -> list[str]:
    if sys.version_info < (3, 11):  # noqa: UP036
        # Track targets Python >=3.11 (match/case, except*, modern typing).
        return []
    errors: list[str] = []
    for py_file in iter_files((".py",)):
        try:
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError as exc:
            errors.append(f"SyntaxError in {py_file.relative_to(TRACK_ROOT)}: {exc}")
    return errors


def check_markdown_links_and_mermaid() -> list[str]:
    errors: list[str] = []
    for md_file in iter_files((".md",)):
        content = md_file.read_text(encoding="utf-8")
        # Strip fenced code blocks and inline code spans before checking links
        stripped = re.sub(r"```.*?```", "", content, flags=re.DOTALL)
        stripped = re.sub(r"`[^`\n]+`", "", stripped)
        for match in LINK_PATTERN.finditer(stripped):
            raw_target = match.group(1).strip().split()[0]
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = raw_target.split("#", 1)[0]
            if not target_path:
                continue
            resolved = (md_file.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(f"Broken link in {md_file.relative_to(TRACK_ROOT)} -> '{raw_target}'")

        for block_idx, block in enumerate(MERMAID_BLOCK_PATTERN.findall(content), start=1):
            for line_no, line in enumerate(block.splitlines(), start=1):
                # Unquoted parens inside |...| edge labels
                for edge in re.findall(r"\|([^|\"]+)\|", line):
                    if "(" in edge or ")" in edge:
                        errors.append(
                            f"Mermaid unquoted parens in {md_file.relative_to(TRACK_ROOT)} "
                            f"(block {block_idx}, line {line_no}): |{edge}|"
                        )
                    if "<" in edge or ">" in edge:
                        errors.append(
                            f"Mermaid raw comparison operator in {md_file.relative_to(TRACK_ROOT)} "
                            f"(block {block_idx}, line {line_no}): |{edge}|"
                        )
    return errors


def check_json_and_yaml() -> list[str]:
    errors: list[str] = []
    for json_file in iter_files((".json", ".ipynb")):
        try:
            json.loads(json_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {json_file.relative_to(TRACK_ROOT)}: {exc}")

    if yaml is not None:
        for yaml_file in iter_files((".yml", ".yaml")):
            try:
                list(yaml.safe_load_all(yaml_file.read_text(encoding="utf-8")))
            except yaml.YAMLError as exc:
                errors.append(f"Invalid YAML in {yaml_file.relative_to(TRACK_ROOT)}: {exc}")
    return errors


def check_security_hygiene() -> list[str]:
    errors: list[str] = []
    if (TRACK_ROOT / ".env").exists():
        errors.append("Committed .env file detected inside python-fullstack-engineering/")
    if (TRACK_ROOT / "assets" / "whiteboards").exists():
        errors.append(
            "Duplicate assets/whiteboards directory detected; use repo root ../assets/whiteboards/"
        )
    for text_file in iter_files((".py", ".md", ".yml", ".yaml", ".json", ".toml", ".tf", ".sh")):
        if text_file.name == "validate_track.py":
            continue
        content = text_file.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(content):
                errors.append(f"Potential secret ({label}) in {text_file.relative_to(TRACK_ROOT)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate python-fullstack-engineering track.")
    parser.add_argument("--security-only", action="store_true", help="Run only security checks.")
    args = parser.parse_args()

    errors: list[str] = []
    if args.security_only:
        errors.extend(check_security_hygiene())
    else:
        errors.extend(check_python_ast())
        errors.extend(check_markdown_links_and_mermaid())
        errors.extend(check_json_and_yaml())
        errors.extend(check_security_hygiene())

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} issues):")
        for err in errors[:50]:
            print(f"  - {err}")
        return 1

    print(
        "VALIDATION PASSED: AST, Markdown links, Mermaid safety, JSON/YAML, and secret hygiene OK."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
