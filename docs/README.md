# Technical Documentation

**Clinical Documentation Assistant**  
**Complete Technical Documentation Index**

---

## 📚 Documentation Structure

```
docs/
├── README.md                    ← You are here
├── adr/                         ← Architectural Decision Records
├── architecture/                ← System architecture documentation
└── diagrams/                    ← System diagrams
```

---

## 🏗️ Architecture Documentation

### System Design Documents

| Document | Description | Link |
|----------|-------------|------|
| **System Level Design (SLD)** | Complete system overview and architecture | [SLD](architecture/SYSTEM_LEVEL_DESIGN.md) |
| **High-Level Design (HLD)** | Component details and data flows | [HLD](architecture/HIGH_LEVEL_DESIGN.md) |
| **Low-Level Design (LLD)** | Implementation details and code structure | [LLD](architecture/LOW_LEVEL_DESIGN.md) |

### Diagrams

| Diagram | Description | Link |
|---------|-------------|------|
| **Deployment Diagram** | AWS deployment architecture | [Deployment](diagrams/DEPLOYMENT_DIAGRAM.md) |
| **Network Diagram** | Network topology and data flows | [Network](diagrams/NETWORK_DIAGRAM.md) |

---

## 📋 Architectural Decision Records (ADR)

ADRs document important architectural decisions made during the project.

| ADR | Title | Status | Link |
|-----|-------|--------|------|
| 000 | ADR Template | Template | [Template](adr/000-template.md) |
| 001 | Use AWS Bedrock for AI Processing | Accepted | [ADR-001](adr/001-use-aws-bedrock-for-ai.md) |
| 002 | Use FastAPI as Backend Framework | Accepted | [ADR-002](adr/002-fastapi-backend-framework.md) |
| 003 | Use React for Frontend | Accepted | [ADR-003](adr/003-react-frontend-framework.md) |
| 004 | Privacy-First Architecture Design | Accepted | [ADR-004](adr/004-privacy-first-architecture.md) |
| 005 | Select Amazon Nova Pro Model | Accepted | [ADR-005](adr/005-amazon-nova-model-selection.md) |
| 006 | Configure Extended Timeouts | Accepted | [ADR-006](adr/006-timeout-configuration.md) |
| 007 | Use EC2 for Deployment | Accepted | [ADR-007](adr/007-ec2-deployment-strategy.md) |

[View All ADRs](adr/README.md)

---

## 🚀 Getting Started

### For New Developers

1. Read [README.md](../README.md) - Project overview and local setup
2. Review [System Level Design](architecture/SYSTEM_LEVEL_DESIGN.md) - Understand the system
3. Check [High-Level Design](architecture/HIGH_LEVEL_DESIGN.md) - Component details
4. Review relevant [ADRs](adr/README.md) - Understand key decisions

### For Architects

1. Review [System Level Design](architecture/SYSTEM_LEVEL_DESIGN.md)
2. Study [Deployment Diagram](diagrams/DEPLOYMENT_DIAGRAM.md)
3. Analyze [Network Diagram](diagrams/NETWORK_DIAGRAM.md)
4. Review all [ADRs](adr/README.md)

### For DevOps

1. Check [Deployment Diagram](diagrams/DEPLOYMENT_DIAGRAM.md)
2. Review [Network Diagram](diagrams/NETWORK_DIAGRAM.md)
3. See [Deployment Guide](../documentation/AWS_DEPLOYMENT_SUCCESS.md)

---

## 📖 Additional Documentation

### Project Documentation

Located in [`documentation/`](../documentation/) folder:
- Deployment guides
- Testing reports
- Troubleshooting guides
- User documentation

[View Documentation Index](../documentation/INDEX.md)

### API Documentation

- **Interactive Docs**: http://34.197.242.21:8000/docs
- **ReDoc**: http://34.197.242.21:8000/redoc
- **OpenAPI Schema**: http://34.197.242.21:8000/openapi.json

---

## 🔍 Quick Reference

### System URLs

- **Frontend**: http://44.198.77.89
- **Backend API**: http://34.197.242.21:8000
- **API Docs**: http://34.197.242.21:8000/docs

### Key Technologies

- **Frontend**: React 18, TypeScript, Vite
- **Backend**: Python 3.9+, FastAPI, Gunicorn
- **AI/ML**: AWS Bedrock (Amazon Nova Pro)
- **Infrastructure**: AWS EC2, Nginx, Systemd

### Architecture Highlights

- **Pattern**: Layered architecture (Presentation, Application, Service, Integration)
- **Communication**: REST API (JSON)
- **Deployment**: AWS EC2 (multi-instance)
- **AI Processing**: AWS Bedrock with 120s timeout
- **Security**: IAM role-based, PII detection

---

## 📝 Document Conventions

### Naming

- **ADRs**: `XXX-descriptive-title.md` (e.g., `001-use-aws-bedrock-for-ai.md`)
- **Architecture**: `UPPERCASE_WITH_UNDERSCORES.md`
- **Diagrams**: `UPPERCASE_DIAGRAM.md`

### Format

- All documents in Markdown
- ASCII diagrams for architecture
- Code blocks for examples
- Tables for comparisons

### Updates

- Update date in document header
- Add to relevant index files
- Link from related documents
- Update this README if needed

---

## 🤝 Contributing to Documentation

### Adding New Documentation

1. Choose appropriate folder (adr/, architecture/, diagrams/)
2. Follow naming conventions
3. Use template if available
4. Update index files
5. Link from related docs

### Updating Existing Documentation

1. Update content
2. Update date in header
3. Update version if applicable
4. Note changes in document

### Creating New ADR

1. Copy `adr/000-template.md`
2. Rename with next number
3. Fill in all sections
4. Update `adr/README.md`
5. Link from related ADRs

---

## 📊 Documentation Status

| Category | Documents | Status |
|----------|-----------|--------|
| Architecture | 3 | ✅ Complete |
| Diagrams | 2 | ✅ Complete |
| ADRs | 7 | ✅ Complete |
| API Docs | Auto-generated | ✅ Complete |

**Last Updated**: March 7, 2026

---

## 🔗 External Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [AWS EC2 Documentation](https://docs.aws.amazon.com/ec2/)

---

## 📞 Support

For questions about documentation:
- Check [Documentation Index](../documentation/INDEX.md)
- Review relevant ADRs
- See [Troubleshooting Guides](../documentation/)

---

**Maintained by**: Development Team  
**Last Review**: March 7, 2026
