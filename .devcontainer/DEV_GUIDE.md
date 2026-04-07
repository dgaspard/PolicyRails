# PolicyRail Development Guide

## Quick Start with DevContainer

### Prerequisites

- Visual Studio Code
- Docker Desktop (with at least 4GB memory)
- Git

### Setup (One-time)

1. **Open in DevContainer**

```bash
git clone https://github.com/dgaspard/PolicyRails.git
cd PolicyRails
# In VS Code: Ctrl+Shift+P → "Dev Containers: Open Folder in Container"
```

1. **Wait for setup** (~2-3 minutes)

- Container will build
- Dependencies will install
- Database will initialize
- `.env` template created

1. **Configure environment**

```bash
# Edit .env with your values
nano .env
```

### Daily Development

**Start the API server:**

```bash
uv run uvicorn backend.main:app --reload
```

**Access the application:**

- Frontend: [http://localhost:8000](http://localhost:8000)
- API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- API ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

**Run tests:**

```bash
uv run pytest tests/ -v
```

**Format code:**

```bash
uv run black backend/ --line-length=100
uv run ruff check backend/ --fix
```

## Project Structure

```text
PolicyRail/
├── .devcontainer/          # DevContainer configuration
│   ├── devcontainer.json   # Main config
│   ├── Dockerfile          # Container image
│   ├── post-create.sh      # Setup script
│   └── post-start.sh       # Startup info
├── backend/                # FastAPI backend
│   ├── main.py             # API endpoints
│   ├── db/                 # Database models
│   └── services/           # Business logic
├── frontend/               # Vanilla JS UI
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── terraform/              # Azure IaC
│   ├── main.tf
│   ├── variables.tf
│   └── terraform.tfvars.example
├── tests/                  # Test suite
├── docs/                   # Documentation
├── SPECIFICATION.md        # Project specification
└── pyproject.toml          # Python project config
```

## API Development

### Adding a New Endpoint

1. **Define Pydantic model** in `backend/main.py`

```python
class MyRequest(BaseModel):
    field1: str
    field2: int
```

1. **Add endpoint** with proper validation

```python
@app.post("/api/my-resource")
def create_resource(req: MyRequest, db: Session = Depends(get_db)):
    # Implementation
    return result
```

1. **Test in Swagger UI**

- Visit [http://localhost:8000/docs](http://localhost:8000/docs)
- Try out endpoint

### Validation Patterns

```python
# Pre-flight validation
@app.post("/api/guardrails/import/validate")
async def validate_import(file: UploadFile = File(...)):
    # Validate without writing to DB

# Conflict resolution
@app.post("/api/guardrails/import/with-resolution")
async def import_with_resolution(request: ImportWithResolutionRequest):
    # Handle user decisions on duplicates
```

## Frontend Development

### Adding UI Features

1. **Create HTML elements** in `frontend/index.html`
2. **Implement JavaScript** logic in `frontend/app.js`
3. **Style with CSS** in `frontend/styles.css`

### Common Patterns

```javascript
// Fetch with error handling
async function fetchApi(endpoint, options = {}) {
    const response = await fetch(endpoint, {
        headers: { 'Content-Type': 'application/json' },
        ...options
    });
    if (!response.ok) throw new Error(`API Error: ${response.status}`);
    return response.json();
}

// Search with debouncing
function debounce(fn, delay) {
    let timeout;
    return (...args) => {
        clearTimeout(timeout);
        timeout = setTimeout(() => fn(...args), delay);
    };
}
```

## Database Operations

### Add a New Column

1. **Update model** in `backend/db/models.py`

```python
class Guardrail(Base):
    # ... existing fields
    new_field = Column(String)
```

1. **Recreate database** (dev only)

```python
from backend.db.database import engine
from backend.db import models
models.Base.metadata.drop_all(bind=engine)
models.Base.metadata.create_all(bind=engine)
```

## Testing

### Run Tests

```bash
# All tests
uv run pytest

# Specific test file
uv run pytest tests/test_validation.py -v

# With coverage
uv run pytest --cov=backend tests/
```

### Write a Test

```python
# tests/test_my_feature.py
import pytest
from backend.main import app

def test_my_feature():
    response = app.testclient().get("/api/my-endpoint")
    assert response.status_code == 200
    assert response.json()["field"] == "value"
```

## Azure Deployment

### Test Locally

```bash
# Build Docker image
docker build --platform linux/amd64 -t policyrail:test .

# Run container
docker run -p 8000:8000 policyrail:test
```

### Deploy to Azure

```bash
# From terraform/ directory
terraform plan
terraform apply
```

## Debugging

### FastAPI Logging

```python
import logging
logger = logging.getLogger(__name__)
logger.info("Debug message", extra={"data": value})
```

### Browser DevTools

- F12 in browser
- Network tab: See API calls
- Console: Check JavaScript errors
- Application: View localStorage

### Container Logs

```bash
# View real-time logs
docker logs -f container-name

# From Azure
az container logs --resource-group PolicyGraphDev --name policyrail-container
```

## Common Tasks

### Update Dependencies

```bash
uv lock
uv sync
```

### Format Code Before Commit

```bash
uv run black backend/ --line-length=100
uv run ruff check backend/ --fix
```

### Commit and Push

```bash
git add .
git commit -m "Clear message describing changes"
git push
```

### Check Git History

```bash
git log --oneline -10
git diff HEAD~1
```

## Troubleshooting

### Container Won't Start

```bash
# Rebuild container
Ctrl+Shift+P → "Dev Containers: Rebuild Container"
```

### Permission Denied Error

```bash
# Fix script permissions
chmod +x .devcontainer/post-create.sh .devcontainer/post-start.sh
```

### Database Locked

```bash
# Remove old database and restart
rm policyrail.db
# Container will recreate on restart
```

### Port Already in Use

```bash
# Use different port
uv run uvicorn backend.main:app --reload --port 8001
```

## Best Practices

### Code Organization

- Keep business logic in `backend/services/`
- Keep models in `backend/db/`
- API handlers in `backend/main.py`
- Frontend logic isolated by feature

### Error Handling

- Always validate inputs with Pydantic
- Return meaningful error messages
- Use appropriate HTTP status codes
- Log errors for debugging

### Security

- Never commit `.env` files
- Keep `terraform.tfvars` out of git
- Validate all file uploads
- Sanitize user input

### Documentation

- Comment complex logic
- Keep README updated
- Document API changes
- Update SPECIFICATION.md for major features

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org)
- [Pydantic Validation](https://docs.pydantic.dev)
- [Azure DevContainers](https://containers.dev)
- [VS Code Python](https://code.visualstudio.com/docs/python/python-tutorial)
