# Architectural Decision Records (ADR)

This directory contains Architectural Decision Records (ADRs) for the Clinical Documentation Assistant project.

## What is an ADR?

An Architectural Decision Record (ADR) captures an important architectural decision made along with its context and consequences.

## ADR Format

Each ADR follows this structure:
- **Title**: Short descriptive title
- **Status**: Proposed, Accepted, Deprecated, Superseded
- **Context**: What is the issue we're seeing that is motivating this decision
- **Decision**: What is the change that we're proposing/doing
- **Consequences**: What becomes easier or more difficult to do because of this change

## Index of ADRs

| ADR | Title | Status | Date |
|-----|-------|--------|------|
| [001](001-use-aws-bedrock-for-ai.md) | Use AWS Bedrock for AI Processing | Accepted | 2026-03-01 |
| [002](002-fastapi-backend-framework.md) | Use FastAPI as Backend Framework | Accepted | 2026-03-01 |
| [003](003-react-frontend-framework.md) | Use React for Frontend | Accepted | 2026-03-01 |
| [004](004-privacy-first-architecture.md) | Privacy-First Architecture Design | Accepted | 2026-03-01 |
| [005](005-amazon-nova-model-selection.md) | Select Amazon Nova Pro Model | Accepted | 2026-03-07 |
| [006](006-timeout-configuration.md) | Configure Extended Timeouts for AI Processing | Accepted | 2026-03-07 |
| [007](007-ec2-deployment-strategy.md) | Use EC2 for Deployment | Accepted | 2026-03-02 |

## Creating a New ADR

1. Copy the template: `cp 000-template.md XXX-your-title.md`
2. Fill in the sections
3. Update this README with the new ADR
4. Submit for review
