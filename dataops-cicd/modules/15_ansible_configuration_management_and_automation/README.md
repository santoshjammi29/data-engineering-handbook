# Module 15 (Module O): Ansible Configuration Management, Hardening & Data Platform Automation

> **Mastery Level**: `L2`–`L4` Practitioner to Platform Architect | **Domain**: Ansible, Packer, Terraform vs. Ansible Boundary, Azure Dynamic Inventory, Ansible Vault / HashiCorp Vault / Azure Key Vault, `ansible-lint`, AAP/AWX Governance & Self-Hosted Agent Hardening  
> **Primary Track**: Agentless Configuration Management & Day-2 Operations for Data Platforms | **Safety Policy**: All reference pipelines default `enableLiveAnsible: false` and emit `Skipped` (never a false green pass) when live inventory access is disabled.

![Ansible Data Platform Automation & Hardening Architecture](../../../assets/whiteboards/ansible_data_platform_automation_architecture.webp)

---

## 1. The Provisioning vs. Configuration Boundary

In mature enterprise data platforms, **Terraform, Packer, and Ansible are complementary—not competitors**:

```mermaid
flowchart TB
    Git["GitOps Repo<br/>(Terraform + Packer +<br/>Ansible Roles)"] --> TF["Terraform / OpenTofu<br/>(Provision VNet,<br/>Subnets, VMs, Key Vault,<br/>AKS)"]
    Git --> Packer["Packer + Ansible<br/>Provisioner<br/>(Bake Immutable Golden<br/>VM Image)"]
    Packer --> Gallery["Azure Compute Gallery<br/>(Versioned Signed Image)"]
    Gallery --> TF
    TF --> DynInv["Azure Dynamic Inventory<br/>(azure.azcollection.azure_rm)"]
    DynInv --> Ansible["Ansible / AAP (AWX)<br/>(Idempotent Hardening,<br/>Patching & Day-2 Ops)"]
    Vault["Azure Key Vault /<br/>HashiCorp Vault<br/>(Dynamic Runtime<br/>Secrets)"] -.->|"OIDC / MSI Lookup"| Ansible
    Ansible --> Agents["Private CI/CD Runners<br/>(ADO / GitLab / GitHub)"]
    Ansible --> SHIR["ADF SHIR & Power BI<br/>Gateway Nodes"]
    Ansible --> DataNodes["Hardened Linux / SQL<br/>Utility & Jumpbox Nodes"]
```

---

## 2. Tool Comparison Matrix (IaC vs. Configuration Management vs. GitOps)

| Dimension | Ansible (+ AAP/AWX) | Terraform / OpenTofu | HashiCorp Packer | Helm / Argo CD | Chef / Puppet |
|---|---|---|---|---|---|
| **Primary Role** | **Configuration management, OS hardening & Day-2 orchestration** | **Cloud infrastructure provisioning** (VNets, DBs, VMs, IAM) | **Immutable golden image baking** (VM images, AMI/SIG) | **Kubernetes app packaging & GitOps reconciliation** | Agent-based continuous state enforcement |
| **Architecture** | **Agentless** (SSH for Linux, WinRM/SSH for Windows; Python on target) | API-driven against cloud providers + remote state file | Temporary build VM -> provisioner (Ansible) -> image snapshot | In-cluster controller pulling Git desired state | Persistent daemon/agent on every managed host |
| **State Management** | Stateless (evaluates live target state via idempotent modules) | Explicit remote state (`terraform.tfstate` + locking) | Artifact-versioned images in Azure Compute Gallery | Live cluster etcd vs. Git commit SHA | Central server catalog + node reporting |
| **Best Data Platform Fit** | Bootstrapping private CI/CD runners, CIS hardening, patching SHIR/Gateways, DB/OS maintenance | Provisioning Azure Data Factory, Databricks, SQL, Storage, Private Endpoints | Pre-baking hardened runner/SHIR images with pinned CLIs | Deploying Airflow, Spark Operator, Trivy/OPA admission controllers on AKS | Large legacy VM fleets requiring continuous pull enforcement |
| **Dry-Run & Drift Detection** | `ansible-playbook --check --diff` | `terraform plan` | `packer validate` | `argocd app diff` | `puppet agent --noop` |

---

## 3. Core Ansible Architecture & Enterprise Best Practices

### 3.1 Idempotency & Role Structure
- **Idempotency**: Running a playbook once or 100 times produces the exact same end state (`changed=0` on repeat runs). Always prefer declarative modules (`ansible.builtin.apt`, `ansible.builtin.template`, `ansible.builtin.systemd_service`) over raw `shell`/`command` tasks. When `command` is unavoidable, guard it with `creates:`, `removes:`, or `changed_when:`.
- **Standard Role Layout**: Separate reusable logic into `roles/<role_name>/{tasks,handlers,templates,defaults,vars,meta}/main.yml`, keep environment differences in `group_vars/` and `host_vars/`, and use **Handlers** (`notify: Restart docker`) so services restart only when config files actually change.

### 3.2 Azure Dynamic Inventory (`azure.azcollection.azure_rm`)
Never hardcode static IP addresses for cloud VMs. Use the Azure Resource Manager dynamic inventory plugin ([`inventory/prod_azure_rm.yml`](./inventory/prod_azure_rm.yml)) to discover hosts dynamically by **Azure Tags** (`role: data_agent`, `environment: prod`), grouping them automatically (`tag_role_data_agent`) and connecting over private IPs inside the VNet.

