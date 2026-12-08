"""
Test Suite: Architectures, Runbooks, Modules, and Interview Guides Integrity for The Security Handbook
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def test_architectures_exist(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    arch_dir = base_dir / "architectures"
    assert arch_dir.exists() and arch_dir.is_dir(), "architectures directory missing"
    arch_files = list(arch_dir.glob("*.md"))
    assert len(arch_files) >= 4, f"Expected at least 4 architecture documents, found {len(arch_files)}"
    for f in arch_files:
        content = f.read_text(encoding="utf-8")
        assert len(content) > 1000, f"{f.name} is too short ({len(content)} bytes)"
        assert "```mermaid" in content, f"{f.name} missing Mermaid architectural diagram"

def test_runbooks_exist(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    runbook_dir = base_dir / "runbooks"
    assert runbook_dir.exists() and runbook_dir.is_dir(), "runbooks directory missing"
    runbook_files = list(runbook_dir.glob("*.md"))
    assert len(runbook_files) >= 6, f"Expected at least 6 incident runbooks, found {len(runbook_files)}"
    for f in runbook_files:
        content = f.read_text(encoding="utf-8")
        assert len(content) > 1000, f"{f.name} is too short ({len(content)} bytes)"
        assert "Emergency Decision Tree" in content, f"{f.name} missing Emergency Decision Tree"
        assert "Remediation" in content or "Recovery" in content, f"{f.name} missing remediation section"

def test_interview_guides_exist(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    interview_dir = base_dir / "interview"
    assert interview_dir.exists() and interview_dir.is_dir(), "interview directory missing"
    interview_files = list(interview_dir.glob("*.md"))
    assert len(interview_files) >= 5, f"Expected at least 5 interview guides, found {len(interview_files)}"

def test_flashcards_count(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    flashcards_file = base_dir / "interview" / "05_flashcards_deck_50.md"
    assert flashcards_file.exists(), "flashcards file missing"
    content = flashcards_file.read_text(encoding="utf-8")
    for i in range(1, 51):
        assert f"{i}." in content, f"Missing flashcard question #{i}"

def test_readme_integrity(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    readme_file = base_dir / "README.md"
    assert readme_file.exists(), "README.md missing"
    content = readme_file.read_text(encoding="utf-8")
    assert "# 🔒 The Security Handbook" in content or "Security Handbook" in content

def test_whiteboard_blueprints_integrity(base_dir=None):
    import re

    base_dir = base_dir or BASE_DIR
    git_root = base_dir
    while git_root.parent != git_root and not (git_root / ".git").exists():
        git_root = git_root.parent
    if base_dir != git_root:
        assert not (base_dir / "assets" / "whiteboards").exists(), (
            "Duplicate sub-track assets/whiteboards directory must not exist; use repo root assets/whiteboards/"
        )
    wb_dir = git_root / "assets" / "whiteboards"
    assert wb_dir.exists() and wb_dir.is_dir()
    available = {p.name for p in wb_dir.glob("*.webp")}
    assert available

    docs_readme = base_dir / "docs" / "whiteboard_diagrams" / "README.md"
    assert docs_readme.exists()
    content = docs_readme.read_text(encoding="utf-8")
    referenced = set(re.findall(r"assets/whiteboards/([\w-]+\.webp)", content))
    assert referenced and referenced.issubset(available)
def test_all_ten_modules_present(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    modules_dir = base_dir / "modules"
    assert modules_dir.exists() and modules_dir.is_dir(), "modules directory missing"
    subdirs = sorted([d for d in modules_dir.iterdir() if d.is_dir()])
    assert len(subdirs) == 10, f"Expected 10 modules, found {len(subdirs)}"
    for d in subdirs:
        readme = d / "README.md"
        assert readme.exists(), f"Module {d.name} missing README.md"
        content = readme.read_text(encoding="utf-8")
        assert len(content) > 200, f"Module {d.name} README too short"
