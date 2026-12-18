# Step 03 (`L2–L3` Practitioner → Senior): CI/CD Delivery — GitHub Actions, Databricks DABs & dbt Slim CI

> **Mastery Level**: `L2–L3` Practitioner to Senior DataOps Engineer | **Estimated Time**: 120 mins  
> **Prerequisites**: [Step 02: Infrastructure as Code & Terraform](02-iac-terraform-and-cloud-networking.md)  
> **Navigation**: [← Step 02](02-iac-terraform-and-cloud-networking.md) · [Guide Index](README.md) · [Next: Step 04 Prod Deployments & Triage →](04-production-deployments-and-incident-triage.md)

---

## 1. Mental Model: Build Once, Promote Everywhere

A golden rule of enterprise CI/CD is **Artifact Immutability**:
- You compile, lint, test, and package your code **once** (Python wheel `.whl`, SQL `.dacpac`, container image `@sha256:...`, or Databricks bundle manifest).
- You promote that **exact same signed artifact** across `DEV → TEST → SIT → UAT → PROD`, changing **only** environment-specific configuration (catalog names, endpoints, service principals).
- Rebuilding code inside the `Deploy_PROD` stage is an anti-pattern: a floating dependency update could ship untested code directly to production.

```mermaid
flowchart LR
    PR["Pull Request"] -->|"Lint + pytest + Gitleaks"| Validate["CI Validation<br/>(DABs Validate + dbt Slim CI)"]
    Validate -->|"Merge to main"| Build["Build Once<br/>(.whl + SBOM + SHA256)"]
    Build -->|"Keyless OIDC"| Dev["Deploy DEV<br/>(Auto)"]
    Dev -->|"Integration + Data Tests"| Uat["Deploy UAT<br/>(Staging Gate)"]
    Uat -->|"CAB Approval + Exclusive Lock"| Prod["Deploy PROD<br/>(run_as Service Principal)"]
```

---

## 2. Keyless GitHub Actions CI/CD with OIDC Federation

Modern CI/CD **never stores static cloud passwords or Databricks Personal Access Tokens (`dapi...`)** in GitHub Secrets. Instead, GitHub's OIDC provider issues a short-lived signed JWT (`id-token: write`) that Microsoft Entra ID / AWS IAM exchanges for a 15–60 minute access token scoped strictly to that repository and environment (`environment: prod`).

### Production GitHub Actions Workflow (DABs + dbt + Keyless Azure OIDC)
```yaml
name: Lakehouse CI/CD (DABs + dbt + OIDC)

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

permissions:
  id-token: write   # Required for keyless OIDC token exchange
  contents: read

jobs:
  ci-validate:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Lint & Unit Test Python/PySpark
        run: |
          pip install -r requirements.txt
          ruff check .
          pytest -q
      - name: Secret Scan (Gitleaks)
        uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

  deploy-dev:
    needs: ci-validate
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    environment: dev
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      - uses: databricks/setup-cli@main
      - name: Validate & Deploy Databricks Asset Bundle (DEV)
        run: |
          databricks bundle validate -t dev
          databricks bundle deploy -t dev

  deploy-prod:
    needs: deploy-dev
    runs-on: ubuntu-24.04
    environment: prod   # Enforces GitHub Required Reviewers + Branch Protection
    concurrency:
      group: lakehouse-prod-deploy
      cancel-in-progress: false # Never cancel an in-flight PROD deploy
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      - uses: databricks/setup-cli@main
      - name: Plan & Deploy Databricks Asset Bundle (PROD)
        run: |
          databricks bundle validate -t prod
          databricks bundle deploy -t prod
```

> **Azure DevOps Parity**: For enterprise Azure DevOps YAML multi-stage templates (`extends`, `AzureCLI@2` WIF, Exclusive Locks, ServiceNow CAB gates), see [Module 01: Azure Pipelines](../../modules/01_azure_devops_yaml_pipelines/README.md) and [`projects/enterprise-azure-data-platform-devops/pipelines/azure-pipelines-master.yml`](../../projects/enterprise-azure-data-platform-devops/pipelines/README.md).

---

## 3. Databricks Asset Bundles (DABs) — Production Pattern

Databricks Asset Bundles (`databricks.yml`) declare jobs, Lakeflow Declarative Pipelines (DLT), Python wheels, and Unity Catalog targets in Git:

