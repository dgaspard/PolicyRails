# PolicyRail Terraform Configuration

Complete Infrastructure-as-Code setup for deploying PolicyRail to Azure with secure API key management.

## Overview

This Terraform configuration deploys PolicyRail to Azure using:
- **Azure Container Registry** - Stores Docker images
- **Azure Container Instances** - Runs the PolicyRail application
- **Azure Key Vault** - Securely stores API keys (OpenAI, Gemini, Claude)
- **Managed Identity** - Provides secure access to Key Vault

## Files

- `main.tf` - Primary infrastructure definitions
- `variables.tf` - Variable definitions for API keys
- `terraform.tfvars.example` - Example variables file (rename and edit)
- `.gitignore` - Prevents committing secrets

## Quick Start

### 1. Prerequisites

Install on your machine:
```bash
# Azure CLI
brew install azure-cli

# Terraform
brew install terraform

# Docker
# Download from https://www.docker.com/products/docker-desktop
```

### 2. Login to Azure

```bash
az login

# Set your subscription
az account set --subscription "9ce4c888-78e5-425a-85fa-5d083958588f"
```

### 3. Prepare Configuration

```bash
# Copy example variables
cp terraform.tfvars.example terraform.tfvars

# Edit with your API keys and preferences
nano terraform.tfvars
```

**Important variables:**
```hcl
subscription_id     = "9ce4c888-78e5-425a-85fa-5d083958588f"  # Your Azure subscription
resource_group_name = "PolicyGraphDev"                         # Your resource group
location            = "eastus"                                 # Azure region
environment         = "dev"                                    # env tag (dev/staging/prod)

# Your actual API keys:
openai_api_key = "sk-..."
gemini_api_key = "...AIzaSy..."
claude_api_key = "sk-ant-..."
```

### 4. Initialize Terraform

```bash
terraform init
terraform validate
terraform plan -out=tfplan
```

### 5. Deploy Infrastructure

```bash
terraform apply tfplan
```

### 6. Build & Push Container

```bash
cd ..
chmod +x scripts/deploy-to-azure.sh
./scripts/deploy-to-azure.sh policyraiacr policyrail latest
```

### 7. Access Your App

```bash
# Get the container URL
terraform output container_fqdn

# Visit in browser
http://<output-url>:8000
```

## Architecture

```
┌─ Azure Resource Group: PolicyGraphDev
│
├─ Container Registry (policyraiacr)
│  └─ Stores: policyrail:latest image
│
├─ Key Vault (policyrail-kv-dev)
│  ├─ openai-api-key
│  ├─ gemini-api-key
│  └─ claude-api-key
│
├─ Managed Identity (policyrail-identity)
│  └─ Permissions: Read secrets from Key Vault
│
└─ Container Instance (policyrail-container)
   ├─ Image: policyraily:latest
   ├─ CPU: 1.0
   ├─ Memory: 1.5GB
   ├─ Port: 8000
   └─ Identity: policyrail-identity (RBAC access to Key Vault)
```

## Variable Reference

### Core Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `subscription_id` | Azure subscription ID | - |
| `resource_group_name` | Resource group name | `PolicyGraphDev` |
| `location` | Azure region | `eastus` |
| `environment` | Environment tag | `dev` |
| `container_image_name` | Docker image name | `policyrail` |
| `container_image_tag` | Docker image tag | `latest` |

### API Key Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `openai_api_key` | OpenAI API key (sensitive) | `sk-proj-...` |
| `gemini_api_key` | Google Gemini API key (sensitive) | `AIzaSy...` |
| `claude_api_key` | Anthropic Claude API key (sensitive) | `sk-ant-...` |

## Output Values

After deployment, retrieve outputs:

```bash
# All outputs
terraform output

# Specific output
terraform output container_fqdn
terraform output container_registry_url
terraform output key_vault_name
```

**Available outputs:**
- `container_fqdn` - Full domain name to access the app
- `container_ip_address` - Public IP address
- `container_registry_url` - ACR URL for pushing images
- `key_vault_name` - Key Vault name for managing secrets
- `managed_identity_id` - Managed Identity ID

## Managing Resources

### Update API Keys

```bash
# Update OpenAI key
az keyvault secret set \
  --vault-name $(terraform output -raw key_vault_name) \
  --name openai-api-key \
  --value "your-new-key"
```

### Restart Container

```bash
az container restart \
  --resource-group PolicyGraphDev \
  --name policyrail-container
```

### View Container Logs

```bash
az container logs \
  --resource-group PolicyGraphDev \
  --name policyrail-container \
  --follow
```

### Scale Resources

Edit `main.tf` and update Container Instance:
```hcl
container {
  cpu    = "2.0"    # Increase from 1.0
  memory = "3.5"    # Increase from 1.5
}
```

Then apply changes:
```bash
terraform plan -out=tfplan
terraform apply tfplan
```

## Security Features

✅ **Implemented:**
- API keys encrypted at rest in Key Vault
- Managed Identity for keyless authentication
- RBAC for fine-grained access control
- No secrets in code or Dockerfile
- Container Registry with authentication
- Secrets as sensitive outputs (not shown in logs)

✅ **Recommended additions:**
- Network security group rules
- Virtual Network for isolation
- Azure Monitor for logging and alerts
- WAF (Web Application Firewall)
- DDoS protection

## Cost Breakdown

| Resource | Tier | Est. Cost |
|----------|------|-----------|
| Container Registry | Basic | $5-10/mo |
| Container Instance | 1 vCPU, 1.5GB | $15-30/mo |
| Key Vault | Standard | $0.6/mo |
| Storage (backup) | Optional | $1-5/mo |
| **Total** | | **$20-50/mo** |

## Troubleshooting

### Terraform errors

```bash
# Check syntax
terraform validate

# Debug with verbose output
TF_LOG=DEBUG terraform apply

# Show current state
terraform show
```

### Container won't start

```bash
# Check logs
az container logs \
  --resource-group PolicyGraphDev \
  --name policyrail-container

# Check container state
az container show \
  --resource-group PolicyGraphDev \
  --name policyrail-container \
  --query "containers[0].instanceView"
```

### Image not found in ACR

```bash
# List images in registry
az acr repository list \
  --name policyraiacr \
  --output table

# Check image tags
az acr repository show-tags \
  --name policyraiacr \
  --repository policyrail
```

### Key Vault access denied

```bash
# Check access policies
az keyvault show \
  --name policyrail-kv-dev \
  --query "properties.accessPolicies"
```

## Cleanup

Remove all Azure resources:

```bash
# Plan destruction
terraform plan -destroy -out=tfdestroy

# Apply destruction
terraform apply tfdestroy

# Or direct destroy
terraform destroy
```

## Next Steps

1. **Monitor** - Set up Azure Monitor and Application Insights
2. **Scale** - Use Virtual Machine Scale Sets for high availability
3. **Network** - Configure VNet for private networking
4. **CI/CD** - Automate deployments with GitHub Actions
5. **Backup** - Enable backup for data persistence

## Resources

- [Terraform Azure Provider Docs](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [Azure Container Instances Documentation](https://docs.microsoft.com/en-us/azure/container-instances/)
- [Azure Key Vault Documentation](https://docs.microsoft.com/en-us/azure/key-vault/)
- [Azure Resource Manager Templates](https://docs.microsoft.com/en-us/azure/azure-resource-manager/)

---

**Ready to deploy? Start with `terraform init`!** 🚀
