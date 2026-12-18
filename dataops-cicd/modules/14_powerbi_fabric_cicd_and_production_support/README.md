# Module 14 (Module N): Power BI & Microsoft Fabric CI/CD and Production Support

> **Mastery Level**: `L2`–`L4` Practitioner to Platform Architect | **Domain**: Power BI Project (PBIP), Git Integration, Deployment Pipelines, REST APIs, XMLA, Tabular Editor, Gateways, RLS/OLS & Production Incident Triage  
> **Primary Stack**: Power BI Service • Power BI Desktop (`.pbip` / TMDL / PBIR) • Power BI REST APIs (`v1.0`) • XMLA Endpoints • Microsoft Fabric Workspaces & Capacity

![Power BI VertiPaq & Direct Lake Architecture](../../../assets/whiteboards/powerbi_direct_lake_vertipaq.webp)
> *Architectural Blueprint: [Power BI VertiPaq & Direct Lake Architecture](../../docs/whiteboard_diagrams/README.md).*

---

## 1. End-to-End Power BI & Fabric CI/CD Architecture

```mermaid
flowchart TB
    PBI["Power BI Desktop PBIP<br/>(TMDL + PBIR) in Git"] -->|"PR + Validation"| Repo["Azure Repos / GitHub<br/>(main branch)"]
    Repo -->|"Git Sync<br/>(updateFromGit)"| DevWS["DEV Workspace<br/>(pbi-ebdp-dev-banking)"]
    DevWS -->|"REST API: deployAll<br/>+ Deployment Rules"| TestWS["TEST / SIT Workspaces<br/>(Rebind SQL & Gateway)"]
    TestWS -->|"ADO Approval Gate"| UatWS["UAT Workspace<br/>(Business Sign-Off)"]
    UatWS -->|"CRQ + Service<br/>Principal"| ProdWS["PROD Workspace<br/>(pbi-ebdp-prod-banking)"]
    ProdWS -->|"Post-Deploy Refresh API"| Refresh["Semantic Model Refresh<br/>& Smoke Verification"]
```

---

## 2. `.pbix` vs. `.pbip` (Power BI Project Format)

| Dimension | Legacy `.pbix` Binary | Modern `.pbip` (Power BI Project) |
|---|---|---|
| **Storage Format** | Monolithic opaque ZIP binary (`DataModel` binary blob) | Human-readable Git-friendly text folders (`SemanticModel/` in **TMDL** + `Report/` in **PBIR** JSON) |
| **Git Diff & Code Review** | Impossible (`binary files differ`) | Full line-by-line PR diff on DAX measures, RLS roles, relationships, and M queries |
| **Merge Conflict Resolution** | Complete overwrite only | Standard Git conflict resolution across individual `.tmdl` / `.json` files |
| **Fabric Git Integration** | Not supported natively | **Supported natively** with Azure Repos and GitHub |
| **CI Validation** | Limited to file existence | Automated JSON/TMDL parsing, Best Practice Analyzer (Tabular Editor BPA), and parameter checks |

---

## 3. Comparing Power BI Deployment Methods & Real Constraints

> [!IMPORTANT]
> **Not all Power BI components behave identically across CI/CD mechanisms.** Always verify item-level limitations before promising zero-touch automation.

| Deployment Method | How It Works | Best For | Known Constraints & Limitations |
|---|---|---|---|
| **1. Power BI Deployment Pipelines + REST API (`deployAll`)** | Promotes items between assigned stage workspaces (`DEV → TEST → PROD`) and applies **Deployment Rules** (parameter/data source rebinding). | Standard enterprise promotion orchestrated from Azure DevOps. | Max **3 native stages** in classic Power BI Deployment Pipelines (use **Fabric Deployment Pipelines** for up to **10 stages**, e.g., `DEV→TEST→SIT→UAT→PROD`!); Dataflows Gen1/Gen2 and Paginated Reports have distinct rule limits; initial dataset credentials must still be bound once per stage. |
| **2. Git Integration + `updateFromGit` REST API** | Syncs workspace directly with a Git branch (`main` / `release`). | `DEV` developer collaboration or pure GitOps (`fabric-cicd`). | Requires Premium/Fabric capacity; **does not natively rewrite SQL connection parameters** during sync unless paired with `fabric-cicd` `parameter.yml` or post-sync XMLA/REST parameter updates. |
| **3. XMLA Read/Write + Tabular Editor CLI** | Connects directly to workspace XMLA endpoint (`powerbi://api.powerbi.com/v1.0/myorg/<ws>`) to deploy `.bim`/TMDL metadata only. | Zero-downtime **semantic model metadata-only** deploys preserving existing partitions & incremental refresh data! | **Semantic models only** (does not deploy `.pbix`/PBIR reports); requires Premium/PPU/Fabric capacity with XMLA Read/Write enabled; Service Principal needs Workspace Admin/Contributor. |
| **4. `POST /imports` (`.pbix` upload API)** | Uploads binary `.pbix` directly to workspace. | Legacy `.pbix` reports where `.pbip` is not yet adopted. | Overwrites existing partitions/incremental history unless carefully separated (`model` vs `thin report`); >1 GB upload limits. |

---

## 4. Module Files Navigation

1. **[`powerbi-deployment-automation.md`](./powerbi-deployment-automation.md)**: Complete implementation guide covering Service Principal & Tenant Settings setup, Workspace RBAC, Semantic Model Parameterization, Data Source/Gateway binding, RLS/OLS, Deployment Rules, `deployAll` REST API, XMLA/Tabular Editor CI/CD, and post-deploy refresh polling.
2. **[`powerbi-production-incidents.md`](./powerbi-production-incidents.md)**: Troubleshooting decision tree, **20 detailed Power BI production incident playbooks** (Refresh, Gateway, RLS, Service Principal, XMLA, Capacity Throttling, DAX/Memory, DirectQuery, Incremental Refresh, Fabric sync), diagnostic tool guide, and interview Q&A bank.
