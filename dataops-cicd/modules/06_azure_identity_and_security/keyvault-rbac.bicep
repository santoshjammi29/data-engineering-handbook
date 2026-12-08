// Production Azure Key Vault with Azure RBAC, Purge Protection, Private Endpoint, and Diagnostics
// Target Scope: Resource Group

@description('Deployment environment name (dev, uat, prod)')
@allowed([
  'dev'
  'uat'
  'prod'
])
param environment string

@description('Azure region for Key Vault and Private Endpoint')
param location string = resourceGroup().location

@description('Object (Principal) ID of the User-Assigned Managed Identity requiring read access')
param uamiPrincipalId string

@description('Resource ID of the Private Endpoint subnet inside the spoke VNet')
param privateEndpointSubnetId string

@description('Resource ID of privatelink.vaultcore.azure.net Private DNS Zone')
param privateDnsZoneId string

@description('Resource ID of the central Log Analytics Workspace for AuditEvent diagnostics')
param logAnalyticsWorkspaceId string

@description('Unique suffix to ensure globally unique Key Vault name')
param nameSuffix string = uniqueString(resourceGroup().id)

var keyVaultName = 'kv-dataops-${environment}-${take(nameSuffix, 6)}'
// Built-in Azure RBAC role definition ID for "Key Vault Secrets User"
var keyVaultSecretsUserRoleId = subscriptionResourceId(
  'Microsoft.Authorization/roleDefinitions',
  '4633458b-17de-408a-b874-0445c86b69e6'
)

resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: keyVaultName
  location: location
  tags: {
    Environment: environment
    ManagedBy: 'AzureDevOps-Bicep'
    SecurityBaseline: 'ZeroTrust-PrivateLink'
  }
  properties: {
    tenantId: subscription().tenantId
    sku: {
      family: 'A'
      name: 'standard'
    }
    // Enforce Azure RBAC instead of legacy Vault Access Policies
    enableRbacAuthorization: true
    // Protect secrets against accidental or malicious permanent deletion
    enableSoftDelete: true
    softDeleteRetentionInDays: 90
    enablePurgeProtection: true
    // EnabledForTemplateDeployment allows ARM/Bicep parameter resolution securely
    enabledForTemplateDeployment: true
    // Zero-Trust Network Boundary: disable public internet access
    publicNetworkAccess: 'Disabled'
    networkAcls: {
      defaultAction: 'Deny'
      bypass: 'AzureServices'
    }
  }
}

// Least-privilege RBAC binding for CI/CD or runtime Managed Identity
resource kvSecretsUserAssignment 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(keyVault.id, uamiPrincipalId, keyVaultSecretsUserRoleId)
  scope: keyVault
  properties: {
    roleDefinitionId: keyVaultSecretsUserRoleId
    principalId: uamiPrincipalId
    principalType: 'ServicePrincipal'
  }
}

// Private Endpoint for VNet-isolated secret retrieval
resource kvPrivateEndpoint 'Microsoft.Network/privateEndpoints@2023-09-01' = {
  name: 'pe-${keyVaultName}'
  location: location
  properties: {
    subnet: {
      id: privateEndpointSubnetId
    }
    privateLinkServiceConnections: [
      {
        name: 'plsc-${keyVaultName}'
        properties: {
          privateLinkServiceId: keyVault.id
          groupIds: [
            'vault'
          ]
        }
      }
    ]
  }
}

resource kvPrivateDnsZoneGroup 'Microsoft.Network/privateEndpoints/privateDnsZoneGroups@2023-09-01' = {
  parent: kvPrivateEndpoint
  name: 'default'
  properties: {
    privateDnsZoneConfigs: [
      {
        name: 'vaultcore-privatelink'
        properties: {
          privateDnsZoneId: privateDnsZoneId
        }
      }
    ]
  }
}

// Stream all AuditEvent logs to central Log Analytics for SIEM alerting
resource kvDiagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'diag-${keyVaultName}'
  scope: keyVault
  properties: {
    workspaceId: logAnalyticsWorkspaceId
    logs: [
      {
        categoryGroup: 'audit'
        enabled: true
      }
      {
        categoryGroup: 'allLogs'
        enabled: true
      }
    ]
    metrics: [
      {
        category: 'AllMetrics'
        enabled: true
      }
    ]
  }
}

output keyVaultId string = keyVault.id
output keyVaultUri string = keyVault.properties.vaultUri
