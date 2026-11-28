@description('Location for Azure IoT Hub')
param location string

@description('Azure IoT Hub Name')
param iotHubName string

resource iotHub 'Microsoft.Devices/IotHubs@2023-06-30' = {
  name: iotHubName
  location: location
  sku: {
    name: 'F1' // Free tier for evaluation / student accounts, or S1 for standard production
    capacity: 1
  }
  properties: {
    minTlsVersion: '1.2'
    eventHubEndpoints: {
      events: {
        retentionTimeInDays: 1
        partitionCount: 2
      }
    }
  }
}

output iotHubId string = iotHub.id
output iotHubHostName string = iotHub.properties.hostName
