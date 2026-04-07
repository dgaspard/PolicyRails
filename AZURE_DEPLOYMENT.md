# PolicyRail Azure Deployment Guide

This guide walks you through deploying PolicyRail to Microsoft Azure using Terraform and Azure Container Instances.

## Prerequisites

1. **Azure Account** - With active subscription
2. **Azure CLI** - Already installed on your machine
3. **Terraform** - Version 1.0 or later
4. **Docker** - For building container images
5. **API Keys** - OpenAI, Gemini, and Claude API keys (optional, depending on which you use)

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                     Azure Resources                     │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────────┐  ┌──────────────────┐            │
│  │  Container       │  │  Key Vault       │            │
│  │  Registry (ACR)  │  │                  │            │
│  │  - Store images  │  │ - OpenAI Key     │            │
│  └────────┬─────────┘  │ - Gemini Key     │            │
│           │            │ - Claude Key     │            │
│           │            └────────┬─────────┘            │
│           │                     │                       │
│           └──────────┬──────────┘                       │
│                      │                                  │
│            ┌─────────▼─────────┐                       │
│            │ Container Instance│                       │
│            │ - PolicyRail App  │◄──Public IP/DNS       │
│            │ - Port 8000       │                       │
│            └───────────────────┘                       │
│                                                          │
│  Managed Identity (secure access to Key Vault)         │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## Step 1: Prepare API Keys

Get your API keys from:
- **OpenAI**: https://platform.openai.com/api-keys
- **Google Gemini**: https://ai.google.dev/
- **Claude (Anthropic)**: https://console.anthropic.com/

## Step 2: Prepare Terraform Variables

```bash
cd terraform

# Copy the example file
cp terraform.tfvars.example terraform.tfvars

# Edit terraform.tfvars with your values
vi terraform.tfvars
```

**terraform.tfvars content:**
```hcl
subscription_id     = "9ce4c888-78e5-425a-85fa-5d083958588f"
resource_group_name = "PolicyGraphDev"
location            = "eastus"
environment         = "dev"

# Your API Keys (keep security.tf in .gitignore!)
openai_api_key = "sk-your-openai-key"
gemini_api_key = "your-gemini-key"
claude_api_key = "your-claude-key"
```

⚠️ **IMPORTANT**: Never commit `terraform.tfvars` to version control - it contains secrets!

## Step 3: Initialize and Plan Terraform

```bash
cd terraform

# Initialize Terraform
terraform init

# Validate configuration
terraform validate

# Plan deployment (review changes before applying)
terraform plan -out=tfplan
```

## Step 4: Build and Push Docker Image

```bash
cd /path/to/PolicyRail

# Make script executable
chmod +x scripts/deploy-to-azure.sh

# Build and push image
./scripts/deploy-to-azure.sh policyraiacr policyrail latest
```

This script will:
1. Build the Docker image
2. Login to Azure
3. Authenticate with your Container Registry
4. Push the image to ACR

## Step 5: Deploy Infrastructure

```bash
cd terraform

# Apply the Terraform plan
terraform apply tfplan

# Or directly:
terraform apply -auto-approve
```

Terraform will create:
- ✅ Azure Container Registry (ACR)
- ✅ Azure Key Vault (for API keys)
- ✅ Managed Identity (for secure access)
- ✅ Azure Container Instance (runs PolicyRail)

## Step 6: Verify Deployment

```bash
# Get container details
cd terraform
terraform output

# Test the API
CONTAINER_URL=$(terraform output -raw container_fqdn)
curl http://${CONTAINER_URL}:8000/docs
```

You should see the FastAPI Swagger UI!

## Step 7: Use the Application

Once deployed, access PolicyRail at:
```
http://<your-container-url>:8000
```

The application will:
- Use OpenAI, Gemini, or Claude APIs when extracting guardrails from PDFs
- Retrieve API keys securely from Azure Key Vault
- Persist data in SQLite (stored in container)

## Managing API Keys

### Add/Update Keys in Key Vault

```bash
# Update OpenAI key
az keyvault secret set \
  --vault-name policyrail-kv-dev \
  --name openai-api-key \
  --value "your-new-key"

# Update Gemini key
az keyvault secret set \
  --vault-name policyrail-kv-dev \
  --name gemini-api-key \
  --value "your-new-key"

# Update Claude key
az keyvault secret set \
  --vault-name policyrail-kv-dev \
  --name claude-api-key \
  --value "your-new-key"
```

### Retrieve Keys from Key Vault

```bash
az keyvault secret show \
  --vault-name policyrail-kv-dev \
  --name openai-api-key \
  --query value -o tsv
```

## Updating the Application

When you update the code:

1. **Rebuild and push Docker image**
   ```bash
   ./scripts/deploy-to-azure.sh policyraiacr policyrail latest
   ```

2. **Update Container Instance** (restart to pull new image)
   ```bash
   cd terraform
   terraform apply -auto-approve
   ```

Or manually restart the container:
```bash
az container restart \
  --resource-group PolicyGraphDev \
  --name policyrail-container
```

## Cost Estimates

- **Azure Container Registry**: ~$5-10/month (Basic tier)
- **Azure Container Instance**: ~$15-30/month (1 vCPU, 1.5GB RAM, always running)
- **Azure Key Vault**: ~$0.6/month (minimal cost)

**Total**: ~$20-40/month for this setup

## Troubleshooting

### Container won't start
```bash
# Check logs
az container logs \
  --resource-group PolicyGraphDev \
  --name policyrail-container
```

### Can't access Key Vault
```bash
# Verify Managed Identity has access
az keyvault show-deleted \
  --vault-name policyrail-kv-dev
```

### API key not working
```bash
# Verify secret exists
az keyvault secret list \
  --vault-name policyrail-kv-dev \
  --query "[].name" -o jsonc
```

## Security Best Practices

✅ **Implemented in this setup:**
- API keys stored in Azure Key Vault (encrypted at rest)
- Managed Identity for secure key retrieval
- Role-based access control (RBAC)
- No secrets in code or environment variables
- Container Registry with authentication

✅ **Additional recommendations:**
- Enable Key Vault purge protection
- Set up Azure Monitor for logging
- Use VNet for private networking
- Implement WAF (Web Application Firewall)
- Enable audit logging for Key Vault access

## Cleanup

To remove all Azure resources:

```bash
cd terraform
terraform destroy
```

Or manually:
```bash
az group delete --name PolicyGraphDev --yes
```

## Support

For issues:
1. Check Terraform output: `terraform show`
2. Review Azure logs: `az container logs --resource-group PolicyGraphDev --name policyrail-container`
3. Verify Key Vault permissions: `az keyvault secret list --vault-name policyrail-kv-dev`

---

**Happy deploying! 🚀**
