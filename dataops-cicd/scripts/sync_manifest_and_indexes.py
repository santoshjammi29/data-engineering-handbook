#!/usr/bin/env python3
"""
Synchronize and verify repository README.md, folder indexes, and version metadata
against manifest.json and versions.json (Single Source of Truth).

Usage:
  python3 scripts/sync_manifest_and_indexes.py --write
  python3 scripts/sync_manifest_and_indexes.py --check
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

BEGIN_MARKER = "<!-- BEGIN GENERATED_INDEX -->"
END_MARKER = "<!-- END GENERATED_INDEX -->"


def _load_ssot(base_dir: Path) -> tuple[dict, dict]:
    manifest = json.loads((base_dir / "manifest.json").read_text(encoding="utf-8"))
    versions = json.loads((base_dir / "versions.json").read_text(encoding="utf-8"))
    return manifest, versions


def _entries_by_type(manifest: dict, entry_type: str) -> list[dict]:
    return [e for e in manifest.get("entries", []) if e.get("type") == entry_type]


def _render_readme(manifest: dict, versions: dict) -> str:
    repo = versions["repository"]
    tc = versions["toolchain"]
    levels = _entries_by_type(manifest, "curriculum_level")
    modules = _entries_by_type(manifest, "curriculum_module")
    labs = _entries_by_type(manifest, "hands_on_lab")
    archs = [e for e in _entries_by_type(manifest, "architecture_blueprint") if e["relative_path"].startswith("reference/architectures/")]
    runbooks = _entries_by_type(manifest, "incident_runbook")
    interviews = [e for e in _entries_by_type(manifest, "interview_guide") if e["relative_path"] != "interview/README.md"]
    flashcards = _entries_by_type(manifest, "interview_flashcards")
    az_diagrams = len(list((BASE_DIR / "assets" / "azure-devops-diagrams").glob("*.webp")))
    wb_catalog = BASE_DIR / "docs" / "whiteboard_diagrams" / "README.md"
    wb_count = (
        len(set(re.findall(r"assets/whiteboards/([\w-]+\.webp)", wb_catalog.read_text(encoding="utf-8"))))
        if wb_catalog.exists()
        else 0
    )

    lines = [
        '<p align="center">',
        '  <img src="assets/repo-header.svg" width="100%" alt="The Enterprise Azure DevOps, DataOps and Platform Engineering Handbook Header Banner" />',
        "</p>",
        "",
        f"# {repo['title']}",
        "",
        "**Banking case study** · [Core infrastructure lifecycle](banking-core-infrastructure/README.md) · [Zero-day response](banking-core-infrastructure/05-zero-day.md) · [Python lab](banking-core-infrastructure/05-lab.md) · [Interview drills](banking-core-infrastructure/06-interview.md)",
        "",
        f"**{repo['subtitle']}**",
        "",
        "[![CI Validation](https://github.com/santoshjammi29/data-engineering-handbook/actions/workflows/ci.yml/badge.svg)](https://github.com/santoshjammi29/data-engineering-handbook/actions)",
        "[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)",
        "[![Ecosystem](https://img.shields.io/badge/Ecosystem-moderndataengineer.uk-0078D4?style=flat-square)](https://moderndataengineer.uk)",
        "",
        f"> **Primary Stack**: Azure Pipelines YAML • DevSecOps (SonarQube, OpenText Fortify, Checkmarx One, Snyk, Gitleaks, TruffleHog, Trivy, Checkov, OPA, SBOM) • Ansible & Packer • SQL `.sqlproj`/DACPAC (`SqlPackage`) • Azure Data Factory • Azure Logic Apps • Power BI & Fabric • Terraform (`azurerm {tc['azurerm_provider']}`) • Entra WIF • AKS GitOps • Databricks DABs • Azure Monitor KQL  ",
        "> **Secondary Cross-Platform Track**: GitHub Actions • Apache Airflow • dbt Slim CI • Multi-Cloud IaC Comparison",
        "",
        "> **Navigation:** [Monorepo Hub](../README.md) · [80 Master Talking Points](../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · [All 58 Visual Diagrams](../assets/whiteboards/README.md) · [Cloud Security Track](security/README.md)",
        "",
        "### Quick Access: Interview Prep & Visual Diagrams",
        "",
        "| Resource | Direct Links |",
        "| :--- | :--- |",
        "| **Tech Interview Prep** | [L1 DataOps](interview/01_dataops_engineer.md) · [L2 Platform Eng](interview/02_platform_engineer.md) · [L3 Senior SRE](interview/03_senior_platform_reliability_engineer.md) · [**L4 Staff + Talking Points**](interview/04_staff_data_platform_architect.md) · [**20 DevSecOps Scenarios**](interview/05_devsecops_and_production_support_scenarios.md) · [50 Flashcards](interview/06_flashcards_deck_50.md) |",
        "| **Visual Diagrams** | [Azure DevOps Diagrams](docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md) · [Track Whiteboards](docs/whiteboard_diagrams/README.md) · [DevSecOps Scanners](../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp) · [4-Layer Secret Scanning](../assets/whiteboards/secret_scanning_defense_in_depth.webp) · [Ansible & Terraform](../assets/whiteboards/ansible_data_platform_automation_architecture.webp) |",
        "",
        "<a id=\"start-here-3-paths\"></a>",
        "",
        "## Topics Directory at a Glance",
        "",
        "| Level | Start here |",
        "| --- | --- |",
        "| Foundations | [Plan the curriculum](curriculum/README.md) · [Learn Azure DevOps](curriculum/level_1_foundations.md) · [Practice Git and YAML](exercises/lab_01_git_yaml_basics.md) |",
        "| Implementation | [Choose a lab](exercises/README.md) · [Trace a release from DEV to PROD](projects/enterprise-azure-data-platform-devops/README.md) · [Find a pipeline module](modules/README.md) |",
        "| Design and interview | [Draw the delivery architecture](docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md) · [Rehearse DataOps interview scenarios](interview/01_dataops_engineer.md) |",
        "| Production | [Secure a data platform](security/README.md) · [Diagnose a DACPAC deployment failure](reference/runbooks/10_dacpac_deployment_failures_and_schema_conflicts.md) |",
        "",
        "## Follow a SQL Server release",
        "",
        "1. Inspect the [DACPAC pipeline](modules/02_sql_server_database_devops/azure-pipelines-dacpac.yml) to trace the build artifact into deployment.",
        "2. Use the [SqlPackage lab](exercises/lab_03_sql_dacpac_sqlpackage.md) to review the deployment plan against the target database.",
        "3. Follow the [approval and locking lab](exercises/lab_14_approvals_locks_servicenow.md) before promotion.",
        "4. If the target schema differs from the plan, use the [DACPAC failure runbook](reference/runbooks/10_dacpac_deployment_failures_and_schema_conflicts.md) before retrying.",
        "",
        "## Handbook Catalog (Generated from [`manifest.json`](manifest.json))",
        "",
        "| Section | Count | Canonical Entry Point | Scope |",
        "|---|:---:|---|---|",
        f"| **Curriculum (`L1`–`L4`)** | {len(levels)} levels | [`curriculum/README.md`](curriculum/README.md) | 43 Azure-first topics (11-section spec) + [cross-platform extended track](curriculum/extended/cross_platform_topics.md) |",
        f"| **Core Modules (`A`–`O`)** | {len(modules)} modules | [`modules/README.md`](modules/README.md) | Pipelines, SQL DACPAC, ADF, Logic Apps, Terraform, WIF, Release, AKS, DABs/Fabric, DevSecOps, Git, SRE, Power BI, Ansible |",
        "| **Flagship Project (EBDP)** | 1 platform | [`projects/enterprise-azure-data-platform-devops/`](projects/enterprise-azure-data-platform-devops/README.md) | Multi-stage YAML templates, Terraform, `.sqlproj`, ADF, Logic Apps, DABs, Fabric/Power BI & rollback |",
        f"| **Hands-On Labs** | {len(labs)} labs | [`exercises/README.md`](exercises/README.md) | Guided `L1`–`L4` dry-run & test-subscription drills |",
        f"| **Architecture Blueprints** | {len(archs)} specs | [`reference/architectures/README.md`](reference/architectures/README.md) | IaC, AKS GitOps, WAP quality gates, KQL observability, ADO control plane, SQL/ADF/LA delivery |",
        f"| **Incident Runbooks** | {len(runbooks)} runbooks | [`reference/runbooks/README.md`](reference/runbooks/README.md) | Emergency decision trees & 12-section `SEV-1`/`SEV-2` recovery guides |",
        f"| **Interview & Flashcards** | {len(interviews)} tiers + {len(flashcards)} deck | [`interview/README.md`](interview/README.md) | Role-tiered scenario banks (`L1`–`L4`, DevSecOps/SRE) + 50 active-recall flashcards |",
        f"| **Visual Diagrams** | {az_diagrams} + {wb_count} | [`docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md`](docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md) | {az_diagrams} Azure DevOps diagrams, 18 Mermaid blueprints & {wb_count} [ecosystem whiteboards](docs/whiteboard_diagrams/README.md) |",
        "| **Docs & Governance** | Index | [`docs/README.md`](docs/README.md) | [Roadmap](docs/ROADMAP.md), [Taxonomy](docs/TAXONOMY.md), [Version Governance](docs/VERSION_AND_DEPENDENCY_GOVERNANCE.md), [Gap Analysis](docs/DEVSECOPS_AND_PRODUCTION_OPERATIONS_GAP_ANALYSIS.md) |",
        "",
        "## Architecture Flow",
        "",
        "```mermaid",
        "flowchart TB",
        '    PR["PR Validation + DevSecOps<br/>YAML, TF, .sqlproj, Gitleaks"] -->|"Build Once"| Pkg["Immutable Artifacts<br/>DACPAC + Bundle + SBOM"]',
        '    Pkg -->|"Entra WIF OIDC"| NonProd["DEV → TEST → SIT → UAT<br/>Smoke & Approval Gates"]',
        '    NonProd -->|"CAB + Exclusive Lock"| Prod["PROD Release<br/>SQL, ADF, Logic Apps, Fabric"]',
        '    Prod -->|"Telemetry & Recovery"| Ops["Azure Monitor KQL &<br/>Runbooks"]',
        "```",
        "",
        "<a id=\"quickstart--local-validation\"></a>",
        "",
        "<details>",
        "<summary>Quickstart — validate the handbook locally</summary>",
        "",
        "```bash",
        "git clone https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd.git",
        "cd dataops-cicd-handbook",
        "python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt",
        "python3 scripts/interactive_shell.py --list",
        "python3 scripts/run_tests.py && pytest tests/ -v",
        "```",
        "",
        "</details>",
        "",
        "## Ecosystem & License",
        "",
        "- Part of the **Modern Data Engineering Lakehouse Ecosystem** anchored by [**moderndataengineer.uk**](https://moderndataengineer.uk) (`14` specialized handbooks including `databricks-handbook`, `pyspark-handbook`, `sql-handbook`, `dbt-handbook`, `streaming-handbook`, `azure-cheat-sheet`, `security-handbook`).",
        f"- Distributed under the **[MIT License](LICENSE)** · Verified against [`versions.json`](versions.json) (`{versions['last_verified']}`).",
        "",
    ]
    return "\n".join(lines)


def _render_modules_index(manifest: dict) -> str:
    modules = _entries_by_type(manifest, "curriculum_module")
    lines = [
        "# Core Curriculum Modules Index",
        "",
        f"> **Total Modules**: `{len(modules)}` (generated from [`../manifest.json`](../manifest.json))",
        "",
        "| Module | Level | Directory & Guide | Primary Pillars |",
        "|---|:---:|---|---|",
    ]
    for m in modules:
        rel = m["relative_path"].removeprefix("modules/")
        pillars = ", ".join(m.get("pillars", []))
        lines.append(f"| **{m['title']}** | `{m['difficulty']}` | [`{rel}`]({rel}) | {pillars} |")
    lines.extend(["", "---", "", "> **Canonical Runnable Implementation**: [`../projects/enterprise-azure-data-platform-devops/`](../projects/enterprise-azure-data-platform-devops/README.md)", ""])
    return "\n".join(lines)


def _render_architectures_index(manifest: dict) -> str:
    archs = [e for e in _entries_by_type(manifest, "architecture_blueprint") if e["relative_path"].startswith("reference/architectures/")]
    lines = [
        "# Architectural Deep-Dives Index",
        "",
        f"> **Total Specifications**: `{len(archs)}` (generated from [`../../manifest.json`](../../manifest.json))",
        "",
        "| ID | Specification | Level | Pillars |",
        "|:---:|---|:---:|---|",
    ]
    for idx, a in enumerate(archs, 1):
        rel = a["relative_path"].removeprefix("reference/architectures/")
        pillars = ", ".join(a.get("pillars", []))
        lines.append(f"| **{idx:02d}** | [{a['title']}]({rel}) | `{a['difficulty']}` | {pillars} |")
    lines.append("")
    return "\n".join(lines)


def _render_runbooks_index(manifest: dict) -> str:
    runbooks = _entries_by_type(manifest, "incident_runbook")
    lines = [
        "# Production Incident Response Runbooks Index",
        "",
        f"> **Total Runbooks**: `{len(runbooks)}` standardized 12-section triage & recovery guides (generated from [`../../manifest.json`](../../manifest.json))",
        "",
        "| ID | Runbook | Level | Domain Pillar |",
        "|:---:|---|:---:|---|",
    ]
    for idx, r in enumerate(runbooks, 1):
        rel = r["relative_path"].removeprefix("reference/runbooks/")
        pillars = ", ".join(r.get("pillars", []))
        lines.append(f"| **{idx:02d}** | [{r['title']}]({rel}) | `{r['difficulty']}` | {pillars} |")
    lines.append("")
    return "\n".join(lines)


def _render_docs_index(manifest: dict, versions: dict) -> str:
    govs = _entries_by_type(manifest, "governance_doc")
    lines = [
        "# Governance, Roadmap & Architecture Documentation Index",
        "",
        f"> **Last Verified**: `{versions['last_verified']}` · **Tool Versions SSOT**: [`../versions.json`](../versions.json)",
        "",
        "## Core Reference Documents",
        "",
        "- [36-Week Mastery Roadmap (`L1 → L4`)](ROADMAP.md)",
        "- [Taxonomy & Controlled Vocabulary](TAXONOMY.md)",
        "- [18 Canonical Mermaid Architecture Blueprints](AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md)",
        "- [11 Ecosystem Whiteboard Blueprints Index](whiteboard_diagrams/README.md)",
        "- [Quarterly Technical Verification Checklist](QUARTERLY_VERIFICATION_CHECKLIST.md)",
        "- [Doc Verification Metadata Template](DOC_TEMPLATE.md)",
        "",
        "## Audits & Version Governance",
        "",
    ]
    for g in govs:
        rel = g["relative_path"].removeprefix("docs/")
        lines.append(f"- [{g['title']}]({rel})")
    lines.extend([
        "",
        "## Historical Archive",
        "",
        "- [2026-12 Baseline Enterprise Azure DevOps Audit (Superseded)](archive/2026-12-enterprise_azure_devops_baseline_audit.md)",
        "- [2026-11 Ecosystem Hub (`moderndataengineer.uk`) Audit Plan](archive/2026-11-industry_grade_audit_and_remediation_plan.md)",
        "",
    ])
    return "\n".join(lines)


def _replace_generated_block(path: Path, block_lines: list[str]) -> str:
    content = path.read_text(encoding="utf-8")
    block = "\n".join([BEGIN_MARKER, "", *block_lines, "", END_MARKER])
    if BEGIN_MARKER in content and END_MARKER in content:
        pre = content.split(BEGIN_MARKER, 1)[0]
        post = content.split(END_MARKER, 1)[1]
        return pre + block + post
    return content.rstrip() + "\n\n" + block + "\n"


def _render_exercises_block(manifest: dict) -> list[str]:
    labs = _entries_by_type(manifest, "hands_on_lab")
    lines = [
        f"*Manifest count: **{len(labs)}** labs.*",
        "",
        "| Lab | Level | Title | Pillars |",
        "|:---:|:---:|---|---|",
    ]
    for idx, lab in enumerate(labs, 1):
        rel = lab["relative_path"].removeprefix("exercises/")
        pillars = ", ".join(lab.get("pillars", []))
        lines.append(f"| **Lab {idx:02d}** | `{lab['difficulty']}` | [{lab['title']}]({rel}) | {pillars} |")
    return lines


def _render_interview_block(manifest: dict) -> list[str]:
    guides = [e for e in _entries_by_type(manifest, "interview_guide") if e["relative_path"] != "interview/README.md"]
    decks = _entries_by_type(manifest, "interview_flashcards")
    items = guides + decks
    lines = [
        f"*Manifest count: **{len(guides)}** tiered guides + **{len(decks)}** flashcard deck.*",
        "",
        "| Guide | Level | File |",
        "|---|:---:|---|",
    ]
    for item in items:
        rel = item["relative_path"].removeprefix("interview/")
        lines.append(f"| {item['title']} | `{item['difficulty']}` | [`{rel}`]({rel}) |")
    return lines


def _render_curriculum_block(manifest: dict) -> list[str]:
    levels = _entries_by_type(manifest, "curriculum_level")
    lines = [
        f"*Manifest count: **{len(levels)}** progression levels.*",
        "",
        "| Level | Title | File |",
        "|:---:|---|---|",
    ]
    for lvl in levels:
        rel = lvl["relative_path"].removeprefix("curriculum/")
        lines.append(f"| `{lvl['difficulty']}` | {lvl['title']} | [`{rel}`]({rel}) |")
    return lines


def sync(base_dir: Path, write: bool) -> list[str]:
    manifest, versions = _load_ssot(base_dir)
    targets: dict[Path, str] = {
        base_dir / "README.md": _render_readme(manifest, versions),
        base_dir / "modules" / "README.md": _render_modules_index(manifest),
        base_dir / "reference" / "architectures" / "README.md": _render_architectures_index(manifest),
        base_dir / "reference" / "runbooks" / "README.md": _render_runbooks_index(manifest),
        base_dir / "docs" / "README.md": _render_docs_index(manifest, versions),
        base_dir / "curriculum" / "README.md": _replace_generated_block(
            base_dir / "curriculum" / "README.md", _render_curriculum_block(manifest)
        ),
        base_dir / "exercises" / "README.md": _replace_generated_block(
            base_dir / "exercises" / "README.md", _render_exercises_block(manifest)
        ),
        base_dir / "interview" / "README.md": _replace_generated_block(
            base_dir / "interview" / "README.md", _render_interview_block(manifest)
        ),
    }

    drifted = []
    for path, expected in targets.items():
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current != expected:
            drifted.append(str(path.relative_to(base_dir)))
            if write:
                path.write_text(expected, encoding="utf-8")
    return drifted


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync or check manifest-driven indexes.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true", help="Write generated README and folder indexes.")
    group.add_argument("--check", action="store_true", help="Verify README and folder indexes match manifest.json.")
    args = parser.parse_args()

    drifted = sync(BASE_DIR, write=args.write)
    if args.check:
        if drifted:
            print("Index drift detected in:", ", ".join(drifted))
            return 1
        print("All generated indexes and README.md are in sync with manifest.json and versions.json.")
        return 0

    print(f"Updated {len(drifted)} file(s): {', '.join(drifted) if drifted else 'none (already synced)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
