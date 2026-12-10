# 🚨 Production Runbook 08: Azure DevOps Agent Pool Failures & Self-Hosted Runner Triage

> **Incident Severity**: `SEV-1`  
> **Domain**: Build Infrastructure & Private VNet Networking  
> **Target Systems**: Azure DevOps Self-Hosted Agents (VMSS / AKS / Linux & Windows VMs), Managed DevOps Pools, Microsoft-Hosted Agents  
> **Objective**: Restore offline or starved Azure Pipelines agent pools, clear stuck jobs, resolve private VNet DNS/firewall blockages, and recover exhausted agent disk/memory.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert: Pipelines<br/>Queued Indefinitely or<br/>Agent Disconnected<br/>Mid-Job"] --> PoolType{"Agent Pool Type?"}

    PoolType -->|"Microsoft-Hosted Pool"| CheckLimits["Check Parallel Job Concurrency and<br/>Azure DevOps Service Status"]
    PoolType -->|"Self-Hosted VMSS<br/>/ AKS / Managed Pool"| CheckOnline{"Are Agents Online<br/>in Pool?"}

    CheckOnline -->|"All Offline"| CheckCompute["Check VMSS / AKS /<br/>Managed Pool Scaling,<br/>Quota, and Outbound<br/>HTTPS 443"]
    CheckOnline -->|"Online but Jobs Pending"| CheckDemands["Inspect Agent<br/>Capabilities vs Pipeline<br/>Demands (SqlPackage, az,<br/>terraform)"]
    CheckOnline -->|"Disconnected Mid-Job"| CheckDiskOOM["Check Agent Disk Space (_work) and<br/>Exit Code 137 OOM"]

    CheckCompute --> RestartOrScale["Scale Pool / Re-image VMSS / Fix NSG"]
    CheckDemands --> InstallTool["Bake Missing Tool into<br/>Packer Image or Use Tool<br/>Installer Task"]
    CheckDiskOOM --> CleanWork["Prune _work/_diag<br/>and Enable Auto-Clean"]
```

---

## 1. Incident Description

Enterprise Azure Data platforms deploy to private VNet-isolated resources (Private Endpoint SQL Server, Private Key Vault, Private ADLS Gen2, Private AKS) using **Self-Hosted Azure DevOps Agents** (typically Azure Virtual Machine Scale Sets, Managed DevOps Pools, or AKS ephemeral agent pods).

When an agent pool fails, every CI/CD pipeline across the organization stalls in `Queued` state or drops mid-deployment (`We stopped hearing from agent <name>`), halting both production releases and emergency hotfix rollbacks.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | All agents in the production private-VNet deployment pool are `Offline` or `Error`, blocking urgent production rollbacks/releases. | 15 minutes | PagerDuty + Platform Infra On-Call |
| **`SEV-2` (High)** | Pool capacity degraded (e.g., 1 of 6 agents healthy) causing > 20-minute queue wait times or intermittent `No space left on device` failures. | 30 minutes | `#devops-support` + Agent Pool Admin |
| **`SEV-3` (Medium)** | Non-prod / Dev agent pool missing a capability (`terraform`, `sqlpackage`, `pwsh`) for a single team's build. | 4 hours | Team MS Teams / Slack channel |

---

## 3. Symptoms

- Pipeline stays stuck at `Waiting for an available agent` for > 10 minutes.
- Error messages in agent console / pipeline UI:
  - `No agent found in pool private-prod-pool which satisfies the specified demands: Agent.OS -equals Linux, SqlPackage`
  - `We stopped hearing from agent vmss-agent-000012. Verify the agent machine is running and has not crashed.`
  - `System.IO.IOException: No space left on device` during checkout or Docker/DACPAC build.
  - `TF400898: An Internal Error Occurred` or `503` when agent cannot reach `dev.azure.com` / `*.vstoken.dev.azure.com`.

---

## 4. Immediate Containment

