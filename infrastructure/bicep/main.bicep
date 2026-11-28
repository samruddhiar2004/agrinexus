targetScope = 'resourceGroup'

@description('Azure deployment region')
param location string = resourceGroup().location

@description('Unique naming prefix')
param prefix string = 'agrinexus'

@secure()
@description('PostgreSQL Administrator Password')
param dbPassword string

@secure()
@description('Azure Container Registry Password')
param acrPassword string

param acrLoginServer string
param acrUsername string
param backendImage string
param frontendImage string

var uniqueSuffix = uniqueString(resourceGroup().id)
var storageName = take('${prefix}st${uniqueSuffix}', 24)
var iotHubName = '${prefix}-hub-${uniqueSuffix}'
var pgServerName = '${prefix}-psql-${uniqueSuffix}'

// 1. Diagnostics & Monitoring
module monitoring './modules/monitoring.bicep' = {
  name: 'monitoringDeploy'
  params: {
    location: location
    logAnalyticsName: '${prefix}-law-${uniqueSuffix}'
    appInsightsName: '${prefix}-appi-${uniqueSuffix}'
  }
}

// 2. Blob Storage Archive
module storage './modules/storage.bicep' = {
  name: 'storageDeploy'
  params: {
    location: location
    storageAccountName: storageName
  }
}

// 3. Azure IoT Hub Gateway
module iotHub './modules/iotHub.bicep' = {
  name: 'iotHubDeploy'
  params: {
    location: location
    iotHubName: iotHubName
  }
}

// 4. PostgreSQL Managed Database
module database './modules/database.bicep' = {
  name: 'databaseDeploy'
  params: {
    location: location
    serverName: pgServerName
    adminLogin: 'agriadmin'
    adminPassword: dbPassword
  }
}

// 5. Container Apps Hosting
module containerApps './modules/containerApps.bicep' = {
  name: 'containerAppsDeploy'
  params: {
    location: location
    environmentName: '${prefix}-cae-${uniqueSuffix}'
    logAnalyticsWorkspaceId: monitoring.outputs.logAnalyticsId
    acrLoginServer: acrLoginServer
    acrUsername: acrUsername
    acrPassword: acrPassword
    backendImage: backendImage
    frontendImage: frontendImage
    databaseUrl: 'postgresql://${database.outputs.adminLogin}:${dbPassword}@${database.outputs.serverFullyQualifiedDomainName}:5432/${database.outputs.databaseName}?sslmode=require'
  }
}

output frontendUrl string = 'https://${containerApps.outputs.frontendUrl}'
output backendUrl string = 'https://${containerApps.outputs.backendUrl}'
output iotHubHostName string = iotHub.outputs.iotHubHostName
