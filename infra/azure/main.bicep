param location string = resourceGroup().location
param suffix string = uniqueString(resourceGroup().id)

var tags = {
  project: 'Agentic AIOps Observability Platform'
  product: 'RevenueSRE'
  purpose: 'incident-evidence-plane'
  website: 'a2zsoc.com'
}

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'revenuesre-law-${suffix}'
  location: location
  tags: tags
  properties: {
    retentionInDays: 30
    sku: {name: 'PerGB2018'}
  }
}

resource insights 'Microsoft.Insights/components@2020-02-02' = {
  name: 'revenuesre-ai-${suffix}'
  location: location
  kind: 'web'
  tags: tags
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logs.id
  }
}

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'revenuesre${suffix}'
  location: location
  tags: tags
  sku: {name: 'Standard_LRS'}
  kind: 'StorageV2'
  properties: {
    allowBlobPublicAccess: false
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
  }
}

resource incidents 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  name: '${storage.name}/default/incident-receipts'
  properties: {publicAccess: 'None'}
}

output workspaceName string = logs.name
output applicationInsightsName string = insights.name
output storageName string = storage.name