1. **Drain Unhealthy Agents**: Disable (`Enabled = false`) specific corrupted or disk-full agents in **Organization Settings -> Agent Pools** so the scheduler stops routing new jobs to them.
2. **Cancel Zombie Queued Runs**: Cancel duplicate stuck runs so healthy agents are not instantly saturated once restored.
3. **Failover to Secondary Pool (If Available)**: Temporarily point critical hotfix pipelines to a warm standby private-VNet agent pool or Managed DevOps Pool in the paired region.

---

## 5. Diagnostic Commands

### Azure CLI (Inspect VMSS / Managed DevOps Pool Health & Re-Image)
```bash
# 1. Inspect VMSS instance provisioning state and power state
az vmss list-instances \
  --resource-group "<AGENT_RG>" \
  --name "<AGENT_VMSS_NAME>" \
  --query "[].{InstanceId:instanceId, State:provisioningState, ComputerName:osProfile.computerName}" \
  -o table

# 2. Check Azure DevOps agent status via AzDO REST API
az rest --method get \
  --uri "https://dev.azure.com/<ORG_NAME>/_apis/distributedtask/pools/<POOL_ID>/agents?includeCapabilities=true&api-version=7.1" \
  --resource "499b84ac-1321-427f-aa17-267ca6975798" \
  --query "value[].{Id:id, Name:name, Status:status, Enabled:enabled, Version:version}" \
  -o table

# 3. Re-image a wedged VMSS agent instance cleanly
az vmss reimage \
  --resource-group "<AGENT_RG>" \
  --name "<AGENT_VMSS_NAME>" \
  --instance-ids "0"
```

### Bash (Inspect Self-Hosted Linux Agent Service, Disk, & Outbound Connectivity)
```bash
# 1. Check agent disk space (_work directory bloat)
df -h /azp/_work /var/lib/docker /tmp

# 2. Check systemd service status on VM-based agent
sudo systemctl status vsts.agent.* --no-pager

# 3. Verify outbound TLS 443 connectivity to Azure DevOps control plane endpoints
for host in dev.azure.com vstoken.dev.azure.com vssps.dev.azure.com download.agent.dev.azure.com; do
  curl -sI --connect-timeout 5 "https://${host}" | head -n 1
done

# 4. Inspect recent agent worker diagnostic logs
tail -n 100 /azp/agent/_diag/Agent_*.log
```

### PowerShell (Windows Agent Service & SqlPackage Capability Check)
```powershell
# Verify Windows self-hosted agent service and SqlPackage binary availability
Get-Service vstsagent* | Select-Object Name, Status, StartType
Get-Command sqlpackage -ErrorAction SilentlyContinue | Select-Object Name, Source, Version
Get-PSDrive C, D | Select-Object Name, @{n="FreeGB";e={[math]::Round($_.Free/1GB,2)}}
```

---

## 6. Logs and Telemetry to Inspect

