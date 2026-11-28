# ==============================================================================
# AgriNexus — Azure Cloud Infrastructure Deployment Automation (PowerShell)
# ==============================================================================

param (
    [string]$ResourceGroupName = "rg-agrinexus-prod",
    [string]$Location = "eastus",
    [string]$AcrName = "acragrinexus$((Get-Random -Minimum 1000 -Maximum 9999))",
    [string]$DbPassword = "AgriSecurePass2026!"
)

Write-Host "==========================================================" -ForegroundColor Green
Write-Host "  AGRINEXUS AZURE CLOUD PROVISIONING & DEPLOYMENT PIPELINE" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Green

# 1. Check Azure CLI login
Write-Host "`n[Step 1/7] Verifying Azure Authentication..." -ForegroundColor Cyan
$account = az account show --output json | ConvertFrom-Json
if (-not $account) {
    Write-Host "Please login to Azure first: az login" -ForegroundColor Red
    exit 1
}
Write-Host "Authenticated as: $($account.user.name)" -ForegroundColor Green
Write-Host "Subscription: $($account.name) ($($account.id))" -ForegroundColor Green

# 2. Create Resource Group
Write-Host "`n[Step 2/7] Creating Resource Group: $ResourceGroupName in $Location..." -ForegroundColor Cyan
az group create --name $ResourceGroupName --location $Location --output table

# 3. Create Azure Container Registry (Basic SKU)
Write-Host "`n[Step 3/7] Provisioning Azure Container Registry: $AcrName..." -ForegroundColor Cyan
az acr create --resource-group $ResourceGroupName --name $AcrName --sku Basic --admin-enabled true --output table

$acrLoginServer = az acr show --name $AcrName --query loginServer --output tsv
$acrCredentials = az acr credential show --name $AcrName --output json | ConvertFrom-Json
$acrUsername = $acrCredentials.username
$acrPassword = $acrCredentials.passwords[0].value

# 4. Build and Push Container Images
Write-Host "`n[Step 4/7] Building and Pushing Docker Images to ACR..." -ForegroundColor Cyan
Write-Host "Building Backend Image..."
az acr build --registry $AcrName --image agrinexus-backend:latest ../backend

Write-Host "Building Frontend Image..."
az acr build --registry $AcrName --image agrinexus-frontend:latest ../frontend

# 5. Deploy Infrastructure via Bicep
Write-Host "`n[Step 5/7] Deploying Infrastructure as Code (Bicep)..." -ForegroundColor Cyan
$deployResult = az deployment group create `
    --resource-group $ResourceGroupName `
    --template-file ./bicep/main.bicep `
    --parameters `
        dbPassword=$DbPassword `
        acrPassword=$acrPassword `
        acrLoginServer=$acrLoginServer `
        acrUsername=$acrUsername `
        backendImage="$acrLoginServer/agrinexus-backend:latest" `
        frontendImage="$acrLoginServer/agrinexus-frontend:latest" `
    --output json | ConvertFrom-Json

$frontendUrl = $deployResult.properties.outputs.frontendUrl.value
$backendUrl = $deployResult.properties.outputs.backendUrl.value
$iotHubHost = $deployResult.properties.outputs.iotHubHostName.value

# 6. Verification
Write-Host "`n==========================================================" -ForegroundColor Green
Write-Host "  AGRINEXUS LIVE CLOUD DEPLOYMENT COMPLETE!" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Green
Write-Host "Frontend Dashboard URL : $frontendUrl" -ForegroundColor Yellow
Write-Host "FastAPI Backend API   : $backendUrl" -ForegroundColor Yellow
Write-Host "API Interactive Docs  : $backendUrl/docs" -ForegroundColor Yellow
Write-Host "Health Check Endpoint : $backendUrl/health" -ForegroundColor Yellow
Write-Host "Azure IoT Hub Gateway : $iotHubHost" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Green
