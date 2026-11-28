#!/usr/bin/env bash
# ==============================================================================
# AgriNexus — Azure Cloud Infrastructure Deployment Automation (Bash)
# ==============================================================================
set -euo pipefail

RESOURCE_GROUP="rg-agrinexus-prod"
LOCATION="eastus"
RANDOM_ID=$((1000 + RANDOM % 9000))
ACR_NAME="acragrinexus${RANDOM_ID}"
DB_PASSWORD="AgriSecurePass2026!"

echo "=========================================================="
echo "  AGRINEXUS AZURE CLOUD PROVISIONING PIPELINE"
echo "=========================================================="

echo "[1/6] Verifying Azure Authentication..."
az account show --output table

echo "[2/6] Creating Resource Group: ${RESOURCE_GROUP}..."
az group create --name "${RESOURCE_GROUP}" --location "${LOCATION}" --output table

echo "[3/6] Provisioning Azure Container Registry: ${ACR_NAME}..."
az acr create --resource-group "${RESOURCE_GROUP}" --name "${ACR_NAME}" --sku Basic --admin-enabled true --output table

ACR_LOGIN_SERVER=$(az acr show --name "${ACR_NAME}" --query loginServer --output tsv)
ACR_USERNAME=$(az acr credential show --name "${ACR_NAME}" --query username --output tsv)
ACR_PASSWORD=$(az acr credential show --name "${ACR_NAME}" --query 'passwords[0].value' --output tsv)

echo "[4/6] Building Backend & Frontend Images via ACR Remote Build..."
az acr build --registry "${ACR_NAME}" --image agrinexus-backend:latest ../backend
az acr build --registry "${ACR_NAME}" --image agrinexus-frontend:latest ../frontend

echo "[5/6] Deploying Main Bicep Infrastructure..."
az deployment group create \
  --resource-group "${RESOURCE_GROUP}" \
  --template-file ./bicep/main.bicep \
  --parameters \
    dbPassword="${DB_PASSWORD}" \
    acrPassword="${ACR_PASSWORD}" \
    acrLoginServer="${ACR_LOGIN_SERVER}" \
    acrUsername="${ACR_USERNAME}" \
    backendImage="${ACR_LOGIN_SERVER}/agrinexus-backend:latest" \
    frontendImage="${ACR_LOGIN_SERVER}/agrinexus-frontend:latest" \
  --output table

echo "=========================================================="
echo "  AGRINEXUS DEPLOYMENT SUCCEEDED"
echo "=========================================================="