- **Agent Diagnostic Logs**: `/azp/agent/_diag/Agent_*.log` and `Worker_*.log` on Linux (`C:\agent\_diag\` on Windows) for HTTP 401/403 proxy rejections, certificate trust failures, or `OutOfMemoryException`.
- **Azure Firewall / NSG Flow Logs (Log Analytics KQL)**:
  ```kusto
  AZFWNetworkRule
  | where TimeGenerated > ago(1h)
  | where SourceIp startswith "<AGENT_SUBNET_PREFIX>"
  | where Action == "Deny"
  | project TimeGenerated, SourceIp, DestinationIp, DestinationPort, Policy
  ```
- **Azure DevOps Pool Job Requests History**: `Organization Settings -> Agent Pools -> <Pool> -> Jobs` to see wait durations, assigned agent, and cancellation reasons.

---

## 7. Root Cause Possibilities

1. **Outbound Proxy / Firewall Blocked AzDO Endpoints**: Egress firewall update blocked `*.dev.azure.com`, `*.vstoken.dev.azure.com`, or `vstsagentpackage.azureedge.net` (needed during agent auto-update).
2. **`_work` Workspace or Docker Cache Exhausted Disk**: Stateful VM agents accumulated build artifacts and Docker layers until `/` hit 100% capacity.
3. **VMSS Extension / Auto-Upgrade Failure**: Azure Pipelines attempted an automatic agent binary upgrade behind an authenticating proxy, leaving the agent service stopped.
4. **Private Subnet IP Exhaustion / VM Quota**: Managed DevOps Pool or VMSS failed to scale out because the delegated subnet ran out of IPs or the subscription hit regional vCPU quota.

---

## 8. Recovery Steps

### Step 1: Clear Exhausted Disk on Stateful VM Agent
```bash
# Prune stale agent build directories older than 3 days and unused Docker artifacts
find /azp/_work -maxdepth 1 -type d -mtime +3 -exec rm -rf {} +
docker system prune -af --volumes

# Restart agent service cleanly
sudo ./svc.sh restart
```

### Step 2: Fix Missing Capabilities (`SqlPackage`, `Terraform`, `PowerShell`)
Use pipeline tool installers or bake tools into your golden Packer image rather than manual VM SSH installs:
```yaml
steps:
  - task: TerraformInstaller@1
    inputs:
      terraformVersion: '1.9.5'
  - bash: |
      dotnet tool install -g microsoft.sqlpackage --version 162.4.92
      echo "##vso[task.prependpath]$HOME/.dotnet/tools"
    displayName: 'Ensure SqlPackage CLI in PATH'
```

### Step 3: Recover VMSS / Managed DevOps Pool Capacity
1. Re-image unhealthy VMSS instances (`az vmss reimage`) or scale out `az vmss scale --new-capacity 4`.
2. Ensure the Azure Firewall / NSG permits outbound TCP `443` to the official Azure DevOps IP ranges / `AzureDevOps` service tag and Microsoft Entra endpoints (`login.microsoftonline.com`).

---

## 9. Validation Steps

- [ ] Target agent pool shows expected online/idle agents in `Organization Settings -> Agent Pools`.
- [ ] Trigger a canary pipeline (`echo "agent-health-ok"` + `az account show` + `sqlpackage /version`) on the pool and confirm it starts within 30 seconds and completes cleanly.
- [ ] Agent disk usage is `< 60%` and memory utilization is `< 70%`.

---

## 10. Prevention Measures

- **Use Ephemeral Stateless Agents**: Prefer **Azure Managed DevOps Pools** or stateless VMSS / AKS pods that recycle after every job (`workspace: clean: all`) so disk bloat and cross-job state leakage cannot occur.
- **Golden Packer Image Pipeline**: Build agent VM images weekly via CI with pinned `az`, `terraform`, `sqlpackage`, `pwsh`, `kubectl`, and `helm` binaries.
- **Monitor Pool Queue Depth**: Alert in Azure Monitor / AzDO metrics when `QueuedJobs > 5` or `OnlineAgents < 2` for 5 minutes.

---

## 11. Escalation Criteria

- Escalate to **Azure Network & Core Infra Lead (`SEV-1`)** if:
  - Outbound `443` traffic from the agent subnet is blocked by hub Azure Firewall or ExpressRoute/NVA policy.
  - Subscription vCPU quota or subnet IP exhaustion blocks pool scale-out.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Azure DevOps Agent Pool Failure
- **Incident ID**: INC-YYYY-XXXX
- **Agent Pool**: `<pool_name>`
- **Impact**: `XX pipelines queued for YY minutes`
- **Root Cause**: [Disk exhaustion / Firewall block / Agent auto-update failure / Missing demand]
- **Action Items**:
  1. [ ] Enable stateless agent recycling / Managed DevOps Pool.
  2. [ ] Add disk & queue-depth alerting on agent pool.
  3. [ ] Pin required CLI binaries in golden Packer image.
```
