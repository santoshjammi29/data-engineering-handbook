#!/usr/bin/env python3
"""
Interactive CLI Explorer for The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook
"""

from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CURRICULUM_DIR = BASE_DIR / "curriculum"
MODULES_DIR = BASE_DIR / "modules"
LABS_DIR = BASE_DIR / "exercises"
FLAGSHIP_DIR = BASE_DIR / "projects" / "enterprise-azure-data-platform-devops"
ARCH_DIR = BASE_DIR / "reference" / "architectures"
RUNBOOKS_DIR = BASE_DIR / "reference" / "runbooks"
INTERVIEW_DIR = BASE_DIR / "interview"
AZURE_DIAGRAMS_DIR = BASE_DIR / "assets" / "azure-devops-diagrams"
WHITEBOARDS_DIR = BASE_DIR / "assets" / "whiteboards"
ROADMAP_FILE = BASE_DIR / "docs" / "ROADMAP.md"


def _first_heading(md_file: Path) -> str:
    if not md_file.exists():
        return ""
    for line in md_file.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
    return ""


def list_all() -> None:
    print(
        "\n📚 The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook: Complete Catalog\n"
        + "=" * 88
    )
    if CURRICULUM_DIR.exists():
        print("\n🎓 4-Level Curriculum (L1–L4):")
        for f in sorted(CURRICULUM_DIR.glob("*.md")):
            print(f"   🎓 {f.name:40} | {_first_heading(f)}")

    if MODULES_DIR.exists():
        print("\n📦 Core Curriculum Modules (Modules A–N):")
        for m in sorted([d for d in MODULES_DIR.iterdir() if d.is_dir()]):
            print(f"   📦 {m.name:40} | {_first_heading(m / 'README.md')}")

    if LABS_DIR.exists():
        print("\n🧪 Hands-On Labs (L1–L4):")
        for f in sorted(LABS_DIR.glob("*.md")):
            print(f"   🧪 {f.name:40} | {_first_heading(f)}")

    if FLAGSHIP_DIR.exists():
        print(f"\n🏗️ Flagship Project: {FLAGSHIP_DIR.relative_to(BASE_DIR)}")
        print(f"   🚀 {FLAGSHIP_DIR.name:40} | {_first_heading(FLAGSHIP_DIR / 'README.md')}")

    for p, title in [
        (ARCH_DIR, "Deep-Dive Architectures"),
        (RUNBOOKS_DIR, "Production Incident Runbooks"),
        (INTERVIEW_DIR, "Interview Guides & Flashcards"),
    ]:
        if p.exists():
            print(f"\n📂 {title}:")
            for f in sorted(p.glob("*.md")):
                if f.name == "README.md" and p in (ARCH_DIR, RUNBOOKS_DIR):
                    continue
                print(f"   ⚡ {f.name:40} | {_first_heading(f)}")

    az_count = len(list(AZURE_DIAGRAMS_DIR.glob("*.webp"))) if AZURE_DIAGRAMS_DIR.exists() else 0
    wb_count = len(list(WHITEBOARDS_DIR.glob("*.webp"))) if WHITEBOARDS_DIR.exists() else 0
    print(
        f"\n🖼️ Visual Blueprints: {az_count} Azure DevOps diagrams (assets/azure-devops-diagrams/) "
        f"+ {wb_count} Master Whiteboards (assets/whiteboards/)"
    )
    print("\n" + "=" * 88)


def list_curriculum() -> None:
    print("\n🎓 4-Level Azure-First Curriculum (L1 → L4):\n" + "=" * 88)
    if CURRICULUM_DIR.exists():
        for f in sorted(CURRICULUM_DIR.glob("*.md")):
            print(f"   🎓 {f.name:35} | {_first_heading(f)}")
    print("\n" + "=" * 88)


