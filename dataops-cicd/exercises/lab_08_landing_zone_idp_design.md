# Lab 08: Enterprise Azure Landing Zones, Multi-Subscription Governance, FinOps & IDP Blueprint Design

> **Level**: `L4 (Architect / Lead)` | **Estimated Time**: 120 minutes  
> **Prerequisites**: [Labs 01–07](README.md), familiarity with Azure CAF Landing Zones & DORA metrics  
> **Curriculum Alignment**: [`curriculum/level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md)

---

## Learning Objectives
1. Design a **Management Group & Multi-Subscription Azure Landing Zone** separating Platform Connectivity/Identity/Management from `DEV`/`TEST`/`UAT`/`PROD` Data Landing Zones.
2. Author **Azure Policy + FinOps Tagging Guardrails** (`CostCenter`, `Environment`, `DataClassification`) and **SLOs / Error Budgets**.
3. Design a **Golden-Path Internal Developer Platform (IDP)** onboarding spec so new banking data domains provision compliant Azure DevOps pipelines, Terraform workspaces, and Key Vault/ADLS baselines in under 15 minutes.

---

## Exercises

### Exercise 8.1 — Design Management Group & Subscription Topology
Draw and document the enterprise hierarchy for the anonymized financial-services platform:
```mermaid
flowchart TB
    Root["Tenant Root Group"] --> Platform["Platform Management<br/>Group"]
    Root --> LandingZones["Landing Zones<br/>Management Group"]

    Platform --> Identity["sub-platform-identity<br/>Entra Domain Services<br/>/ WIF"]
    Platform --> Connectivity["sub-platform-connectivity<br/>Hub VNet, Azure<br/>Firewall, Private DNS"]
    Platform --> Management["sub-platform-management<br/>Central Log<br/>Analytics,<br/>Defender"]

    LandingZones --> NonProd["Non-Prod Data LZ<br/>sub-ebdp-dev / test /<br/>uat"]
    LandingZones --> Prod["Prod Data LZ<br/>sub-ebdp-prod Deny<br/>Public IP + Enforce<br/>Purge Protection"]
```

### Exercise 8.2 — Define an Azure Policy FinOps & Security Guardrail Spec
Create `/tmp/lab08-idp/policy-assignment-spec.json` enforcing mandatory `CostCenter` tags and blocking public storage blob access across all Landing Zone subscriptions:

```bash
mkdir -p /tmp/lab08-idp
cat <<'EOF' > /tmp/lab08-idp/policy-assignment-spec.json
{
  "managementGroup": "mg-ebdp-landing-zones",
  "policies": [
    {
      "name": "require-cost-center-tag",
      "effect": "Deny",
      "tagName": "CostCenter",
      "exemptions": []
    },
    {
      "name": "deny-public-blob-access",
      "effect": "Deny",
      "resourceType": "Microsoft.Storage/storageAccounts",
      "property": "allowBlobPublicAccess",
      "requiredValue": false
    },
    {
      "name": "enforce-keyvault-purge-protection",
      "effect": "Deny",
      "resourceType": "Microsoft.KeyVault/vaults",
      "property": "enablePurgeProtection",
      "requiredValue": true
    }
  ]
}
EOF
```

### Exercise 8.3 — Author a Golden-Path IDP Domain Onboarding Contract
Create `/tmp/lab08-idp/domain-onboarding.yaml` representing the self-service manifest a product squad submits to scaffold a new data domain on the flagship platform:

```bash
cat <<'EOF' > /tmp/lab08-idp/domain-onboarding.yaml
apiVersion: platform.ebdp.internal/v1
kind: DataDomainBlueprint
metadata:
  domainName: retail-payments
  ownerTeam: payments-data-engineering
  costCenter: CC-FIN-PAYMENTS-042
spec:
  templateRef: azure-pipelines-master.yml@ebdp-platform-templates
  environments:
    - dev
    - test
    - uat
    - prod
  capabilities:
    adlsMedallion: true
    azureSqlDacpac: true
    azureDataFactory: true
    logicAppsAlerts: true
    databricksWorkspace: true
  slo:
    dailyLedgerCutoffUtc: "06:00"
    availabilityTargetPercent: 99.9
    monthlyErrorBudgetMinutes: 43
EOF
```

### Exercise 8.4 — Simulate Platform Rollback Readiness Review
Review [`scripts/rollback-playbook.md`](../projects/enterprise-azure-data-platform-devops/scripts/rollback-playbook.md) and define your team's DORA baseline targets:
- **Deployment Frequency**: Multiple `dev` deployments/day; scheduled `prod` release windows
- **Lead Time for Changes**: Under 2 hours from PR approval to `test` verification
- **Change Failure Rate**: Under 5%
- **MTTR**: Under 30 minutes (using immutable artifact redeploy for ADF/Logic Apps and forward-fix/PITR for Azure SQL)

---

## Verification Commands

```bash
# 1. Validate Policy JSON and IDP Onboarding YAML
python3 -c "
import json, yaml, pathlib
p = json.loads(pathlib.Path('/tmp/lab08-idp/policy-assignment-spec.json').read_text())
y = yaml.safe_load(pathlib.Path('/tmp/lab08-idp/domain-onboarding.yaml').read_text())
print('Policies:', [x['name'] for x in p['policies']])
print('IDP Domain:', y['metadata']['domainName'], '| SLO:', y['spec']['slo']['availabilityTargetPercent'])
"

# 2. Verify all flagship files exist and post-deploy verification script is intact
ls -1 projects/enterprise-azure-data-platform-devops/scripts/
```

---

## Deliverables
- [ ] Validated `/tmp/lab08-idp/policy-assignment-spec.json` and `/tmp/lab08-idp/domain-onboarding.yaml`.
- [ ] Completed Management Group / Subscription isolation diagram separating Hub Connectivity from Data Landing Zones.
- [ ] Defined DORA metrics & SRE error budget thresholds aligned to the flagship rollback playbook.
