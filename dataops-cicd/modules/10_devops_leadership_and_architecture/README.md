# Module 10 (Module J): DevOps Leadership, Enterprise Architecture, FinOps & SRE

> **Mastery Level**: `L4` Architect / Technical Lead | **Domain**: Enterprise DevOps Operating Models, Azure Landing Zones, Pipeline Standardization, FinOps, DORA Metrics, TDRs, Mentoring & Incident Ownership  
> **Primary Track**: Azure Cloud Adoption Framework (CAF) + Platform Engineering Lead | **Secondary Track**: Cross-Repo Governance & Blameless SRE Culture

![Platform Engineering Internal Developer Platform & Azure Landing Zones](../../assets/azure-devops-diagrams/platform_engineering_idp_landing_zones.webp)

![Enterprise Lakehouse FinOps & Cloud Cost Optimization](../../../assets/whiteboards/lakehouse_finops_cost_optimization.webp)
> *Architectural Blueprint: [Enterprise Lakehouse FinOps & Cloud Cost Optimization](../../docs/whiteboard_diagrams/README.md#lakehouse-finops-cost-optimization).*

---

## 1. Enterprise DevOps Operating Model & Azure Landing Zones

Scaling DevOps from one data team to 25+ domain squads requires shifting from *hero-based manual gatekeeping* to **Federated Platform Governance**:

```mermaid
flowchart TB
    Platform["Platform Engineering<br/>Team (Golden YAML<br/>Templates, Landing<br/>Zones, IDP)"] -->|"Self-Service<br/>Templates +<br/>Guardrails"| StreamA["Retail Data Squad<br/>(Stream-Aligned)"]
    Platform -->|"Self-Service<br/>Templates +<br/>Guardrails"| StreamB["Payments Risk Squad<br/>(Stream-Aligned)"]
    Platform -->|"Central Azure Policy<br/>+ WIF + Private DNS"| Hub["Hub Subscription<br/>(Connectivity, Identity,<br/>Management)"]
    Hub -->|"VNet Peering +<br/>Private Link"| SpokeA["Data Landing Zone A<br/>(DEV / UAT / PROD)"]
    Hub -->|"VNet Peering +<br/>Private Link"| SpokeB["Data Landing Zone B<br/>(DEV / UAT / PROD)"]
```

### Operating Model Boundaries
- **Platform Engineering Team (Enabling / Platform)**: Owns centralized Azure DevOps `extends:` YAML templates, Terraform AzureRM verified modules, self-hosted private VNet agent pools, Azure Policy guardrails, and observability pipelines.
- **Stream-Aligned Data Squads**: Own domain schemas (`.sqlproj`, dbt, DABs, ADF pipelines, Fabric semantic models), on-call Domain Alerts, and business SLAs—building faster *because* security, WIF, and FinOps tagging are inherited automatically.

---

## 2. Anti-Pattern vs Production Standard

| Dimension | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **Pipeline Standardization** | Every squad copy-pastes 400-line `azure-pipelines.yml` files across 50 repos | **Central Governance Repo** exporting versioned `extends:` YAML templates (`@v2`) with required security/approval stages | Eliminates shadow pipelines and patches CVEs across 50 repos in one PR |
| **Architectural Decisions** | Informal Slack messages deciding database engines, networking, or branching | Mandatory **Technical Design Reviews (TDRs)** using [`templates/tdr-template.md`](./templates/tdr-template.md) before implementation | Prevents costly multi-month rework and undocumented compliance gaps |
| **FinOps Accountability** | Monthly billing shock with untagged shared clusters and idle `F64` Fabric capacities | Enforce `CostCenter`, `Owner`, `Domain`, `Environment` via **Azure Policy**, automated non-prod auto-pause, and System Table chargeback | Reduces wasted non-prod compute spend by 30%–55% |
| **Incident Culture** | Blaming the engineer who merged a broken SQL migration or pipeline change | **Blameless Post-Mortems** focused on missing systemic guardrails (e.g., missing `SqlPackage` drift check or exclusive lock) | Improves MTTR and psychological safety across squads |

---

## 3. Deliverables in This Module

1. **[`templates/tdr-template.md`](./templates/tdr-template.md)**: Production Technical Design Review (TDR) template covering Business Context, Options & Trade-Off Matrix, Zero-Trust Security/Network Boundary, FinOps TCO Estimate, BCDR (`RPO`/`RTO`), and Operational Readiness.
2. **[`dora-metrics-and-finops.md`](./dora-metrics-and-finops.md)**: Concrete **DORA Metrics** telemetry design (Deployment Frequency, Lead Time for Changes, Change Failure Rate, MTTR) with Azure Monitor KQL queries and Databricks System Table FinOps SQL queries.

---

## 4. Technical Standards, Pipeline Standardization & Mentoring

As a **DevOps Technical Lead / Staff Platform Engineer**, technical authority comes from clarity, repeatability, and raising the engineering floor across every team:
- **Central Template Versioning**: Pin consumers to semantic major tags (`resources.repositories` with `ref: refs/tags/v2`), publish migration guides for breaking changes, and deprecate `v1` on a published 90-day sunset schedule.
- **Inner-Source Contribution Model**: Allow stream-aligned engineers to open PRs against central Terraform/YAML modules with automated `terraform test` / YAML validation gates and Architecture Guild review.
- **Structured Mentoring & Code Review Rubrics**: Coach engineers from *ad-hoc scripting* (`L1`–`L2`) to *idempotent, observable, rollback-safe systems thinking* (`L3`–`L4`) by asking three questions on every PR:
  1. *What happens if this pipeline runs twice in a row (idempotency)?*
  2. *What happens if it fails halfway through in `PROD` (blast radius & rollback)?*
  3. *How will the on-call engineer diagnose this at 02:00 UTC (telemetry & runbooks)?*

---

## 5. Production Incident Ownership & Blameless Post-Mortems

Every production service deployed through Azure DevOps must have explicit **Incident Ownership**, documented Runbooks (see [`../../runbooks/`](../../reference/runbooks/)), and standardized severity classification:

### Incident Classification Matrix
- **SEV 1 (Critical Outage)**: Production revenue pipeline halted, corrupted financial ledger, or security breach. Escalation within 5 minutes; dedicated Incident Commander (IC) + Comms Lead; 15-minute status cadence.
- **SEV 2 (Major Impairment)**: Downstream analytics delay exceeding 2 hours; SLA violated for executive dashboards or regulatory reporting. Escalation within 15 minutes.
- **SEV 3 (Minor Degraded)**: Non-critical pipeline delay with valid workaround; triaged within business hours.
- **SEV 4 (Cosmetic)**: Documentation or low-priority telemetry discrepancy.

### Blameless Post-Mortem Contract (Required Within 48 Hours of SEV 1 / SEV 2)
1. **Timeline of Events (UTC)**: Detection time (`MTTD`), mitigation time (`MTTR`), and exact commit/release ID.
2. **Root Cause & Contributing Systemic Factors**: Use *5 Whys* focused on process, tooling, and missing automated checks—never individual human blame.
3. **Action Items with Owners & Due Dates**: Every SEV 1 post-mortem must produce at least one **preventive engineering control** (e.g., an automated CI check, Terraform Sentinel/Azure Policy rule, or alert threshold refinement) tracked in Azure Boards.

---

## 6. Official Documentation References

- [Microsoft Cloud Adoption Framework: Azure Landing Zones](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/)
- [Microsoft Learn: Azure Pipelines Template Security & Governance](https://learn.microsoft.com/azure/devops/pipelines/security/templates?view=azure-devops)
- [Google DORA: Four Key DevOps Metrics](https://dora.dev/guides/dora-metrics-four-keys/)
- [FinOps Foundation: Cloud FinOps Framework](https://www.finops.org/framework/)
