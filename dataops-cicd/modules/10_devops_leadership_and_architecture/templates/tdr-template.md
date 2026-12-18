# Technical Design Review (TDR): <Feature / Platform Capability Title>

> **TDR ID**: `TDR-YYYY-NNN` | **Status**: `Draft | In Review | Approved | Superseded`  
> **Author**: `<Name, Role>` | **Reviewers**: `<Platform Architect, Security Lead, FinOps Lead>`  
> **Target Domain / Landing Zone**: `<Subscription / Domain Name>` | **Date**: `YYYY-MM-DD`

---

## 1. Executive Summary & Business Context
- **Problem Statement**: Clearly state the business or operational bottleneck being solved.
- **Scope (In / Out)**: Explicitly define what this design delivers and what is deferred to future phases.
- **Success Criteria / KPIs**: Measurable targets (e.g., deployment lead time under 30 min, 99.9% SLA, RPO under 15 min).

---

## 2. Architecture & Data/Control Flow

*(Insert high-level Mermaid diagram or link to architectural blueprint)*

```mermaid
flowchart TB
    Source["Upstream System / Repo"] -->|"Private Link / WIF"| Platform["Proposed Component"]
    Platform -->|"Telemetry"| Monitor["Azure Monitor / Log<br/>Analytics"]
```

---

## 3. Options Evaluated & Trade-Off Matrix

Document at least **two** viable architectural alternatives alongside the recommended option.

| Criterion | Option A (Recommended): `<Name>` | Option B: `<Name>` | Option C: Do Nothing |
|---|---|---|---|
| **Operational Complexity** | Medium (managed PaaS) | High (custom K8s ops) | Low short-term, high tech debt |
| **Security & Zero-Trust Fit** | Native Private Link + Entra WIF | Requires custom token proxy | Fails compliance audit |
| **Monthly Run-Rate (Est.)** | `$X,XXX / month` | `$Y,YYY / month` | High manual incident cost |
| **Reversibility / Lock-In** | Standard Terraform + SQL/Delta | Proprietary SaaS lock-in | N/A |

---

## 4. Security, Identity & Network Boundary
- **Authentication**: Confirm Entra ID Workload Identity Federation / Managed Identity (zero static secrets/PATs).
- **Network Isolation**: Confirm Private Endpoints, Private DNS Zones, and VNet integration (no public internet endpoints).
- **Data Protection**: Encryption at rest (CMK/PMK), TLS 1.2+, Unity Catalog / SQL row-level or dynamic masking requirements.
- **RBAC Scope**: Exact least-privilege roles assigned per environment (`DEV`, `UAT`, `PROD`).

---

## 5. Reliability, BCDR & Rollback Strategy
- **SLIs / SLOs & Error Budget**: Target availability/freshness SLO and burn-rate alerting thresholds.
- **Failure Modes**: What happens during regional outage, schema drift, or upstream API throttling?
- **Rollback Plan**: Exact procedure to revert safely (e.g., Terraform state restore, Blue-Green slot swap, expand-contract SQL compatibility, Delta `RESTORE TABLE`).
- **RPO / RTO**: Quantified Recovery Point Objective and Recovery Time Objective.

---

## 6. FinOps & Cost Governance
- **Estimated Monthly Cost**: Compute, storage, networking (Private Link / cross-region egress), and monitoring ingestion breakdown.
- **Cost Controls**: Auto-pause schedules for `DEV`/`TEST`, cluster autoscaling limits, Spot/Reserved Instance strategy, and mandatory Azure Policy tags (`CostCenter`, `Owner`, `Environment`).

---

## 7. Operational Readiness Checklist
- [ ] Azure DevOps multi-stage YAML pipeline uses central governance templates.
- [ ] Pre-commit / secret scanning (`TruffleHog`, `Ruff`, `SQLFluff`) enabled.
- [ ] Runbooks authored/updated under `runbooks/` with Severity classification and diagnostic commands.
- [ ] Azure Monitor alerts routed to on-call Action Groups.

---

## 8. Decision Sign-Off

| Role | Name | Decision | Date |
|---|---|---|---|
| **Platform Architect** | | `Pending / Approved` | |
| **Cloud Security Lead** | | `Pending / Approved` | |
| **Domain Engineering Lead** | | `Pending / Approved` | |