```yaml
# databricks.yml
bundle:
  name: enterprise_lakehouse_bundle

include:
  - resources/*.yml

variables:
  catalog_name:
    default: dev_catalog

targets:
  dev:
    mode: development        # Prefixes jobs with [dev <user>], pauses schedules
    default: true
    workspace:
      host: https://adb-111111111111.1.azuredatabricks.net
    variables:
      catalog_name: dev_catalog

  prod:
    mode: production         # Locks unmanaged UI edits, enforces run_as SP
    workspace:
      host: https://adb-999999999999.9.azuredatabricks.net
      root_path: /Workspace/Users/sp-prod/.bundle/${bundle.name}/${bundle.target}
    run_as:
      service_principal_name: "<PROD_SERVICE_PRINCIPAL_APP_ID>"
    variables:
      catalog_name: prod_catalog
```

### Critical DABs Rules
- **Always use `mode: development` in `dev`**: Isolates each engineer's sandbox and automatically pauses cron schedules so dev runs never spam alerts or burn compute.
- **Always use `run_as.service_principal_name` in `prod`**: Production jobs must never run under a human developer's identity (when they leave the company, production breaks).
- **Use Ephemeral Job Clusters or Serverless Compute**: Never attach scheduled production ETL to expensive interactive All-Purpose clusters.

> **Repo Deep Dive**: See [Module 09: Data Platform Deployment Engineering](../../modules/09_data_platform_deployment_engineering/README.md) and the live 5-environment bundle at [`projects/enterprise-azure-data-platform-devops/databricks-fabric/databricks.yml`](../../projects/enterprise-azure-data-platform-devops/databricks-fabric/databricks.yml).

---

## 4. dbt Slim CI & Model Contracts

Running `dbt build` across 800 models on every Pull Request is slow and expensive. **dbt Slim CI** compares your PR against production's `manifest.json` and builds/tests **only modified models and their downstream dependents**:

```bash
# 1. Fetch latest production manifest.json from artifact storage (ADLS/S3)
# 2. Build & test ONLY modified models + 1 level downstream, deferring upstream refs to PROD
dbt build \
  --select state:modified+1 \
  --defer \
  --state ./prod_manifest \
  --target ci \
  --fail-fast
```

### Enforcing Schema Contracts in `models/gold/schema.yml`
```yaml
models:
  - name: fct_daily_ledger
    config:
      contract:
        enforced: true # Fails build if column names or data types drift
    columns:
      - name: transaction_id
        data_type: string
        constraints:
          - type: not_null
          - type: primary_key
        data_tests:
          - unique
          - not_null
      - name: net_amount_usd
        data_type: decimal(18,2)
        constraints:
          - type: not_null
```

> **Monorepo Deep Dive**: Explore the full dbt curriculum in [`sql/dbt/README.md`](../../../sql/dbt/README.md).

---

## 5. Bad vs. Good Practice (Data CI/CD)

| Dimension | ❌ Bad Practice | ✅ Good Practice | Operational Impact |
| :--- | :--- | :--- | :--- |
| **CI Authentication** | Long-lived Databricks PAT (`dapi...`) in CI secrets | Keyless **Entra OIDC / WIF** short-lived tokens | Zero credential rotation outages or leaked static tokens |
| **Concurrency** | Two merges trigger overlapping `deploy-prod` jobs | `concurrency: cancel-in-progress: false` / AzDO **Exclusive Lock** | Prevents half-applied schemas or corrupted state |
| **dbt PR Testing** | Running full `dbt build` on all models (45 min, high DBU cost) | **dbt Slim CI** (`state:modified+ --defer`) + `contract: enforced` | 3-minute PR feedback and zero breaking schema surprises |
| **SQL Server / DWH** | Running ad-hoc `ALTER TABLE` scripts manually | Declarative `.sqlproj` → `.dacpac` + `SqlPackage /Action:Script` review | Deterministic, drift-checked schema deployments |

---

## 6. Step-by-Step Verification Commands (`[READ-ONLY]`)

```bash
# 1. Validate DABs bundle syntax & variable resolution before deploy
databricks bundle validate -t dev

# 2. Preview exact remote diff before touching PROD
databricks bundle plan -t prod

# 3. Validate dbt project graph & contracts without mutating PROD
dbt parse && dbt ls --select state:modified+ --state ./prod_manifest
```

---

## 7. Continue Your Path

- **Next Chapter**: [Step 04: Production Deployments, Rollbacks & SEV-1 Incident Triage →](04-production-deployments-and-incident-triage.md)
- **Related Hands-On Labs**: [Lab 02: Multi-Stage Templates](../../exercises/lab_02_azure_pipelines_multistage_templates.md) · [Lab 07: AKS GitOps, Databricks DABs & Fabric](../../exercises/lab_07_aks_gitops_databricks_fabric.md) · [Lab 15: Service Principal WIF Auth](../../exercises/lab_15_service_principal_wif_auth.md)
