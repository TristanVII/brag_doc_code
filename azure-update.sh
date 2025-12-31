#!/bin/bash

# Quick update script for redeploying after code changes
# This updates the existing container without recreating everything

set -e

# Configuration - should match azure-deploy.sh
RESOURCE_GROUP="brag-doc-rg"
ACR_NAME="bragdocacr"
ACI_NAME="brag-doc-bot-aci"
IMAGE_NAME="brag-doc-bot"
IMAGE_TAG="latest"

echo "🔄 Updating Brag Document Bot..."

# Get ACR login server
ACR_LOGIN_SERVER=$(az acr show --name $ACR_NAME --query "loginServer" -o tsv)

# Build new image
echo "🐳 Building updated Docker image..."
docker build -t $IMAGE_NAME:$IMAGE_TAG .

# Tag for ACR
docker tag $IMAGE_NAME:$IMAGE_TAG $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG

# Login and push
echo "⬆️  Pushing to ACR..."
az acr login --name $ACR_NAME
docker push $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG

# Delete existing container
echo "🗑️  Removing old container..."
az container delete \
    --resource-group $RESOURCE_GROUP \
    --name $ACI_NAME \
    --yes

# Load environment variables
source .env

# Recreate container with new image
echo "🚀 Creating updated container..."
az container create \
    --resource-group $RESOURCE_GROUP \
    --name $ACI_NAME \
    --image $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG \
    --registry-login-server $ACR_LOGIN_SERVER \
    --registry-username $(az acr credential show --name $ACR_NAME --query "username" -o tsv) \
    --registry-password $(az acr credential show --name $ACR_NAME --query "passwords[0].value" -o tsv) \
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

echo "✅ Update complete!"
echo "📊 View logs: az container logs --resource-group $RESOURCE_GROUP --name $ACI_NAME --follow"