def list_modules() -> None:
    print("\n📦 Core Curriculum Modules (Modules A–N):\n" + "=" * 88)
    if MODULES_DIR.exists():
        for m in sorted([d for d in MODULES_DIR.iterdir() if d.is_dir()]):
            title = _first_heading(m / "README.md")
            print(f"   📦 {m.name:50} | {title}")
    print("\n" + "=" * 88)


def list_labs() -> None:
    print("\n🧪 Hands-On Azure DevOps & Platform Engineering Labs:\n" + "=" * 88)
    if LABS_DIR.exists():
        for lab in sorted(LABS_DIR.glob("*.md")):
            print(f"   🧪 {lab.name:48} | {_first_heading(lab)}")
    print("\n" + "=" * 88)


def show_flagship() -> None:
    print("\n🏗️ Flagship Project: Enterprise Banking Data Platform (EBDP)\n" + "=" * 88)
    if not FLAGSHIP_DIR.exists():
        print("Flagship project directory not found.")
        return
    print(f"Root: {FLAGSHIP_DIR.relative_to(BASE_DIR)}\n")
    for item in sorted(FLAGSHIP_DIR.rglob("*")):
        if item.is_file():
            print(f"   📄 {item.relative_to(FLAGSHIP_DIR)}")
    print("\n" + "=" * 88)


def list_diagrams() -> None:
    print("\n🖼️ Visual Architecture Blueprints:\n" + "=" * 88)
    if AZURE_DIAGRAMS_DIR.exists():
        az_files = sorted(AZURE_DIAGRAMS_DIR.glob("*.webp"))
        print(f"📘 Azure DevOps & Platform Engineering Diagrams ({len(az_files)} files in assets/azure-devops-diagrams/):")
        for f in az_files:
            print(f"   🖼️ {f.name}")
    if WHITEBOARDS_DIR.exists():
        wb_files = sorted(WHITEBOARDS_DIR.glob("*.webp"))
        print(f"\n📗 Master Ecosystem Whiteboard Blueprints ({len(wb_files)} files in assets/whiteboards/):")
        print("   Index & 5-persona breakdowns: docs/whiteboard_diagrams/README.md")
        for f in wb_files[:10]:
            print(f"   🖼️ {f.name}")
        if len(wb_files) > 10:
            print(f"   ... and {len(wb_files) - 10} more blueprints in assets/whiteboards/")
    print("\n" + "=" * 88)


def show_roadmap() -> None:
    print("\n🗺️ 36-Week Mastery Roadmap (L1 → L4):\n" + "=" * 88)
    if not ROADMAP_FILE.exists():
        print("docs/ROADMAP.md not found.")
        return
    lines = ROADMAP_FILE.read_text(encoding="utf-8").splitlines()
    for line in lines:
        if line.startswith(("## ", "- [")):
            print(line)
    print("\nFull tracker: docs/ROADMAP.md")
    print("=" * 88)


def list_runbooks() -> None:
    print("\n🚨 Production Incident Runbooks:\n" + "=" * 88)
    for rb in sorted(RUNBOOKS_DIR.glob("*.md")):
        if rb.name == "README.md":
            continue
        print(f"   🚨 {rb.name:58} | {_first_heading(rb)}")
    print("\n" + "=" * 88)


def list_architectures() -> None:
    print("\n🏛️ Deep-Dive Architectures:\n" + "=" * 88)
    for arch in sorted(ARCH_DIR.glob("*.md")):
        if arch.name == "README.md":
            continue
        print(f"   🏛️ {arch.name:58} | {_first_heading(arch)}")
    print("\n" + "=" * 88)


def list_interviews() -> None:
    print("\n🎓 4-Tier Interview Preparation Matrix & Flashcards:\n" + "=" * 88)
    for iv in sorted(INTERVIEW_DIR.glob("*.md")):
        print(f"   🎓 {iv.name:48} | {_first_heading(iv)}")
    print("\n" + "=" * 88)


