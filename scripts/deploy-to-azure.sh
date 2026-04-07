#!/bin/bash

# Script to build and push PolicyRail container to Azure Container Registry
# Usage: ./deploy.sh [acr_name] [image_name] [image_tag]

set -e

# Parameters
ACR_NAME=${1:-"policyraiacr"}
IMAGE_NAME=${2:-"policyrail"}
IMAGE_TAG=${3:-"latest"}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}PolicyRail Azure Deployment Script${NC}"
echo "=================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running${NC}"
    exit 1
fi

# Build the Docker image
echo -e "${YELLOW}Building Docker image...${NC}"
docker build -t ${IMAGE_NAME}:${IMAGE_TAG} .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Docker image built successfully${NC}"
else
    echo -e "${RED}✗ Failed to build Docker image${NC}"
    exit 1
fi

# Get Azure credentials
echo -e "${YELLOW}Logging in to Azure...${NC}"
az login

# Get container registry details
echo -e "${YELLOW}Getting Container Registry details...${NC}"
ACR_URL=$(az acr show --name ${ACR_NAME} --query loginServer -o tsv 2>/dev/null)

if [ -z "$ACR_URL" ]; then
    echo -e "${RED}Error: Could not find ACR '${ACR_NAME}'${NC}"
    exit 1
fi

ACR_USERNAME=$(az acr credential show --name ${ACR_NAME} --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name ${ACR_NAME} --query 'passwords[0].value' -o tsv)

# Login to ACR
echo -e "${YELLOW}Logging in to Azure Container Registry: ${ACR_URL}${NC}"
echo ${ACR_PASSWORD} | docker login --username ${ACR_USERNAME} --password-stdin ${ACR_URL}

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Successfully logged in to ACR${NC}"
else
    echo -e "${RED}✗ Failed to login to ACR${NC}"
    exit 1
fi

# Tag the image for ACR
echo -e "${YELLOW}Tagging image for ACR...${NC}"
docker tag ${IMAGE_NAME}:${IMAGE_TAG} ${ACR_URL}/${IMAGE_NAME}:${IMAGE_TAG}

# Push to ACR
echo -e "${YELLOW}Pushing image to Azure Container Registry...${NC}"
docker push ${ACR_URL}/${IMAGE_NAME}:${IMAGE_TAG}

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Successfully pushed image to ACR${NC}"
    echo -e "${GREEN}Image URL: ${ACR_URL}/${IMAGE_NAME}:${IMAGE_TAG}${NC}"
else
    echo -e "${RED}✗ Failed to push image to ACR${NC}"
    exit 1
fi

echo -e "${GREEN}=================================="
echo -e "Deployment complete! 🎉${NC}"
