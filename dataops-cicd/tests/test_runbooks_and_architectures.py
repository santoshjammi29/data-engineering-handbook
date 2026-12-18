"""
Test Suite: Integrity Verification for The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def test_architectures_exist(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    arch_dir = base_dir / "reference" / "architectures"
    assert arch_dir.exists() and arch_dir.is_dir()
    arch_files = sorted(f for f in arch_dir.glob("*.md") if f.name != "README.md")
    assert len(arch_files) == 6, f"Expected 6 architecture documents, found {len(arch_files)}"
    for f in arch_files:
        content = f.read_text(encoding="utf-8")
        assert len(content) > 1000, f"{f.name} is too short ({len(content)} bytes)"
        assert "```mermaid" in content, f"{f.name} missing Mermaid architectural diagram"


def test_runbooks_exist(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    runbook_dir = base_dir / "reference" / "runbooks"
    assert runbook_dir.exists() and runbook_dir.is_dir()
    runbook_files = sorted(f for f in runbook_dir.glob("*.md") if f.name != "README.md")
    assert len(runbook_files) == 16, f"Expected 16 incident runbooks, found {len(runbook_files)}"
    for f in runbook_files:
        content = f.read_text(encoding="utf-8")
        assert len(content) > 1000, f"{f.name} is too short ({len(content)} bytes)"
        assert "Emergency Decision Tree" in content, f"{f.name} missing Emergency Decision Tree"
        assert "Remediation" in content or "Recovery" in content, (
            f"{f.name} missing remediation/recovery section"
        )
        for section_num in range(1, 13):
            assert f"## {section_num}." in content, (
                f"{f.name} missing standard section ## {section_num}."
            )


def test_interview_guides_exist(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    interview_dir = base_dir / "interview"
    assert interview_dir.exists() and interview_dir.is_dir()
    interview_files = sorted(interview_dir.glob("*.md"))
    assert len(interview_files) == 7, f"Expected 7 interview files, found {len(interview_files)}"


def test_flashcards_count(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    flashcards_file = base_dir / "interview" / "06_flashcards_deck_50.md"
    assert flashcards_file.exists()
    content = flashcards_file.read_text(encoding="utf-8")
    for i in range(1, 51):
        assert f"{i}." in content, f"Missing flashcard question #{i}"


def test_readme_integrity(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    readme_file = base_dir / "README.md"
    assert readme_file.exists()
    content = readme_file.read_text(encoding="utf-8")
    assert "The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook" in content
    assert (
        "CI/CD Engineering | Database DevOps | Azure Infrastructure as Code | "
        "Enterprise Release Management | Cloud Security | Platform Reliability | DevOps Leadership"
    ) in content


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
def test_azure_devops_diagrams_present(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    diagrams_dir = base_dir / "assets" / "azure-devops-diagrams"
    assert diagrams_dir.exists() and diagrams_dir.is_dir()
    webp_files = sorted(diagrams_dir.glob("*.webp"))
    assert len(webp_files) == 10, (
        f"Expected 10 Azure DevOps .webp diagrams, found {len(webp_files)}"
    )
    diagrams_md = base_dir / "docs" / "AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md"
    assert diagrams_md.exists(), "Missing docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md"
    diag_text = diagrams_md.read_text(encoding="utf-8")
    for idx in range(1, 19):
        assert f"## {idx}." in diag_text, f"Missing diagram #{idx} in AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md"


def test_all_fifteen_modules_present(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    modules_dir = base_dir / "modules"
    assert modules_dir.exists() and modules_dir.is_dir()
    subdirs = sorted([d for d in modules_dir.iterdir() if d.is_dir()])
    assert len(subdirs) == 15, f"Expected 15 modules, found {len(subdirs)}"
    for d in subdirs:
        readme = d / "README.md"
        assert readme.exists(), f"Module {d.name} missing README.md"
        content = readme.read_text(encoding="utf-8")
        assert len(content) > 500, f"Module {d.name} README too short"


def test_curriculum_levels_present(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    curriculum_dir = base_dir / "curriculum"
    assert curriculum_dir.exists() and curriculum_dir.is_dir()
    expected = [
        "README.md",
        "level_1_foundations.md",
        "level_2_practitioner.md",
        "level_3_senior_engineer.md",
        "level_4_architect_lead.md",
    ]
    for name in expected:
        target = curriculum_dir / name
        assert target.exists(), f"Missing curriculum file: {name}"
        assert len(target.read_text(encoding="utf-8")) > 500, f"{name} is unexpectedly short"


def test_labs_present(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    labs_dir = base_dir / "exercises"
    assert labs_dir.exists() and labs_dir.is_dir()
    assert (labs_dir / "README.md").exists(), "exercises/README.md is missing"
    lab_files = sorted(labs_dir.glob("lab_*.md"))
    assert len(lab_files) == 21, f"Expected 21 hands-on lab files, found {len(lab_files)}"

    for lab in lab_files:
        num = int(lab.name.split("_")[1])
        if num >= 9:
            content = lab.read_text(encoding="utf-8")
            for sec in range(1, 13):
                assert f"## {sec}." in content, f"{lab.name} missing mandatory section ## {sec}."


def test_governance_docs_present(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    for rel in [
        "docs/DEVSECOPS_AND_PRODUCTION_OPERATIONS_GAP_ANALYSIS.md",
        "docs/VERSION_AND_DEPENDENCY_GOVERNANCE.md",
        "docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md",
    ]:
        p = base_dir / rel
        assert p.exists(), f"Missing governance document: {rel}"
        assert len(p.read_text(encoding="utf-8")) > 2000, f"{rel} unexpectedly short"


def test_flagship_project_present(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    flagship = base_dir / "projects" / "enterprise-azure-data-platform-devops"
    assert flagship.exists() and flagship.is_dir()
    required_paths = [
        "README.md",
        "pipelines/README.md",
        "pipelines/azure-pipelines-master.yml",
        "pipelines/variables/common.yml",
        "infra/terraform/main.tf",
        "sql/EnterpriseBankingDwh/EnterpriseBankingDwh.sqlproj",
        "adf/arm-template-parameters-definition.json",
        "logicapps/consumption/template.json",
        "databricks-fabric/databricks.yml",
        "databricks-fabric/fabric-workspace-config.json",
        "databricks-fabric/powerbi-deployment-config.json",
    ]
    for rel in required_paths:
        assert (flagship / rel).exists(), f"Flagship project missing {rel}"


def test_interactive_cli_commands(base_dir=None):
    if base_dir is None:
        base_dir = BASE_DIR
    cli = base_dir / "scripts" / "interactive_shell.py"
    for flag in ["--list", "--modules", "--labs", "--diagrams", "--governance"]:
        proc = subprocess.run(
            [sys.executable, str(cli), flag],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"CLI {flag} failed: {proc.stderr}"
