# Microsoft Fabric & Power BI: CI/CD, RLS & CU FinOps Guide

## 1. Git Integration & Deployment Pipelines
- Store semantic models in **PBIP / TMDL** text format so pull requests diff DAX measures cleanly.
- Promote workspaces `Dev -> Test -> Prod` with automated dataset parameter swaps.

## 2. Row-Level Security (RLS) & Zero Trust
- Define dynamic RLS roles (`[Region] = USERPRINCIPALNAME()`) inside the semantic model or Unity Catalog upstream.
- Never share static storage keys across Direct Lake shortcuts — bind Entra ID / Managed Identity.

## 3. Capacity Unit (CU) FinOps Controls
- Monitor smoothing/bursting in the **Fabric Capacity Metrics** app.
- Schedule heavy Lakehouse compaction outside peak interactive BI hours and enable auto-pause on dev/test F-SKUs.
