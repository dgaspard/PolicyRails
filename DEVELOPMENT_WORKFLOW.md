# PolicyRail Development Workflow

## Specification-Driven Development

PolicyRail follows a **spec-first, test-driven development** approach to ensure clarity, consistency, and quality.

## Workflow

### 1. Requirements Phase

- Start with `SPECIFICATION.md`
- Define features clearly before coding
- Update spec for major changes
- Get clarity on requirements

### 2. Planning Phase

- Break feature into tasks
- Create GitHub Issues for tracking
- Add acceptance criteria
- Estimate complexity

### 3. Development Phase

- Write tests first (when applicable)
- Implement feature
- Follow code style guidelines
- Use DevContainer for consistency

### 4. Testing Phase

- Unit tests pass locally
- Integration tests with API
- UI testing in browser
- Pre-flight validation checks

### 5. Review Phase

- Code review (self or peer)
- Test deployment to Azure
- Update documentation
- Merge to main

### 6. Deployment Phase

- Rebuild Docker image
- Push to Azure Container Registry
- Run terraform apply
- Verify in production

## Development Standards

### Code Style

- **Python**: Black formatter, 100 char lines
- **JavaScript**: Prettier formatter
- **Git commits**: Clear, descriptive messages

### Testing

- Target: >80% coverage on critical paths
- Run: `uv run pytest tests/ -v --cov`
- Always test import/export workflows

### Documentation

- Update SPECIFICATION.md for new features
- Add docstrings to functions
- Keep API docs current (Swagger UI)
- Document breaking changes

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/guardrail-versioning

# Make commits with clear messages
git commit -m "Add guardrail versioning support"

# Push and create PR
git push origin feature/guardrail-versioning
```

## Issue Tracking

### Issue Template

```markdown
## Description
What problem does this solve?

## Acceptance Criteria
- [ ] Specific requirement 1
- [ ] Specific requirement 2
- [ ] Tested and working

## Specification Reference
Which part of SPECIFICATION.md applies?

## Implementation Notes
- Design decisions
- Known limitations
- Testing strategy
```

### GitHub Labels

- `spec` - Covered by specification
- `bug` - Unexpected behavior
- `enhancement` - New feature
- `documentation` - Docs update
- `testing` - Test coverage
- `deployment` - Azure/Terraform related
- `frontend` - UI changes
- `backend` - API changes

## Release Process

### Versioning

- Follow semantic versioning: `X.Y.Z`
- `X`: Major (breaking changes)
- `Y`: Minor (new features)
- `Z`: Patch (bug fixes)

### Release Steps

1. Update version in code
2. Create CHANGELOG entry
3. Tag commit: `git tag v1.0.0`
4. Push tags: `git push --tags`
5. Create GitHub Release
6. Deploy to Azure

## DevContainer Best Practices

### When to Use DevContainer

- ✅ Consistent development environment
- ✅ Multiple developers
- ✅ Onboarding new team members
- ✅ Testing in Linux without WSL

### Container Considerations

- Rebuild when updating Dockerfile
- Mount SSH keys for Git operations
- Volume mounts for hot reload
- Port forwarding configured automatically

## Continuous Integration (Future)

### Planned CI Workflow

```text
Pull Request
  ↓
Run Tests (pytest)
  ↓
Check Code Style (black, ruff)
  ↓
Run Linting (pylint)
  ↓
Build Docker Image
  ↓
Deploy to Staging
  ↓
Run Integration Tests
  ↓
Review Required
  ↓
Merge to Main
  ↓
Deploy to Production
```

## Architecture Decision Records (ADRs)

### Format

```markdown
# ADR-001: Use Vanilla JavaScript Instead of Framework

## Status
Accepted

## Context
Need lightweight, dependency-free frontend

## Decision
Use vanilla JavaScript

## Consequences
- Manual DOM management (acceptable for small app)
- No build step needed
- Easier debugging in browser
```

## Security Checklist

Before deployment:

- [ ] No hardcoded secrets in code
- [ ] Environment variables documented
- [ ] API keys in Key Vault
- [ ] Input validation on all endpoints
- [ ] CORS properly configured
- [ ] Database queries parameterized
- [ ] File uploads validated

## Performance Checklist

Before deployment:

- [ ] API responses <500ms
- [ ] Search queries optimized
- [ ] Frontend loads <2s
- [ ] Large exports tested
- [ ] Container resource limits appropriate

## Monitoring & Observability (Future)

### Planned Additions

- Application Insights integration
- Structured logging
- Error tracking (Sentry)
- Performance monitoring
- Health check endpoints

## Learning Resources

### For Contributors

1. Read `SPECIFICATION.md` - full project spec
2. Review `.devcontainer/DEV_GUIDE.md` - dev setup
3. Check `AZURE_DEPLOYMENT.md` - infrastructure
4. Review existing code patterns
5. Ask questions in GitHub Issues

### Standards & Best Practices

- [FastAPI Best Practices](https://fastapi.tiangolo.com/deployment/)
- [SQLAlchemy ORM Guide](https://docs.sqlalchemy.org)
- [Python Code Style (PEP 8)](https://pep8.org)
- [Azure DevOps Practices](https://docs.microsoft.com/en-us/devops/architect/choose-patterns)

## Feedback & Improvements

- Have suggestions? Create an issue with `documentation` label
- Found a gap in the workflow? Let's discuss and improve
- Spec unclear? Update it and document the change
