# Azure Bicep Reference Architecture

When an enterprise banking team standardizes on Azure-native IaC with zero state-file overhead, Bicep compiles directly to ARM templates with day-zero resource API support.

## Core Bicep Pattern (ADLS Gen2 + Key Vault)

```bicep
targetScope = 'resourceGroup'

param environment string = 'dev'
param location string = resourceGroup().location

resource adls 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'stbdeip${environment}'
  location: location
  sku: { name: environment == 'prod' ? 'Standard_ZRS' : 'Standard_LRS' }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false
    publicNetworkAccess: 'Disabled'
  }
}
```

## Validation Gate

```bash
az bicep build --file main.bicep
az deployment group what-if --resource-group rg-bdeip-dev --template-file main.bicep
```
