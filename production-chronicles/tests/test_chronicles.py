"""Validation suite for the Production Lifecycle Chronicles sub-track."""

from __future__ import annotations

from pathlib import Path
import re

BASE_DIR = Path(__file__).resolve().parent.parent

EXPECTED_CHAPTERS: tuple[str, ...] = (
    "01_adf_production_story.md",
    "02_ssms_tsql_production_story.md",
    "03_databricks_spark_python_story.md",
    "04_devops_yaml_cicd_story.md",
    "05_powerbi_production_story.md",
    "06_microsoft_fabric_production_story.md",
    "07_azure_synapse_production_story.md",
)

REQUIRED_CHAPTER_HEADINGS: tuple[str, ...] = (
    "## Interview Story Framing (60-Second & 3-Minute Walkthroughs)",
    "## Stage 1 — Provisioning & Configuration",
    "## Stage 2 — Development & Core Engineering Patterns",
    "## Stage 3 — Testing & Quality Verification",
    "## Stage 4 — CI/CD & Production Deployment",
    "## Stage 5 — Security & Governance Hardening",
    "## Stage 6 — Performance, Scale & FinOps Tuning",
    "## Stage 7 — Production SEV-1 War Story (Incident & Recovery)",
    "## Stage 8 — Best Practices Checklist & Tough Interview Follow-Up Traps",
)

MIN_CHAPTER_CHARS = 1500
MIN_CODE_BLOCKS = 4
MIN_TRAP_QUESTIONS = 6

FENCED_BLOCK_RE = re.compile(r"^```[^\n]*\n[\s\S]*?^```", re.MULTILINE)
MERMAID_BLOCK_RE = re.compile(r"```mermaid\n([\s\S]*?)```")
EDGE_LABEL_RE = re.compile(r"(?:-->|-.->|==>)\|([^|]+)\|")
INLINE_CODE_RE = re.compile(r"`+[^`\n]*`+")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
UNESCAPED_DOLLAR_RE = re.compile(r"(?<!\\)\$")
MERMAID_ARROW_AND_ENTITY_RE = re.compile(
    r"(?:<<->>|<-->|-->>|<<--|-.->|==>|-->|<--|<->|->>|<br\s*/?>|&lt;|&gt;)"
)
TRAP_QUESTION_RE = re.compile(
    r"^(?:\s*\d+\.\s+\*\*|###\s+(?:Trap|Q)\s*\d+|\s*\*\*Q?\d+[:.])",
    re.MULTILINE,
)

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github_pat", re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{22,}")),
    ("azure_account_key", re.compile(r"AccountKey=[A-Za-z0-9+/=]{20,}")),
    (
        "private_key",
        re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----"),
    ),
)

PLACEHOLDER_MARKERS = ("<REDACTED>", "${", "REPLACE_WITH", "EXAMPLE", "DUMMY")


def _strip_fences(text: str) -> str:
    return FENCED_BLOCK_RE.sub("", text)


def _iter_markdown_files(base_dir: Path) -> list[Path]:
    return sorted(p for p in base_dir.rglob("*.md") if p.is_file())


def test_required_files_exist(base_dir: Path = BASE_DIR) -> None:
    missing: list[str] = []
    too_short: list[str] = []

    readme = base_dir / "README.md"
    if not readme.is_file():
        missing.append("README.md")
    elif len(readme.read_text(encoding="utf-8").strip()) == 0:
        too_short.append("README.md (empty)")

    long_docs = ("00_platform_spine_and_architecture.md", *EXPECTED_CHAPTERS)
    for filename in long_docs:
        path = base_dir / filename
        if not path.is_file():
            missing.append(filename)
            continue
        length = len(path.read_text(encoding="utf-8"))
        if length < MIN_CHAPTER_CHARS:
            too_short.append(f"{filename} ({length} chars < {MIN_CHAPTER_CHARS})")

    errors: list[str] = []
    if missing:
        errors.append(f"Missing required files: {', '.join(missing)}")
    if too_short:
        errors.append(f"Files below minimum length: {', '.join(too_short)}")
    assert not errors, "; ".join(errors)


def test_no_duplicate_whiteboards_dir(base_dir: Path = BASE_DIR) -> None:
    duplicate_dir = base_dir / "assets" / "whiteboards"
    assert not duplicate_dir.exists(), (
        f"Duplicate whiteboards directory is forbidden: {duplicate_dir}; "
        "link to ../assets/whiteboards/*.webp instead"
    )


