#!/bin/bash

# Azure Container Instance Deployment Script for Brag Document Bot
# 
# Prerequisites:
# - Azure CLI installed and configured (az login)
# - Docker installed locally
# - Azure Container Registry created (or use Docker Hub)
# - Azure credits available

set -e

# Configuration - UPDATE THESE VALUES
RESOURCE_GROUP="brag-doc-rg"
LOCATION="eastus"
ACR_NAME="bragdocacr"  # Must be globally unique, alphanumeric only
CONTAINER_NAME="brag-doc-bot"
ACI_NAME="brag-doc-bot-aci"
IMAGE_NAME="brag-doc-bot"
IMAGE_TAG="latest"

echo "🚀 Starting Azure deployment for Brag Document Bot..."

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo "❌ Azure CLI not found. Please install it first."
    echo "Visit: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
    exit 1
fi

# Check if logged in to Azure
echo "📋 Checking Azure login status..."
az account show &> /dev/null || {
    echo "❌ Not logged in to Azure. Please run 'az login' first."
    exit 1
}

echo "✅ Logged in to Azure"

# Create resource group
echo "📦 Creating resource group: $RESOURCE_GROUP..."
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create Azure Container Registry
echo "📦 Creating Azure Container Registry: $ACR_NAME..."
az acr create \
    --resource-group $RESOURCE_GROUP \
    --name $ACR_NAME \
    --sku Basic \
    --location $LOCATION

# Enable admin access to ACR
echo "🔑 Enabling admin access to ACR..."
az acr update --name $ACR_NAME --admin-enabled true

# Get ACR credentials
echo "🔑 Getting ACR credentials..."
ACR_USERNAME=$(az acr credential show --name $ACR_NAME --query "username" -o tsv)
ACR_PASSWORD=$(az acr credential show --name $ACR_NAME --query "passwords[0].value" -o tsv)
ACR_LOGIN_SERVER=$(az acr show --name $ACR_NAME --query "loginServer" -o tsv)

echo "✅ ACR Login Server: $ACR_LOGIN_SERVER"

# Build Docker image
echo "🐳 Building Docker image..."
docker build -t $IMAGE_NAME:$IMAGE_TAG .

# Tag image for ACR
echo "🏷️  Tagging image for ACR..."
docker tag $IMAGE_NAME:$IMAGE_TAG $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG

# Login to ACR
echo "🔐 Logging in to ACR..."
az acr login --name $ACR_NAME

# Push image to ACR
echo "⬆️  Pushing image to ACR..."
docker push $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG

echo "✅ Image pushed successfully"

# Create .env file check
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please create it from .env.example"
    exit 1
fi

# Load environment variables
source .env

# Deploy to Azure Container Instances
echo "🚀 Deploying to Azure Container Instances..."
az container create \
    --resource-group $RESOURCE_GROUP \
    --name $ACI_NAME \
    --image $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG \
    --registry-login-server $ACR_LOGIN_SERVER \
    --registry-username $ACR_USERNAME \
    --registry-password $ACR_PASSWORD \
    --cpu 1 \
    --memory 1 \
    --restart-policy Always \
    --environment-variables \
        DISCORD_TOKEN="$DISCORD_TOKEN" \
        DISCORD_USER_ID="$DISCORD_USER_ID" \
        GITHUB_TOKEN="$GITHUB_TOKEN" \
        GITHUB_REPO="$GITHUB_REPO" \
        GEMINI_API_KEY="$GEMINI_API_KEY" \
        TIMEZONE="$TIMEZONE" \
        DAILY_PROMPT_HOUR="$DAILY_PROMPT_HOUR" \
        DAILY_PROMPT_MINUTE="$DAILY_PROMPT_MINUTE"

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📊 To view logs:"
echo "   az container logs --resource-group $RESOURCE_GROUP --name $ACI_NAME --follow"
echo ""
echo "🔍 To check status:"
echo "   az container show --resource-group $RESOURCE_GROUP --name $ACI_NAME"
echo ""
echo "🗑️  To delete everything:"
echo "   az group delete --name $RESOURCE_GROUP --yes --no-wait"
echo ""
echo "💰 Estimated cost: ~\$10-15/month for 1 vCPU, 1GB memory"
echo ""
