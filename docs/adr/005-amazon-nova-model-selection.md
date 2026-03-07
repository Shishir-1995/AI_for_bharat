# ADR-005: Select Amazon Nova Pro Model

**Status:** Accepted  
**Date:** 2026-03-07  
**Deciders:** Development Team  
**Technical Story:** Switch from Claude to Amazon Nova Pro for AI processing

## Context

The Clinical Documentation Assistant initially used Anthropic's Claude 3 Sonnet model via AWS Bedrock. After deployment and testing, we evaluated alternative models to optimize for cost, performance, and response quality. Amazon Nova Pro became available as a new option on AWS Bedrock with competitive capabilities.

## Decision Drivers

- Cost optimization for AI processing
- Response time and latency requirements
- Quality of medical text summarization
- Integration complexity with existing codebase
- AWS Bedrock native model advantages
- Long-term model availability and support

## Considered Options

- Continue with Claude 3 Sonnet (anthropic.claude-3-sonnet-20240229-v1:0)
- Switch to Amazon Nova Pro (amazon.nova-pro-v1:0)
- Use Claude 3 Haiku for faster responses
- Use GPT-4 via Azure OpenAI

## Decision Outcome

**Chosen option:** "Amazon Nova Pro (amazon.nova-pro-v1:0)"

After testing, Amazon Nova Pro provides comparable quality to Claude 3 Sonnet for clinical documentation tasks while offering better integration with AWS services and competitive pricing. The model handles medical terminology well and produces high-quality summaries.

### Positive Consequences

- Native AWS Bedrock model with optimized integration
- Competitive pricing compared to Claude models
- Good performance on medical text summarization
- Response times of 10-12 seconds for typical clinical notes
- Simplified model management within AWS ecosystem
- Strong support for structured output generation

### Negative Consequences

- Less established track record compared to Claude
- Requires code changes to support different API format
- Need to maintain compatibility with both model formats
- Limited community resources and examples

## Pros and Cons of the Options

### Amazon Nova Pro

- **Good:** Native AWS integration
- **Good:** Competitive pricing
- **Good:** Good medical text understanding
- **Good:** Structured output support
- **Good:** 10-12 second response times
- **Bad:** Newer model with less community support
- **Bad:** Different API format requires code changes

### Claude 3 Sonnet

- **Good:** Proven performance on medical text
- **Good:** Extensive documentation and examples
- **Good:** Strong reasoning capabilities
- **Bad:** Higher cost per token
- **Bad:** Third-party model on Bedrock

### Claude 3 Haiku

- **Good:** Faster response times
- **Good:** Lower cost
- **Bad:** Lower quality outputs for complex medical text
- **Bad:** May miss important clinical details

### GPT-4 via Azure OpenAI

- **Good:** Excellent performance
- **Good:** Strong medical knowledge
- **Bad:** Requires Azure integration (additional complexity)
- **Bad:** Higher latency due to external API
- **Bad:** More expensive

## Implementation Details

**Model Configuration:**
```python
model_id = "amazon.nova-pro-v1:0"
```

**API Format Changes:**
- Nova uses different request/response structure than Claude
- Updated `bedrock_client.py` to support both formats
- Maintained backward compatibility with Claude format

**Performance Metrics:**
- Average response time: 10-12 seconds
- Token usage: Comparable to Claude
- Quality: High-quality medical summaries
- Accuracy: Good medical terminology handling

**Code Changes:**
- Modified `app/services/bedrock_client.py`
- Added model format detection
- Implemented Nova-specific request formatting
- Updated response parsing logic

## Testing Results

Tested with real clinical notes:
- ✅ Accurate summarization of chief complaints
- ✅ Proper extraction of medical history
- ✅ Correct identification of medications
- ✅ Appropriate assessment and plan generation
- ✅ Good handling of medical terminology
- ✅ Consistent structured output format

## Links

- [Amazon Nova Documentation](https://aws.amazon.com/bedrock/nova/)
- [AWS Bedrock Models](https://docs.aws.amazon.com/bedrock/latest/userguide/models-supported.html)
- Related: [ADR-001: AWS Bedrock for AI](001-use-aws-bedrock-for-ai.md)
- Implementation: `app/services/bedrock_client.py`

## Notes

The switch to Amazon Nova Pro was made after successful deployment and testing. The model provides good value for clinical documentation tasks while maintaining quality standards. The implementation maintains flexibility to switch back to Claude or try other models if needed.

Future considerations:
- Monitor model performance over time
- Evaluate new models as they become available
- Consider fine-tuning for specific clinical specialties
- Track cost vs. quality metrics

