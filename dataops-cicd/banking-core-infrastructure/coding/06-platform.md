# 6 · Connect the script to the platform

[Path](README.md) · Previous [Languages](05-languages.md) · Next [Interview practice](07-practice.md)

## Read an Azure DevOps pipeline

This training job runs on a Linux agent. It checks the repository code against fixtures. Keep the intentionally stale inventory out of real release approvals.

```yaml
trigger:
  branches:
    include:
      - main

parameters:
  - name: runGitLab
    type: boolean
    default: false

pool:
  vmImage: ubuntu-latest

variables:
  lab: dataops-cicd/banking-core-infrastructure/coding/lab

steps:
  - checkout: self
    fetchDepth: 0
    fetchTags: true
    persistCredentials: false

  - bash: |
      set -euo pipefail
      git rev-parse HEAD
      bash -n verify.sh
      python3 -m unittest -v test_lab.py
    workingDirectory: $(lab)
    displayName: Validate scripts

  - ${{ if eq(parameters.runGitLab, true) }}:
      - bash: bash git-drill.sh
        workingDirectory: $(lab)
        displayName: Simulate concurrent changes
```

- **Template expansion** decides whether to include the optional job step. The boolean parameter is evaluated before the agent starts.
- **Macro expansion** supplies the lab directory to the task. Inside Bash, similar-looking dollar parentheses mean command substitution.
- **Runtime conditions** such as succeeded() decide whether a step runs after earlier results. Keep deployment approvals on protected resources.
- Full history supports comparisons and tags. The offline drill creates its own history. A fast lint-only job can use a smaller checkout.
- Pin and verify tool versions when reproducibility matters. A skipped optional interpreter requires a separate mandatory job if its output is a release requirement.

## Track the release across systems

```mermaid
flowchart TD
    A[Reviewed source SHA] --> B[Build and scan]
    B --> C[Nexus digest]
    C --> D[Approved deployment]
    D --> E[Live inventory]
    E --> F{Expected digest?}
    F -->|No| G[Hold and investigate]
    F -->|Yes| H[Verify customer job]
    H --> I[Attach change evidence]
```

| Boundary | What to record | Failure to investigate |
|---|---|---|
| Git → CI | Reviewed SHA, actual build SHA and run ID | PR validation may build a temporary merge commit |
| CI → Nexus | Component coordinates, digest and SBOM | A tag moved or the wrong repository received the package |
| Nexus → AKS | Approved digest, deployment revision and platform | A node runs a different platform manifest |
| AKS → SQL | Runtime identity and schema compatibility | Pipeline succeeded but the worker cannot read the ledger |
| Worker → customer | Job ID, completion time and document validation | Retries conceal a missed or duplicated statement |

## Infra review worksheet

**Networking.** A private agent times out reaching Nexus. From the approved network, compare the configured hostname with its expected DNS result. Check route, firewall decision and certificate chain. An HTTP 403 means a responder returned an authorization decision. Identify whether it was Nexus or an intermediary before changing roles. [Request path](../01-design.md)

**Terraform and Bicep.** Review a saved Terraform plan for replacements, state scope and unexpected deletions. Compare that with Bicep what-if in the intended resource group. Choose one owner for each resource. An old Git commit cannot restore cloud state. [Provisioning](../02-provision.md)

**Ansible.** Start with syntax and test inventory. Check mode only predicts supported tasks. Patch a canary, confirm service health and repeat the same play. An unexpected changed count on the second pass can indicate timestamps, unguarded commands or unstable templates. [Automation module](../../modules/15_ansible_configuration_management_and_automation/README.md)

**Containers.** A base image update requires rebuilding even when application code is unchanged. Compare the Dockerfile, lock file, new component list and resulting digest. Check readiness, queue age and failures before expanding rollout. [Worker Dockerfile](../../modules/08_containers_and_platform_engineering/aks-worker.dockerfile)

**DevSecOps.** A passing SonarQube gate can coexist with a vulnerable system package. Compare source findings from Fortify or Checkmarx with dependency analysis and the final image inventory. If a genuine secret appears in a commit, revoke it and involve incident responders. [Security pipeline](../../modules/11_enterprise_devsecops_and_security_gates/azure-pipelines-devsecops.yml)

**Emergency changes.** Record affected assets, business impact, temporary controls, risk owner, expiry and independent approval. During an active zero-day, assess whether the previous digest is also affected before proposing rollback. Close only after fresh evidence and customer validation. [Incident decision tree](../05-zero-day.md)

**Compliance and recovery.** Attach sanitized evidence to the approved change system, such as ServiceNow or SM9 where applicable. Track both recovery time and potential data loss. Reconcile queue, SQL and stored documents. Escalate regulatory classification to the designated risk function. [Recovery exercise](../04-operations.md)
