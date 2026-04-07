terraform {
  required_version = ">= 1.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = true
    }
  }
}

# Data source for current Azure client configuration
data "azurerm_client_config" "current" {}

# Variables
variable "subscription_id" {
  description = "Azure subscription ID"
  default     = "9ce4c888-78e5-425a-85fa-5d083958588f"
}

variable "resource_group_name" {
  description = "Name of the resource group"
  default     = "PolicyGraphDev"
}

variable "location" {
  description = "Azure region"
  default     = "eastus"
}

variable "environment" {
  description = "Environment name"
  default     = "dev"
}

variable "container_image_name" {
  description = "Container image name in ACR"
  default     = "policyrail"
}

variable "container_image_tag" {
  description = "Container image tag"
  default     = "latest"
}

# Get existing resource group
data "azurerm_resource_group" "main" {
  name = var.resource_group_name
}

# Container Registry for storing Docker images
resource "azurerm_container_registry" "main" {
  name                = "policyraiacr${var.environment}"
  resource_group_name = data.azurerm_resource_group.main.name
  location            = data.azurerm_resource_group.main.location
  sku                 = "Basic"
  admin_enabled       = true
}

# Key Vault for storing API keys
resource "azurerm_key_vault" "main" {
  name                        = "policyrail-kv-${var.environment}"
  location                    = data.azurerm_resource_group.main.location
  resource_group_name         = data.azurerm_resource_group.main.name
  enabled_for_disk_encryption = true
  tenant_id                   = data.azurerm_client_config.current.tenant_id
  sku_name                    = "standard"
  purge_protection_enabled    = false

  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = data.azurerm_client_config.current.object_id

    secret_permissions = [
      "Backup",
      "Delete",
      "Get",
      "List",
      "Purge",
      "Recover",
      "Restore",
      "Set",
    ]

    key_permissions = [
      "Backup",
      "Create",
      "Decrypt",
      "Delete",
      "Encrypt",
      "Get",
      "Import",
      "List",
      "Purge",
      "Recover",
      "Restore",
      "Sign",
      "UnwrapKey",
      "Update",
      "Verify",
      "WrapKey",
    ]
  }

  depends_on = [azurerm_resource_group_role_assignment.kv]
}

# User-assigned Managed Identity for Container Instance
resource "azurerm_user_assigned_identity" "main" {
  name                = "policyrail-identity"
  resource_group_name = data.azurerm_resource_group.main.name
  location            = data.azurerm_resource_group.main.location
}

# Role assignment for Managed Identity to access Key Vault
resource "azurerm_resource_group_role_assignment" "kv" {
  scope              = data.azurerm_resource_group.main.id
  role_definition_name = "Contributor"
  principal_id       = data.azurerm_client_config.current.object_id
}

# Key Vault access policy for Managed Identity
resource "azurerm_key_vault_access_policy" "identity" {
  key_vault_id       = azurerm_key_vault.main.id
  tenant_id          = data.azurerm_client_config.current.tenant_id
  object_id          = azurerm_user_assigned_identity.main.principal_id

  secret_permissions = [
    "Get",
    "List",
  ]

  depends_on = [azurerm_key_vault.main]
}

# OpenAI API Key Secret
resource "azurerm_key_vault_secret" "openai_key" {
  name            = "openai-api-key"
  value           = var.openai_api_key
  key_vault_id    = azurerm_key_vault.main.id
  content_type    = "text/plain"
  expiration_date = null

  depends_on = [azurerm_key_vault_access_policy.identity]
}

# Google Gemini API Key Secret
resource "azurerm_key_vault_secret" "gemini_key" {
  name            = "gemini-api-key"
  value           = var.gemini_api_key
  key_vault_id    = azurerm_key_vault.main.id
  content_type    = "text/plain"
  expiration_date = null

  depends_on = [azurerm_key_vault_access_policy.identity]
}

# Claude API Key Secret
resource "azurerm_key_vault_secret" "claude_key" {
  name            = "claude-api-key"
  value           = var.claude_api_key
  key_vault_id    = azurerm_key_vault.main.id
  content_type    = "text/plain"
  expiration_date = null

  depends_on = [azurerm_key_vault_access_policy.identity]
}

# Container Instance
resource "azurerm_container_group" "main" {
  name                = "policyrail-container"
  location            = data.azurerm_resource_group.main.location
  resource_group_name = data.azurerm_resource_group.main.name
  ip_address_type     = "Public"
  dns_name_label      = "policyrail-${var.environment}"
  os_type             = "Linux"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.main.id]
  }

  container {
    name   = var.container_image_name
    image  = "${azurerm_container_registry.main.login_server}/${var.container_image_name}:${var.container_image_tag}"
    cpu    = "1.0"
    memory = "1.5"

    ports {
      port     = 8000
      protocol = "TCP"
    }

    environment_variables = {
      ENVIRONMENT = var.environment
    }

    # Secure environment variables from Key Vault
    secure_environment_variables = {
      OPENAI_API_KEY = azurerm_key_vault_secret.openai_key.value
      GEMINI_API_KEY = azurerm_key_vault_secret.gemini_key.value
      CLAUDE_API_KEY = azurerm_key_vault_secret.claude_key.value
    }
  }

  image_registry_credential {
    username = azurerm_container_registry.main.admin_username
    password = azurerm_container_registry.main.admin_password
    server   = azurerm_container_registry.main.login_server
  }

  depends_on = [
    azurerm_key_vault_secret.openai_key,
    azurerm_key_vault_secret.gemini_key,
    azurerm_key_vault_secret.claude_key,
  ]
}

# Outputs
output "container_registry_url" {
  value       = azurerm_container_registry.main.login_server
  description = "Container Registry URL for pushing Docker images"
}

output "container_registry_username" {
  value       = azurerm_container_registry.main.admin_username
  description = "Container Registry username"
}

output "container_registry_password" {
  value       = azurerm_container_registry.main.admin_password
  sensitive   = true
  description = "Container Registry password"
}

output "container_fqdn" {
  value       = azurerm_container_group.main.fqdn
  description = "Container Instance FQDN"
}

output "container_ip_address" {
  value       = azurerm_container_group.main.ip_address
  description = "Container Instance public IP address"
}

output "key_vault_id" {
  value       = azurerm_key_vault.main.id
  description = "Key Vault ID"
}

output "key_vault_name" {
  value       = azurerm_key_vault.main.name
  description = "Key Vault name"
}

output "managed_identity_id" {
  value       = azurerm_user_assigned_identity.main.id
  description = "Managed Identity ID"
}
