# PolicyRail 🛡️

**Guardrail Management System** - Extract, manage, and distribute business logic policies with AI-powered automation and cloud-native deployment.

[![GitHub](https://img.shields.io/badge/github-dgaspard/PolicyRails-blue?logo=github)](https://github.com/dgaspard/PolicyRails)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/fastapi-0.135+-green)](https://fastapi.tiangolo.com/)

## 🚀 Quick Start

### Option 1: DevContainer (Recommended)

**One-click development environment with all tools pre-configured:**

1. Clone repository

```bash
git clone https://github.com/dgaspard/PolicyRails.git
cd PolicyRails
```

1. Open in DevContainer

- Press `Ctrl+Shift+P` in VS Code
- Select **"Dev Containers: Reopen in Container"**
- Wait for setup (~2-3 minutes)

1. Start development

```bash
uv run uvicorn backend.main:app --reload
```

1. Access application

- **Frontend**: [http://localhost:8000](http://localhost:8000)
- **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

### Option 2: Local Setup

**Prerequisites**: Python 3.12+, Docker, Git

```bash
# Install dependencies
uv sync

# Run development server
uv run uvicorn backend.main:app --reload

# Run tests
uv run pytest tests/ -v
```

## 📋 Documentation

- **[SPECIFICATION.md](SPECIFICATION.md)** - Complete feature specification and architecture
- **[.devcontainer/DEV_GUIDE.md](.devcontainer/DEV_GUIDE.md)** - Development setup and workflows
- **[DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md)** - Team processes and standards
- **[AZURE_DEPLOYMENT.md](AZURE_DEPLOYMENT.md)** - Cloud deployment guide
- **[terraform/README.md](terraform/README.md)** - Infrastructure configuration

## ✨ Features

### 📄 PDF Processing

- Extract guardrails from policy documents using AI
- Support for OpenAI, Google Gemini, and Anthropic Claude
- Automated batch processing

### 🎯 Guardrail Management

- Create, read, update, delete guardrails
- Full-text search with category filtering
- Rich metadata tracking
- Enforcement level enforcement (Block/Audit/Warn)

### 📤 Import/Export

- Export single or bulk guardrails as JSON
- Pre-flight validation before import
- Duplicate detection and conflict resolution
- User-guided conflict resolution workflow

### ☁️ Cloud Ready

- Containerized deployment on Azure
- Secure secret management with Key Vault
- Infrastructure-as-Code with Terraform
- Managed Identity RBAC authentication

## 🏗️ Architecture

### Technology Stack

- **Backend**: FastAPI 0.135.3+, SQLAlchemy 2.0.49+, Pydantic 2.12.5+
- **Frontend**: Vanilla JavaScript (no framework dependencies)
- **Database**: SQLite (development/small scale)
- **Container**: Docker with Python 3.12-slim
- **Cloud**: Azure Container Instances + Container Registry
- **IaC**: Terraform

### System Design

```text
┌─────────────────────────────────────────┐
│         Browser (Frontend)               │
│  ┌────────────────────────────────────┐ │
│  │  Upload | Search | Edit | Export   │ │
│  └────────────────────────────────────┘ │
└──────────────┬──────────────────────────┘
               │ HTTP/JSON
┌──────────────▼──────────────────────────┐
│    FastAPI Backend (Uvicorn)            │
│  ┌────────────────────────────────────┐ │
│  │  API Routes | Validation | Logic   │ │
│  └────────────────────────────────────┘ │
└──────────────┬──────────────────────────┘
               │ SQL
┌──────────────▼──────────────────────────┐
│    SQLite Database                      │
│  ┌────────────────────────────────────┐ │
│  │  Guardrails | Metadata | History   │ │
│  └────────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

## 📝 API Endpoints

### Guardrail Management

```text
GET    /api/guardrails           List all guardrails
GET    /api/guardrails/{id}      Get specific guardrail
POST   /api/guardrails           Create guardrail
PUT    /api/guardrails/{id}      Update guardrail
DELETE /api/guardrails/{id}      Delete guardrail
```

### Import/Export

```text
GET    /api/guardrails/{id}/export           Export single guardrail
GET    /api/guardrails/export                Export all guardrails
POST   /api/guardrails/import/validate       Pre-flight validation
POST   /api/guardrails/import                Simple import
POST   /api/guardrails/import/with-resolution Import with conflict resolution
```

**Full API documentation available at `/docs` (Swagger UI)**

## 🛠️ Development

### Project Structure

```text
PolicyRail/
├── .devcontainer/              DevContainer configuration
│   ├── devcontainer.json       Main config file
│   ├── Dockerfile              Container setup
│   ├── DEV_GUIDE.md           Development guide
│   ├── post-create.sh         Setup script
│   └── post-start.sh          Startup script
├── backend/                   FastAPI application
│   ├── main.py               API endpoints
│   ├── db/                   Database models
│   │   ├── models.py        SQLAlchemy models
│   │   └── database.py      Database connection
│   └── services/             Business logic
│       ├── extraction.py    PDF/LLM processing
│       ├── llm_provider.py  AI integration
│       └── validation.py    Data validation
├── frontend/                  Vanilla JavaScript UI
│   ├── index.html           HTML structure
│   ├── app.js              JavaScript logic
│   └── styles.css          Styling
├── terraform/               Azure Infrastructure
│   ├── main.tf            Resource definitions
│   ├── variables.tf       Input variables
│   └── README.md          IaC documentation
├── tests/                  Test suite
├── docs/                   Additional documentation
├── SPECIFICATION.md        Project specification
├── DEVELOPMENT_WORKFLOW.md Development processes
├── AZURE_DEPLOYMENT.md    Deployment guide
└── pyproject.toml         Python project config
```

### Common Development Tasks

**Run tests with coverage:**

```bash
uv run pytest tests/ --cov=backend
```

**Format code:**

```bash
uv run black backend/ --line-length=100
uv run ruff check backend/ --fix
```

**Check dependencies:**

```bash
uv lock
uv sync
```

**Build Docker image:**

```bash
docker build --platform linux/amd64 -t policyrail:latest .
```

See [DEV_GUIDE.md](.devcontainer/DEV_GUIDE.md) for more development workflows.

## ☁️ Deployment

### Prerequisites

- Azure subscription
- Azure CLI
- Terraform
- Docker

### Deploy to Azure

1. **Setup environment**

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values
```

1. **Initialize Terraform**

```bash
terraform init
terraform plan
```

1. **Apply infrastructure**

```bash
terraform apply
```

1. **Build and push Docker image**

```bash
docker build --platform linux/amd64 -t policyrail:latest .
docker tag policyrail:latest policyraiacrdev.azurecr.io/policyrail:latest
docker push policyraiacrdev.azurecr.io/policyrail:latest
```

1. **Verify deployment**

```bash
terraform output container_fqdn
# Visit: http://<fqdn>:8000
```

See [AZURE_DEPLOYMENT.md](AZURE_DEPLOYMENT.md) for detailed deployment guide.

## 🔒 Security

### Best Practices

- ✅ Secrets managed in Azure Key Vault
- ✅ Managed Identity for RBAC
- ✅ Input validation on all endpoints
- ✅ No hardcoded credentials
- ✅ Container image scanned

### Configuration

- API keys injected at runtime
- `terraform.tfvars` excluded from git
- `.env` not committed
- CORS properly configured

## 📊 Performance

- **API Response Time**: <500ms
- **Search Performance**: <1s
- **Container Resources**: 1 vCPU, 1.5GB RAM
- **Estimated Monthly Cost**: $30-40

## 🤝 Contributing

We follow **spec-driven development** with clear specifications and workflows.

### How to Contribute

1. **Read the specification** - [SPECIFICATION.md](SPECIFICATION.md)
2. **Check development workflow** - [DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md)
3. **Use DevContainer** - Consistent environment for all
4. **Write tests** - Target >80% coverage on critical paths
5. **Create pull request** - Clear description with spec reference

See [DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md) for detailed contribution guidelines.

## 📋 Specification-Driven Development

PolicyRail follows a **spec-first, test-driven approach**:

1. **Specification** - Clear requirements in [SPECIFICATION.md](SPECIFICATION.md)
2. **Planning** - Break into tasks with acceptance criteria
3. **Development** - Implement with tests
4. **Testing** - Validate locally and in Azure
5. **Review** - Code and deployment review
6. **Release** - Deploy to production

All changes must reference the specification and maintain compatibility.

## 🚀 Roadmap

### Current Phase (v1.0)

- ✅ PDF extraction with AI
- ✅ Guardrail CRUD operations
- ✅ Import/export workflows
- ✅ Cloud deployment on Azure
- ✅ Multi-LLM provider support

### Phase 2 (v1.1)

- 🔄 User authentication and multi-user support
- 🔄 Audit logs and change tracking
- 🔄 Policy analytics and reporting

### Phase 3 (v2.0)

- 📋 Guardrail versioning
- 📋 Advanced semantic search
- 📋 Webhook integration
- 📋 Scheduled exports

## 🐛 Known Limitations

- Single-user deployment (auth coming in Phase 2)
- SQLite for small-scale only (upgrade to PostgreSQL for scale)
- No audit logs yet (Phase 2 feature)
- Limited analytics (Phase 3 roadmap)

## 📞 Support

- **Documentation**: See docs/ folder
- **Issues**: [GitHub Issues](https://github.com/dgaspard/PolicyRails/issues)
- **Discussions**: [GitHub Discussions](https://github.com/dgaspard/PolicyRails/discussions)

## 📄 License

MIT License - See [LICENSE](LICENSE) for details

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Styled with vanilla CSS
- Deployed on [Microsoft Azure](https://azure.microsoft.com/)
- Infrastructure-as-Code with [Terraform](https://www.terraform.io/)

---

**Ready to contribute?** Start with the [DEV_GUIDE.md](.devcontainer/DEV_GUIDE.md) 🚀
