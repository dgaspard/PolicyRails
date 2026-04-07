# PolicyRail Specification

## Overview

PolicyRail is a guardrail management system that enables extraction, management, and distribution of business logic policies across organizational systems.

## Vision

Provide a centralized platform for policy guardrails with AI-powered extraction, flexible import/export workflows, and seamless Azure cloud deployment.

## Core Features

### 1. Document Processing

- **PDF Extraction**: Parse policy documents to extract guardrails
- **LLM Integration**: Support OpenAI, Google Gemini, and Anthropic Claude
- **Batch Processing**: Handle multiple documents efficiently

### 2. Guardrail Management

- **CRUD Operations**: Create, read, update, delete guardrails
- **Search & Filter**: Full-text search with category filtering
- **Versioning**: Track guardrail changes over time
- **Metadata**: Store originating policy documents and enforcement levels

### 3. Import/Export Workflows

- **Export Formats**: JSON with metadata and timestamps
- **Single Export**: Download individual guardrails
- **Bulk Export**: Download all guardrails with metadata
- **Pre-flight Validation**: Validate imports before committing
- **Duplicate Detection**: Identify conflicting guardrails by name
- **Conflict Resolution**: User-guided resolution (skip/update decisions)

### 4. API Endpoints

#### Guardrail Management

- `GET /api/guardrails` - List all guardrails
- `GET /api/guardrails/{id}` - Get specific guardrail
- `POST /api/guardrails` - Create guardrail
- `PUT /api/guardrails/{id}` - Update guardrail
- `DELETE /api/guardrails/{id}` - Delete guardrail

#### Import/Export

- `GET /api/guardrails/{id}/export` - Export single guardrail
- `GET /api/guardrails/export` - Export all guardrails
- `POST /api/guardrails/import/validate` - Pre-flight validation
- `POST /api/guardrails/import` - Simple import
- `POST /api/guardrails/import/with-resolution` - Import with conflict resolution

### 5. Frontend Features

- **UI Dashboard**: Drag-and-drop PDF upload, guardrail card view
- **Search**: Real-time search and category filtering
- **Edit Mode**: Inline editing of guardrails
- **Import/Export**: User-friendly file dialogs
- **Conflict Resolution**: Modal-based decision making

## Data Model

### Guardrail Object

```json
{
  "id": "integer (primary key)",
  "name": "string (unique, required)",
  "intent": "string (required)",
  "definition": "string (required)",
  "business_rules": "string (required)",
  "category": "string (default: 'General')",
  "enforcement_level": "enum[Block|Audit|Warn] (default: 'Audit')",
  "scope": "string (default: 'Global')",
  "originating_policy_document": "string (required)",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

## Architecture

### Backend

- **Framework**: FastAPI 0.135.3+
- **Database**: SQLite with SQLAlchemy ORM
- **Validation**: Pydantic 2.12.5+
- **Processing**: Python 3.12 with uv package manager
- **LLM**: Support for multiple providers via API keys

### Frontend

- **Type**: Vanilla JavaScript (no framework)
- **Styling**: CSS Grid, Flexbox, Glass-morphism
- **Storage**: Browser localStorage for UI state
- **Communication**: Fetch API for backend communication

### Deployment

- **Container**: Docker with Linux AMD64 support
- **Cloud**: Azure (Container Registry, Container Instances)
- **Secrets**: Azure Key Vault with Managed Identity
- **Infrastructure**: Terraform IaC
- **CI/CD**: Git-based deployment via GitHub

## Security Requirements

### API Security

- Input validation on all endpoints
- Pydantic schema enforcement
- CORS headers properly configured
- No hardcoded secrets

### Secret Management

- API keys stored in Azure Key Vault
- Managed Identity for authentication
- Environment variables injected at container runtime
- terraform.tfvars excluded from version control

### Data Protection

- No sensitive data in logs
- HTTPS in production
- Secure file upload validation
- Input sanitization on imports

## Performance Requirements

- File uploads: Support up to 50MB PDFs
- Bulk export: Handle 1000+ guardrails
- Search: Sub-second response times
- Import validation: Real-time feedback
- Container: 1 vCPU, 1.5GB RAM (Azure standard)

## Development Requirements

### Local Development

- Docker DevContainer for consistent environment
- Python 3.12 with uv package manager
- FastAPI local server on port 8000
- Frontend accessible via browser
- SQLite local database

### Testing

- Unit tests for validation logic
- API integration tests
- Frontend UI testing
- Pre-deployment validation scripts

### Documentation

- API documentation (Swagger UI at /docs)
- Architecture diagrams
- Development setup guide
- Deployment guide
- Troubleshooting guide

## Success Criteria

### Functional

- ✅ Extract guardrails from PDFs using AI
- ✅ Create, read, update, delete guardrails
- ✅ Export/import with conflict resolution
- ✅ Support multiple LLM providers
- ✅ Accessible web interface

### Non-functional

- ✅ Fast searches (<1s)
- ✅ Reliable cloud deployment
- ✅ Secure secret management
- ✅ Consistent development environment
- ✅ Clear documentation

## Roadmap (Future)

1. **Phase 2**: Multi-user support with authentication
2. **Phase 3**: Guardrail versioning and audit logs
3. **Phase 4**: Policy analytics and compliance reporting
4. **Phase 5**: Scheduled exports and webhooks
5. **Phase 6**: Advanced search with semantic understanding

## Definitions

- **Guardrail**: A policy rule or constraint that defines expected behavior
- **Enforcement Level**: How strictly the guardrail is applied (Block/Audit/Warn)
- **Scope**: The target systems or contexts where guardrail applies
- **Conflict**: Duplicate guardrail detected during import (same name)