### 3.3 Secrets Management (Zero Plaintext in Git)

| Pattern | How It Works | When to Use |
|---|---|---|
| **Azure Key Vault Lookup (`azure.azcollection.azure_rm_keyvaultsecret_info`)** | Control node authenticates via Entra Managed Identity / WIF and fetches secrets at runtime with `no_log: true` | **Preferred for Azure Data Platforms** — zero encrypted secret files in Git, automatic Key Vault rotation |
| **HashiCorp Vault Lookup (`community.hashi_vault.vault_kv2_get` / dynamic DB creds)** | Authenticates via OIDC/AppRole and requests short-lived dynamic credentials | **Preferred for multi-cloud & regulated EU/global enterprises** standardizing on Vault |
| **Ansible Vault (`ansible-vault encrypt_string`)** | AES-256 symmetric encryption for small variable files committed to Git | Acceptable for non-rotatable bootstrap metadata when Vault/KV is unavailable; **never commit the vault password file** |

### 3.4 Governance at Scale: Ansible Automation Platform (AAP) / AWX
Running `ansible-playbook` from an engineer's laptop violates enterprise auditability. Production teams run Ansible through:
1. **CI/CD Pipelines** ([`azure-pipelines-ansible.yml`](./azure-pipelines-ansible.yml)) for GitOps-driven linting (`yamllint`, `ansible-lint`), dry-run drift checks (`--check --diff`), and approval-gated execution.
2. **Ansible Automation Platform (AAP) / AWX** for RBAC-scoped Job Templates, Execution Environments (immutable container images bundling pinned Ansible collections), credential isolation (operators run playbooks without seeing SSH keys/Vault tokens), and centralized audit trails exported to SIEM/Log Analytics.

---

## 4. Hands-On Reference Templates in This Module

1. **[`ansible.cfg`](./ansible.cfg)** — Hardened Ansible configuration (SSH pipelining, host key verification, YAML stdout callback, retry files disabled).
2. **[`inventory/prod_azure_rm.yml`](./inventory/prod_azure_rm.yml)** — Azure dynamic inventory grouping private data-platform VMs by `environment` and `role` tags.
3. **[`group_vars/data_agents.yml`](./group_vars/data_agents.yml)** — Non-secret pinned toolchain versions and CIS hardening parameters (with Key Vault secret reference names, zero raw credentials).
4. **[`playbooks/bootstrap_data_agent.yml`](./playbooks/bootstrap_data_agent.yml)** — Idempotent playbook hardening Ubuntu 24.04 private build agents, configuring SSH/firewall baselines, installing Docker + Trivy + Gitleaks + Azure CLI, and registering `node_exporter` via handlers.
5. **[`azure-pipelines-ansible.yml`](./azure-pipelines-ansible.yml)** — Two-stage Azure DevOps pipeline (`Lint_And_Check_Mode` -> `Apply_Configuration`) with `enableLiveAnsible: false` safe dry-run gating.

---

## 5. Interview & Architecture Talking Points (Staff / Principal Bar)

1. **Where do you draw the line between Terraform and Ansible?** Terraform owns **cloud control-plane resources** (VNets, Private Endpoints, VMSS, Key Vault, Databricks workspaces) with remote state locking. Ansible owns **OS-level configuration, CIS hardening, package baselines, and Day-2 orchestration** (patching, SHIR/agent bootstrapping, certificate rotation). For immutable fleets, run **Ansible inside Packer** to bake versioned golden images, then let Terraform roll out the new image version.
2. **How do you guarantee Ansible playbooks are safe to run in `PROD`?** Enforce `yamllint` + `ansible-lint` + Molecule tests in PR CI, run `ansible-playbook --check --diff` to preview exact changes before approval, use `serial: 1` (or `serial: "25%"`) with `max_fail_percentage: 0` for rolling updates so a bad change halts after the first canary host, and always set `no_log: true` on any task handling secrets.
3. **Why is Ansible agentless, and when is that a trade-off?** Ansible pushes Python modules over SSH/WinRM with zero persistent daemon to patch or secure—ideal for regulated environments and heterogeneous fleets. The trade-off vs. pull-based agents (Puppet/Chef) is slower fan-out at 10,000+ nodes unless you tune `forks`, enable SSH `pipelining = True`, or use AAP Execution Nodes / `ansible-pull`.
4. **How do you manage secrets in Ansible without storing them in Git?** Never rely on static `ansible-vault` files for cloud credentials. Authenticate the control node (or AAP Execution Environment) via **Entra Managed Identity / OIDC** to **Azure Key Vault** or **HashiCorp Vault** at runtime, mark tasks `no_log: true`, and pair with Gitleaks pre-commit hooks to catch accidental plaintext commits.

---

## 6. Official Documentation References (Verified 2026-12-08)

- [Ansible Documentation: User Guide & Playbook Best Practices](https://docs.ansible.com/ansible/latest/)
- [Ansible Lint Official Rules & Profiles](https://ansible.readthedocs.io/projects/lint/)
- [Azure Collection (`azure.azcollection`) Dynamic Inventory Plugin](https://docs.ansible.com/ansible/latest/collections/azure/azcollection/azure_rm_inventory.html)
- [HashiCorp Packer Ansible Provisioner](https://developer.hashicorp.com/packer/integrations/hashicorp/ansible)
- [HashiCorp Vault Ansible Collection (`community.hashi_vault`)](https://docs.ansible.com/ansible/latest/collections/community/hashi_vault/index.html)
