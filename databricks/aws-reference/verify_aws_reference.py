"""Stdlib verification script for databricks/aws-reference/ track and DEA-C01 50-question drill."""

from __future__ import annotations

import re
from pathlib import Path

AWS_DIR = Path(__file__).resolve().parent


def verify_dea_c01_questions() -> None:
    q_path = AWS_DIR / "dea_c01_50_questions.md"
    text = q_path.read_text(encoding="utf-8")

    # Split sections by ### `DEA-XX`
    matches = list(re.finditer(r"^### `DEA-(\d{2})`$", text, re.MULTILINE))
    ids = [int(m.group(1)) for m in matches]
    expected = list(range(1, 51))
    assert ids == expected, f"Expected DEA-01..DEA-50 in order, got {ids}"

    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        block = text[start:end]
        q_id = f"DEA-{match.group(1)}"

        for opt in ("- **A.**", "- **B.**", "- **C.**", "- **D.**"):
            assert opt in block, f"{q_id} missing option {opt}"

        ans_match = re.search(r"- \*\*Answer:\*\* \*\*([A-D])\*\*", block)
        assert ans_match is not None, f"{q_id} missing valid Answer (**A**-**D**)"

        rat_match = re.search(r"- \*\*Rationale:\*\* (.+)", block)
        assert rat_match is not None and len(rat_match.group(1).strip()) >= 30, (
            f"{q_id} missing substantive Rationale"
        )


def verify_internal_markdown_links() -> None:
    link_re = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")
    for md_file in sorted(AWS_DIR.glob("*.md")):
        content = md_file.read_text(encoding="utf-8")
        assert "file:///" not in content, f"file:/// URI prohibited in {md_file.name}"
        for target in link_re.findall(content):
            clean = target.split("#")[0]
            if not clean or clean.startswith(("http://", "https://")):
                continue
            resolved = (md_file.parent / clean).resolve()
            assert resolved.exists(), f"Broken relative link in {md_file.name}: {target}"


def main() -> int:
    verify_dea_c01_questions()
    verify_internal_markdown_links()
    print("✓ AWS Reference & DEA-C01 50-question drill verification passed (50/50 valid).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
