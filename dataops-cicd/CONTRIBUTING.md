# Contributing to The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook

Thank you for contributing to **The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook** (`santoshjammi29/dataops-cicd-handbook`)—part of the **Modern Data Engineering Lakehouse Ecosystem** ([moderndataengineer.uk](https://moderndataengineer.uk)).

---

## Choose the source before editing

| If you are changing | Edit | Verify |
| --- | --- | --- |
| A catalog row or generated landing page | [Manifest](manifest.json) or [index renderer](scripts/sync_manifest_and_indexes.py) | Run the renderer with `--write`, inspect the diff, then run it with `--check`. |
| A tool or provider version | [Version registry](versions.json) and its consuming template | Follow the [dependency review procedure](docs/VERSION_AND_DEPENDENCY_GOVERNANCE.md). |
| A release procedure | [Reference project](projects/enterprise-azure-data-platform-devops/README.md) and the corresponding [runbook](reference/runbooks/README.md) | Trace artifact creation, approval, deployment and recovery using the documented environment. |

Start a documentation change from the [authoring template](docs/DOC_TEMPLATE.md). In the PR, name the pipeline stage or operator decision affected by the change.

## 1. Core Authoring Standards

Every module, curriculum topic, hands-on lab, runbook, and executable artifact must satisfy these invariants:

1. **Azure-First + Cross-Platform Clarity**:
   - Primary examples target **Azure DevOps YAML Pipelines**, **DevSecOps gates**, **SQL Server `.sqlproj` / DACPAC (`SqlPackage`)**, **Azure Data Factory**, **Azure Logic Apps**, **Power BI / Microsoft Fabric**, **Terraform (`azurerm`)**, **Microsoft Entra WIF**, **AKS GitOps**, **Databricks DABs**, and **Azure Monitor KQL**.
   - Cross-platform comparisons (GitHub Actions, Airflow, dbt, AWS/GCP) belong in clearly labeled secondary tracks (`curriculum/extended/` or `cross-platform/`).
2. **Contrastive Learning (`❌ Anti-Pattern` vs `✅ Production Standard`)**:
   - Explicitly state the operational blast radius of the anti-pattern (e.g., *schema lock outage*, *unapproved PROD apply*, *static secret exposure*).
3. **Executable & Reproducible Code**:
   - Pin tool, task, and provider versions against [`versions.json`](versions.json) and [`docs/VERSION_AND_DEPENDENCY_GOVERNANCE.md`](docs/VERSION_AND_DEPENDENCY_GOVERNANCE.md).
   - Never fake a passing security gate: disabled external scanners/deploys must report `Skipped` (`##vso[task.complete result=Skipped;]`), never a green pass.
4. **Secret Hygiene**:
   - Never commit real client secrets, tenant IDs, subscription IDs, SAS tokens, PATs, or private keys. Use placeholders (`<TENANT_ID>`, `00000000-0000-0000-0000-000000000001`, Key Vault references).
5. **Doc Verification Metadata**:
   - Include a verification footer (`Last verified` and `Verified tool versions`) following [`docs/DOC_TEMPLATE.md`](docs/DOC_TEMPLATE.md).

---

## 2. Repository Taxonomy & Contracts

- **4-Level Progressive Disclosure (`L1`–`L4`)**: Defined in [`docs/TAXONOMY.md`](docs/TAXONOMY.md) (`Foundations`, `Practitioner`, `Senior Engineer`, `Architect / Lead`).
- **11-Section Curriculum Topic Contract**: Every topic in `curriculum/` implements Definition through Prerequisites & Related Topics.
- **12-Section Runbook Contract**: Every incident runbook in `runbooks/` includes an Emergency Decision Tree and sections `## 1.`–`## 12.`.
- **Single Source of Truth**: Update [`manifest.json`](manifest.json) and [`versions.json`](versions.json), then run `python3 scripts/sync_manifest_and_indexes.py --write`.

---

## 3. Pre-Publish Quality Gate Checklist

Before opening a Pull Request or pushing to `main`:

- [ ] **1. Synced Indexes & Versions**: `python3 scripts/sync_manifest_and_indexes.py --check` passes with zero drift.
- [ ] **2. Integrity & Quality Tests**: `python3 scripts/run_tests.py` and `pytest tests/ -v` pass 100%.
- [ ] **3. Static Analysis & Secret Scan**: `ruff check .`, YAML/JSON/XML parsing, and `gitleaks dir --config .gitleaks.toml .` pass.
- [ ] **4. Link & Diagram Hygiene**: All relative Markdown links, heading anchors, and Mermaid diagrams pass parser rules.
- [ ] **5. Visual Asset Invariant**: All `52` canonical whiteboards in `assets/whiteboards/` remain intact; new Azure DevOps diagrams go in `assets/azure-devops-diagrams/` with meaningful `alt` text.

---

## 4. Pull Request Workflow

1. Create a branch from `main` (e.g., `feat/<topic>` or `fix/<scope>`).
2. Make focused commits and update [`CHANGELOG.md`](CHANGELOG.md) when restructuring or adding modules.
3. Run all local checks (`python3 scripts/run_tests.py`, `pytest tests/ -v`, `ruff check .`, `gitleaks`).
4. Verify GitHub Actions CI passes after pushing.

## Local secret scanning

Run `bash scripts/install-hooks.sh` once after cloning to install the gitleaks and large-file pre-commit hook. CI re-checks with gitleaks. CI credential guidance: [Databricks CI credentials](docs/databricks-ci-credentials.md).
