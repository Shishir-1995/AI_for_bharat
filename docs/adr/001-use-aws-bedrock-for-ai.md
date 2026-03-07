# ADR-001: Use AWS Bedrock for AI Processing

**Status:** Accepted  
**Date:** 2026-03-01  
**Deciders:** Development Team  
**Technical Story:** Clinical note AI processing requirements

## Context

The Clinical Documentation Assistant requires AI capabilities for:
- Clinical note summarization
- Medical terminology extraction
- Patient education content generation
- Confidence scoring

We need to select an AI/ML platform that provides:
- High-quality medical text understanding
- Scalability and reliability
- Security and compliance features
- Cost-effectiveness

## Decision Drivers

- **Medical Domain Expertise**: Need models trained on medical/clinical text
- **Privacy & Compliance**: HIPAA-compliant infrastructure
- **Scalability**: Handle varying loads without infrastructure management
- **Integration**: Easy integration with existing AWS infrastructure
- **Cost**: Pay-per-use pricing model
- **Latency**: Acceptable response times for clinical workflows

## Considered Options

1. **AWS Bedrock** - Managed AI service with multiple foundation models
2. **OpenAI API** - GPT models via API
3. **Self-hosted Models** - Deploy open-source models on EC2
4. **Azure OpenAI** - Microsoft's managed OpenAI service

## Decision Outcome

**Chosen option:** "AWS Bedrock"

AWS Bedrock provides the best balance of capabilities, compliance, and integration with our AWS infrastructure.

### Positive Consequences

- **Managed Service**: No infrastructure management for AI models
- **Multiple Models**: Access to Claude, Nova, and other models
- **AWS Integration**: Seamless integration with IAM, VPC, CloudWatch
- **Compliance**: Built-in HIPAA compliance capabilities
- **Scalability**: Automatic scaling without capacity planning
- **Cost Control**: Pay-per-use with no upfront costs
- **Security**: Data stays within AWS infrastructure

### Negative Consequences

- **Vendor Lock-in**: Tied to AWS ecosystem
- **Model Limitations**: Limited to models available in Bedrock
- **Regional Availability**: Not available in all AWS regions
- **Cost Variability**: Costs can vary with usage patterns

## Pros and Cons of the Options

### AWS Bedrock

- **Good:** Managed service, no infrastructure overhead
- **Good:** Multiple model options (Claude, Nova, Titan)
- **Good:** HIPAA-compliant infrastructure
- **Good:** Seamless AWS integration
- **Good:** Pay-per-use pricing
- **Bad:** Vendor lock-in to AWS
- **Bad:** Limited model customization
- **Bad:** Regional availability constraints

### OpenAI API

- **Good:** State-of-the-art models (GPT-4)
- **Good:** Well-documented API
- **Good:** Large community support
- **Bad:** Data leaves AWS infrastructure
- **Bad:** HIPAA compliance requires BAA
- **Bad:** Potential latency for cross-cloud calls
- **Bad:** Less control over data residency

### Self-hosted Models

- **Good:** Full control over infrastructure
- **Good:** No vendor lock-in
- **Good:** Can use open-source models
- **Bad:** Significant infrastructure management overhead
- **Bad:** Requires ML expertise for model deployment
- **Bad:** Higher upfront costs (GPU instances)
- **Bad:** Scaling complexity
- **Bad:** Model quality may be lower

### Azure OpenAI

- **Good:** Access to OpenAI models
- **Good:** Microsoft's compliance framework
- **Bad:** Requires multi-cloud setup
- **Bad:** Additional complexity in infrastructure
- **Bad:** Cross-cloud networking costs
- **Bad:** Team lacks Azure expertise

## Implementation Details

### Selected Model
- **Primary**: Amazon Nova Pro (`amazon.nova-pro-v1:0`)
- **Fallback**: Anthropic Claude 3 Sonnet
- **Reason**: Nova provides good balance of performance and cost

### Integration Approach
- Use boto3 SDK for Bedrock Runtime API
- IAM role-based authentication (no hardcoded credentials)
- Timeout configuration: 120 seconds for AI processing
- Retry strategy: 3 attempts with adaptive backoff

### Security Measures
- Data encrypted in transit (TLS)
- IAM policies with least privilege
- No data persistence in Bedrock
- Audit logging for all API calls

## Links

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Implementation: app/services/bedrock_client.py](../../app/services/bedrock_client.py)
- [ADR-005: Amazon Nova Model Selection](005-amazon-nova-model-selection.md)

## Notes

- Initial implementation used Claude 3 Sonnet but switched to Nova Pro due to payment instrument issues
- Timeout configuration was increased from 60s to 120s to accommodate longer processing times
- Demo mode available for development without AWS credentials
