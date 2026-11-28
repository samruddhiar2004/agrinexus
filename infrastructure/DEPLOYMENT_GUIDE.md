# AgriNexus — Azure Cloud Deployment Guide

This guide walks you through deploying AgriNexus to Microsoft Azure.

---

## 💰 1. Student / Evaluation Budget Optimization

AgriNexus is architected to operate comfortably within Azure free tier and student subscription credits ($100 budget):

| Resource | Recommended SKU | Estimated Monthly Cost |
| :--- | :--- | :--- |
| **Azure IoT Hub** | `F1` (Free Tier — 8,000 msgs/day) | **$0.00** |
| **Azure Container Apps** | Consumption Tier (First 180,000 vCPU-sec free) | **$0.00 – $5.00** |
| **PostgreSQL Flexible** | `Standard_B1ms` (Burstable, 1 vCPU, 2GB RAM, 32GB disk) | **~$12.00** |
| **Azure Container Registry** | `Basic` SKU | **~$5.00** |
| **Azure Blob Storage** | `Standard_LRS` (Hot Tier, first 5GB negligible) | **<$0.50** |
| **Application Insights** | First 5 GB ingestion free | **$0.00** |

*Tip: Stop the PostgreSQL server and delete the resource group when your presentation or grading is complete to preserve credits.*

---

## 🚀 2. Step-by-Step Deployment Procedure

### Prerequisites
1. [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli) installed.
2. An active Azure subscription.
3. Docker installed locally.

### Step 1: Login and Set Subscription
```bash
az login
az account list --output table
az account set --subscription "<YOUR_SUBSCRIPTION_NAME_OR_ID>"
```

### Step 2: Set Variables & Create Resource Group
Choose an Azure region close to you that supports Container Apps and PostgreSQL Flexible Server (e.g., `eastus`, `westeurope`, or `southeastasia`).

```bash
RESOURCE_GROUP="rg-agrinexus-prod"
LOCATION="eastus"
RANDOM_SUFFIX=$((1000 + RANDOM % 9000))
ACR_NAME="acragrinexus${RANDOM_SUFFIX}"

az group create --name $RESOURCE_GROUP --location $LOCATION
```

### Step 3: Create Container Registry & Build Images
Azure Container Registry can build the Docker images directly in the cloud (no local Docker daemon required):

```bash
# 1. Provision ACR
az acr create \
  --resource-group $RESOURCE_GROUP \
  --name $ACR_NAME \
  --sku Basic \
  --admin-enabled true

# 2. Remote Build Backend Image
az acr build \
  --registry $ACR_NAME \
  --image agrinexus-backend:latest \
  ./backend

# 3. Remote Build Frontend Image
az acr build \
  --registry $ACR_NAME \
  --image agrinexus-frontend:latest \
  ./frontend
```

### Step 4: Deploy Cloud Infrastructure via Bicep
```bash
ACR_LOGIN_SERVER=$(az acr show --name $ACR_NAME --query loginServer --output tsv)
ACR_USER=$(az acr credential show --name $ACR_NAME --query username --output tsv)
ACR_PASS=$(az acr credential show --name $ACR_NAME --query 'passwords[0].value' --output tsv)
DB_PASS="AgriSecurePass2026!"

az deployment group create \
  --resource-group $RESOURCE_GROUP \
  --template-file ./infrastructure/bicep/main.bicep \
  --parameters \
    dbPassword="${DB_PASS}" \
    acrPassword="${ACR_PASS}" \
    acrLoginServer="${ACR_LOGIN_SERVER}" \
    acrUsername="${ACR_USER}" \
    backendImage="${ACR_LOGIN_SERVER}/agrinexus-backend:latest" \
    frontendImage="${ACR_LOGIN_SERVER}/agrinexus-frontend:latest"
```

### Step 5: Verify Live Endpoints
The deployment outputs will provide your live HTTPS URLs:
- **Frontend Dashboard:** `https://agrinexus-frontend.<region>.azurecontainerapps.io`
- **FastAPI API & Docs:** `https://agrinexus-backend.<region>.azurecontainerapps.io/docs`
- **Health Check:** `https://agrinexus-backend.<region>.azurecontainerapps.io/health`

---

## 🧹 3. Resource Decommissioning & Cleanup
When you have completed testing or your evaluation demo, execute:
```bash
az group delete --name rg-agrinexus-prod --yes --no-wait
```
This halts all billing instantly.
