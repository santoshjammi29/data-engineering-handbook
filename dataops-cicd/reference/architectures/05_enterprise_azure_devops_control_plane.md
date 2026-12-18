# 🏛️ Architecture 05: Enterprise Azure DevOps Control Plane & Zero-Trust Delivery

![Azure DevOps Multi-Stage YAML Architecture](../../assets/azure-devops-diagrams/azure_devops_multistage_yaml_architecture.webp)
> *Visual Diagram: Centralized multi-stage Azure DevOps YAML pipeline orchestration with reusable templates, protected Environments, and private VNet runners.*

![Azure Zero-Trust Identity Pipeline](../../assets/azure-devops-diagrams/azure_zero_trust_identity_pipeline.webp)
> *Visual Diagram: Keyless Workload Identity Federation (WIF / OIDC), Azure RBAC least privilege, and Private Link Key Vault resolution.*

![Platform Engineering IDP & Azure Landing Zones](../../assets/azure-devops-diagrams/platform_engineering_idp_landing_zones.webp)
> *Visual Diagram: Platform engineering golden paths separating centralized template governance from autonomous domain delivery.*

> **Domain**: Enterprise CI/CD Platform Architecture & DevSecOps  
> **Target Audience**: Principal DevOps Architects, Platform Engineering Leads, Security Architects  
> **Overview**: Reference control-plane architecture for Azure DevOps at enterprise scale: centralized versioned YAML templates, Workload Identity Federation (WIF), private VNet Managed DevOps Pools / VMSS agents, protected Environments with Required Template checks, and Zero-Secret artifact promotion.

---

## 1. Enterprise Control Plane & Data Plane Topology

In regulated enterprises (banking, financial services, healthcare), **CI/CD runners cannot touch production Azure data services over the public internet**, and **pipelines cannot store static Service Principal secrets**. The control plane separates **Governance** (central template repo + Environment checks) from **Execution** (private VNet-injected self-hosted agents authenticating via WIF):

```mermaid
flowchart TD
    subgraph GovernanceRepo["1. Central Platform<br/>Governance (Protected Repo)"]
        CoreTemplates["platform-templates Repo<br/>(SemVer Tags v2.x.y)"]
        PolicyChecks["Required Template Check<br/>+ Branch Control +<br/>Approvals"]
    end

    subgraph AppRepo["2. Domain Team Repository"]
        AppYAML["azure-pipelines.yml<br/>(Extends Central<br/>Template)"]
        AppCode["Terraform / .sqlproj /<br/>ADF /<br/>Logic Apps / DABs"]
    end

    subgraph ControlPlane["3. Azure DevOps Multi-Stage<br/>Pipeline"]
        CI["Stage 1: Build, Lint,<br/>Test, Trivy/Gitleaks<br/>(Publish Immutable<br/>Artifacts)"]
        Dev["Stage 2: Deploy Dev<br/>(Auto on main)"]
        Stg["Stage 3: Deploy Staging<br/>+ Smoke / DeployReport<br/>Gate"]
        Prod["Stage 4: Deploy Prod<br/>(CAB Approval +<br/>Sequential Lock)"]
    end

    subgraph PrivateExec["4. Private VNet Execution &<br/>Identity"]
        AgentPool["Managed DevOps Pool /<br/>VMSS Agents<br/>(No Public Inbound,<br/>Private DNS)"]
        WIF["Entra ID Workload<br/>Identity Federation<br/>(OIDC JWT Exchange, Zero<br/>Secrets)"]
        KV["Private Link Key Vault<br/>(Runtime Secrets Only)"]
    end

    CoreTemplates --> AppYAML
    AppCode --> CI --> Dev --> Stg --> Prod
    PolicyChecks --> Stg
    PolicyChecks --> Prod
    Prod --> AgentPool
    AgentPool --> WIF
    AgentPool --> KV
```

---

## 2. Low-Level Mechanics & Operational Invariants

### Five Enterprise Azure DevOps Invariants
1. **Build Once, Promote Immutable Artifacts**: Compile `.dacpac`, `ARMTemplateForFactory.json`, Python wheels, and `.tfplan` once in Stage 1 (`Build`), sign/scan with Trivy & Gitleaks, and deploy the exact immutable pipeline artifact across Dev -> Staging -> Prod. Never rebuild from source in Prod stages.
2. **Centralized `extends:` Templates + Required Template Check**: Application teams do not author arbitrary inline deployment steps for Production. Their `azure-pipelines.yml` uses `extends: template: pipelines/data-platform-release.yml@platform-templates`, enforced on Production Environments via the **Required template** check.
3. **100% Keyless Workload Identity Federation (WIF)**:
   - Service Connections use `WorkloadIdentityFederation` bound strictly to `sc://<ORG>/<PROJECT>/<SC_NAME>`.
   - Separate read-only **Plan** Service Connections (`Reader`) from privileged **Apply/Deploy** Service Connections (used only inside gated Environments).
4. **Private VNet Execution for Data-Plane Deployments**: Self-hosted **Managed DevOps Pools** (or ephemeral VMSS/AKS pools) reside in a spoke VNet linked to hub Private DNS Zones (`privatelink.database.windows.net`, `privatelink.vaultcore.azure.net`, `privatelink.dfs.core.windows.net`), ensuring `SqlPackage`, Terraform, and Key Vault calls never traverse public endpoints.
5. **Sequential Concurrency Lock**: Production Environments configure `lockBehavior: sequential` (or `runLatest`) to prevent overlapping infrastructure/schema deployments.

### Production Template Pattern (`extends:` Consumer Pipeline)
```yaml
trigger:
  branches:
    include:
      - main

resources:
  repositories:
    - repository: platform-templates
      type: git
      name: Platform-Core/azure-pipeline-templates
      ref: refs/tags/v2.4.1   # Always pin immutable SemVer tag

extends:
  template: templates/enterprise-data-release.yml@platform-templates
  parameters:
    serviceName: 'payments-lakehouse'
    deployDacpac: true
    deployAdf: true
    deployLogicApps: true
    prodPoolName: 'private-prod-managed-pool'
    prodServiceConnection: 'sc-payments-prod-wif'
```

---

## 3. Trade-Offs & Production Hardening

| Architecture Dimension | Design Choice | Primary Trade-Off | Mitigating Control |
| :--- | :--- | :--- | :--- |
| **Template Coupling** | Centralized `extends:` templates | Teams cannot ad-hoc customize Prod steps | Provide typed `parameters` + extension hook stages (`preSmokeTest`) |
| **Agent Hosting** | Managed DevOps Pools / Ephemeral VMSS | Higher subnet/NAT planning vs hosted runners | Auto-scale to zero off-hours (`standbyCount = 1` during business hours) |
| **Secret Hygiene** | Entra WIF + Azure RBAC | Requires Entra FIC setup per service connection | Automate service connection + FIC creation in Landing Zone Terraform |
| **Supply Chain** | Pinned template tags + SBOM/Trivy gates | Slight PR latency (+60–90s) | Run security scans in parallel fan-out CI jobs |

---

## 4. Verification & Observability

- **Audit Compliance**: Stream Azure DevOps Organization Audit Logs (`Audit Streams`) to Azure Event Hubs -> Log Analytics to alert on unauthorized PAT creation, Environment check bypasses, or Variable Group edits.
- **DORA Metrics**: Track Deployment Frequency, Lead Time for Changes, Change Failure Rate, and MTTR automatically across Environments via Azure DevOps Analytics / Power BI.
- **Quarterly WIF & Pool Chaos Drill**: Simulate agent pool exhaustion (failover to paired-region standby pool) and verify zero static credentials exist in Variable Groups.