def test_chapter_required_sections_and_artifacts(base_dir: Path = BASE_DIR) -> None:
    failures: list[str] = []

    for chapter in EXPECTED_CHAPTERS:
        path = base_dir / chapter
        if not path.is_file():
            failures.append(f"{chapter}: missing file")
            continue

        text = path.read_text(encoding="utf-8")

        positions: list[int] = []
        missing_headings: list[str] = []
        for heading in REQUIRED_CHAPTER_HEADINGS:
            match = re.search(rf"^{re.escape(heading)}\s*$", text, re.MULTILINE)
            if not match:
                missing_headings.append(heading)
            else:
                positions.append(match.start())

        if missing_headings:
            failures.append(
                f"{chapter}: missing required H2 headings: {missing_headings}"
            )
            continue

        if positions != sorted(positions):
            failures.append(f"{chapter}: required H2 headings are out of order")

        code_blocks = FENCED_BLOCK_RE.findall(text)
        if len(code_blocks) < MIN_CODE_BLOCKS:
            failures.append(
                f"{chapter}: expected >= {MIN_CODE_BLOCKS} fenced code blocks, found {len(code_blocks)}"
            )

        stage2_start = positions[2]
        stage3_start = positions[3]
        stage2_text = text[stage2_start:stage3_start]
        if not re.search(r"\bBad\b", stage2_text, re.IGNORECASE):
            failures.append(f"{chapter}: Stage 2 missing 'Bad' pattern marker")
        if not re.search(r"\bGood\b", stage2_text, re.IGNORECASE):
            failures.append(f"{chapter}: Stage 2 missing 'Good' pattern marker")

        stage8_text = text[positions[8] :]
        trap_questions = TRAP_QUESTION_RE.findall(stage8_text)
        if len(trap_questions) < MIN_TRAP_QUESTIONS:
            failures.append(
                f"{chapter}: Stage 8 expected >= {MIN_TRAP_QUESTIONS} numbered/bold trap questions, found {len(trap_questions)}"
            )

    assert not failures, "Chapter contract violations:\n" + "\n".join(failures)


def test_mermaid_safety(base_dir: Path = BASE_DIR) -> None:
    violations: list[str] = []

    for md_file in _iter_markdown_files(base_dir):
        rel = md_file.relative_to(base_dir)
        text = md_file.read_text(encoding="utf-8")

        for idx, match in enumerate(MERMAID_BLOCK_RE.finditer(text), start=1):
            block = match.group(1)
            is_sequence = "sequenceDiagram" in block
            for line in block.splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("%%"):
                    continue

                for edge_match in EDGE_LABEL_RE.finditer(line):
                    label = edge_match.group(1).strip()
                    is_quoted = label.startswith('"') and label.endswith('"')
                    if not is_quoted and ("(" in label or ")" in label):
                        violations.append(
                            f"{rel} (diagram #{idx}): unquoted parentheses in edge label: {stripped}"
                        )

                cleaned = MERMAID_ARROW_AND_ENTITY_RE.sub("", line)
                if "<" in cleaned or ">" in cleaned:
                    violations.append(
                        f"{rel} (diagram #{idx}): raw '<', '>', or '<=' in Mermaid line: {stripped}"
                    )

                if is_sequence and stripped.startswith("Note ") and ";" in stripped:
                    violations.append(
                        f"{rel} (diagram #{idx}): semicolon in sequenceDiagram Note: {stripped}"
                    )

        prose = _strip_fences(text)
        for p_idx, paragraph in enumerate(re.split(r"\n\s*\n", prose), start=1):
            cleaned_para = INLINE_CODE_RE.sub("", paragraph)
            dollars = UNESCAPED_DOLLAR_RE.findall(cleaned_para)
            if len(dollars) >= 2:
                violations.append(
                    f"{rel} (paragraph #{p_idx}): {len(dollars)} unescaped '$' characters risk math collision"
                )

    assert not violations, "Mermaid & KaTeX safety violations:\n" + "\n".join(violations)


def test_relative_links_resolve(base_dir: Path = BASE_DIR) -> None:
    repo_root = base_dir.parent.resolve()
    broken: list[str] = []

    for md_file in _iter_markdown_files(base_dir):
        rel = md_file.relative_to(base_dir)
        prose = INLINE_CODE_RE.sub("", _strip_fences(md_file.read_text(encoding="utf-8")))
        for match in MD_LINK_RE.finditer(prose):
            raw_target = match.group(1).strip()
            if not raw_target:
                continue
            target = raw_target.split()[0].strip("<>")
            if (
                target.startswith("http://")
                or target.startswith("https://")
                or target.startswith("mailto:")
                or target.startswith("#")
            ):
                continue

            target_path = target.split("#", 1)[0]
            if not target_path:
                continue

            resolved = (md_file.parent / target_path).resolve()
            try:
                resolved.relative_to(repo_root)
            except ValueError:
                broken.append(f"{rel} -> {raw_target} (escapes repository root)")
                continue

            if not resolved.exists():
                broken.append(f"{rel} -> {raw_target} (target does not exist)")

    assert not broken, "Broken relative links:\n" + "\n".join(broken)


def test_cross_tool_seams_and_no_secrets(base_dir: Path = BASE_DIR) -> None:
    errors: list[str] = []

    spine_path = base_dir / "00_platform_spine_and_architecture.md"
    if not spine_path.is_file():
        errors.append("Missing 00_platform_spine_and_architecture.md")
    else:
        spine_text = spine_path.read_text(encoding="utf-8")
        missing_refs = [ch for ch in EXPECTED_CHAPTERS if ch not in spine_text]
        if missing_refs:
            errors.append(
                f"00_platform_spine_and_architecture.md missing references to: {', '.join(missing_refs)}"
            )

    skip_dirs = {"__pycache__", ".pytest_cache", ".git"}
    for path in sorted(base_dir.rglob("*")):
        if not path.is_file() or any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() in {".pyc", ".webp", ".png", ".jpg", ".pdf"}:
            continue
        rel = path.relative_to(base_dir)
        for line_no, line in enumerate(
            path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1
        ):
            if any(marker in line for marker in PLACEHOLDER_MARKERS):
                continue
            for rule_name, rx in SECRET_PATTERNS:
                if rx.search(line):
                    errors.append(f"{rel}:{line_no} matched secret pattern '{rule_name}'")

    assert not errors, "Cross-tool seam or secret hygiene failures:\n" + "\n".join(errors)
