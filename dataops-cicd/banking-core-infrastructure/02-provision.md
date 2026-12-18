# 02 · Provision the platform

[Guide](README.md) · Previous [Design](01-design.md) · Next [Delivery](03-release.md)

## Day 1 setup order

1. Select the approved landing zone, register the application ID and create DEV, TEST, ACC (acceptance) and PROD boundaries. Separate deployment identities, state and approvals.
2. Create spoke subnets, routes, network security groups and DNS links. Confirm the private deployment agent can reach required services.
3. Create managed identities, a secrets vault, log destinations and recovery policies. Scope permissions to each workload.
4. Provision SQL, Blob Storage and Service Bus. Connect the private endpoints and DNS zones. Test name resolution before restricting public access and verify the resulting configuration.
5. Deploy the API and worker to separate Kubernetes deployments. Give each its own service account and workload identity. Scale the API by demand and the worker by queue backlog.
6. Submit a synthetic request, verify the resulting document and confirm that a second test identity cannot retrieve it. Record the job ID and trace without customer data.

## Who gets a token?

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant D as Azure DevOps
    participant E as Entra ID
    participant R as Azure
    P->>D: Request identity token
    D-->>P: Signed OIDC token
    P->>E: Exchange via service connection
    E->>E: Validate federated trust
    E-->>P: Short-lived access token
    P->>R: Apply approved change
    R->>R: Check scoped role
    R-->>P: Result and operation ID
```

The pipeline identity manages infrastructure. The worker uses its own runtime identity to receive jobs and write documents. Azure resource management rights and data access are separate. A successful deployment proves little about the worker's ability to read SQL.

## Terraform exercise · Plan a subnet

This fragment expects an existing virtual network and configured AzureRM provider. Use an approved free range in a sandbox. The example address is illustrative.

```hcl
variable "network" {
  type = object({
    group = string
    name  = string
    cidr  = string
  })
}

resource "azurerm_subnet" "worker" {
  name                 = "snet-statements-worker"
  resource_group_name  = var.network.group
  virtual_network_name = var.network.name
  address_prefixes     = [var.network.cidr]
}
```

In an initialized training project, supply the network values through a reviewed variables file.

```bash
terraform fmt -check
terraform validate
terraform plan -var-file=dev.tfvars -out=review.tfplan
terraform show review.tfplan
```

**Review:** Expect one subnet addition in an otherwise unchanged environment. Stop if a shared network would be replaced. Protect state and plan files like secrets. Use a locked remote backend, commit the provider lock file and require fresh review if the approved plan becomes stale.

| Tool | Responsibility | Review before execution |
|---|---|---|
| Terraform | Manage resources using configuration and state | Plan, backend, scope and replacements |
| Bicep | Declare Azure resources through Resource Manager | Deployment scope and what-if output |
| Ansible | Configure self-managed hosts such as build agents | Inventory, approved package version and restart impact |

Assign a single owner per resource. Using Terraform and Bicep to independently manage the same subnet invites conflicting changes.

## Compare the same naming rule in Bicep

```bicep
@allowed(['dev', 'test', 'acc', 'prod'])
param environment string

output workerSubnetName string = 'snet-statements-worker-${environment}'
```

This fragment demonstrates parameter validation and outputs only. Align the naming rule with the chosen provisioning module before deployment.

## Troubleshooting drill

| Observation | First check |
|---|---|
| Name resolves publicly from agent only | Resolver forwarding and private zone links for that network |
| Correct private IP but timeout | Effective routes, NSGs, endpoint approval and service health |
| HTTPS works but Blob returns 403 | Actual caller, token audience, data role and service network policy |
| Terraform reports a lock | Identify the owning run before any recovery action |

**Continue with repository code:** [Terraform pipeline](../modules/05_terraform_azure_iac/azure-pipelines-terraform.yml) · [Ansible agent playbook](../modules/15_ansible_configuration_management_and_automation/playbooks/bootstrap_data_agent.yml) · [Identity](../modules/06_azure_identity_and_security/README.md)