def list_ecosystem() -> None:
    print(
        """
🌐 Modern Data Engineering Ecosystem Cross-Navigation:
========================================================================================
Central Platform: https://moderndataengineer.uk (11,280+ verified assets)
Sister Repositories:
• Databricks Handbook:         https://github.com/santoshjammi29/data-engineering-handbook/tree/main/databricks
• PySpark Handbook:            https://github.com/santoshjammi29/data-engineering-handbook/tree/main/pyspark
• SQL Handbook:                https://github.com/santoshjammi29/data-engineering-handbook/tree/main/sql
• Azure Cheat Sheet:           https://github.com/santoshjammi29/data-engineering-handbook/tree/main/databricks/azure-reference
• dbt Handbook:                https://github.com/santoshjammi29/data-engineering-handbook/tree/main/sql/dbt
• Streaming Handbook:          https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/streaming
• Data System Design:          https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design
• Azure Databricks Blueprints: https://github.com/santoshjammi29/data-engineering-handbook/tree/main/databricks/projects/blueprints
• Banking Risk Lakehouse:      https://github.com/santoshjammi29/data-engineering-handbook/tree/main/databricks/projects/banking-risk
• Spark Experiments:           https://github.com/santoshjammi29/data-engineering-handbook/tree/main/pyspark/experiments
• Interview Handbook:          https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/interview-preparation
• Security Handbook:           https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd/security
• DataOps & Platform (This):   https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd
========================================================================================
"""
    )


def show_doc(path: Path) -> None:
    if path.is_dir():
        path = path / "README.md"
    if not path.is_file():
        sys.exit(f"No document at {path}. Use --list to browse the catalog.")
    print("\n" + "=" * 88)
    print(f"📄 Displaying: {path.name}")
    print("=" * 88 + "\n")
    print(path.read_text(encoding="utf-8"))
    print("\n" + "=" * 88)


def main() -> None:
    if len(sys.argv) < 2 or "--help" in sys.argv or "-h" in sys.argv:
        print(
            """
Usage: python3 scripts/interactive_shell.py [COMMAND]

Commands:
  --list             List complete catalog (curriculum, modules, labs, flagship, architectures, runbooks, interview)
  --curriculum       List the 4-level Azure-first curriculum (L1–L4)
  --modules          List all core modules
  --labs             List all hands-on labs (L1–L4)
  --flagship         Show the Enterprise Banking Data Platform (EBDP) flagship project layout
  --diagrams         List Azure DevOps diagrams and Master Whiteboards
  --roadmap          Show the 36-week mastery roadmap milestones
  --architectures    List deep-dive architectural specifications
  --runbooks         List production incident triage runbooks
  --interview        List tiered interview guides, hub, and flashcard deck
  --governance       Show Gap Analysis and Version Governance summary
  --ecosystem        Show cross-repository deep links and platform URLs
  --view <file>      Read a document or a directory containing README.md
"""
        )
        sys.exit(0)

    arg = sys.argv[1]
    dispatch = {
        "--list": list_all,
        "--curriculum": list_curriculum,
        "--modules": list_modules,
        "--labs": list_labs,
        "--flagship": show_flagship,
        "--diagrams": list_diagrams,
        "--roadmap": show_roadmap,
        "--architectures": list_architectures,
        "--runbooks": list_runbooks,
        "--interview": list_interviews,
        "--governance": lambda: show_doc(BASE_DIR / "docs" / "VERSION_AND_DEPENDENCY_GOVERNANCE.md"),
        "--ecosystem": list_ecosystem,
    }
    if arg in dispatch:
        dispatch[arg]()
    elif arg == "--view" and len(sys.argv) > 2:
        target = Path(sys.argv[2])
        if not target.is_absolute():
            target = BASE_DIR / target
        show_doc(target)
    else:
        print(f"Unknown argument: {arg}. Use --help for options.")
        sys.exit(1)


if __name__ == "__main__":
    main()
