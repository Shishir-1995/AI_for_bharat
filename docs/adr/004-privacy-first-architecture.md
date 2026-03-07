# ADR-004: Privacy-First Architecture Design

**Status:** Accepted  
**Date:** 2026-03-01  
**Deciders:** Development Team, Security Team  
**Technical Story:** Privacy and security architecture for handling sensitive medical data

## Context

The Clinical Documentation Assistant processes highly sensitive medical information including patient names, medical record numbers, diagnoses, and treatment details. Healthcare data is subject to strict privacy regulations (HIPAA in the US, GDPR in EU) and requires robust protection mechanisms. We need an architecture that prioritizes patient privacy while maintaining the functionality of AI-powered clinical documentation.

## Decision Drivers

- HIPAA compliance requirements for Protected Health Information (PHI)
- Need to process clinical notes with AI while protecting patient identity
- Audit trail requirements for healthcare applications
- Minimize data retention and exposure
- Enable AI processing without compromising privacy
- Provide transparency to users about data handling

## Considered Options

- Privacy-First Architecture with PII redaction
- End-to-End Encryption with secure enclaves
- Anonymization at source before processing
- No privacy layer (rely on AWS security only)

## Decision Outcome

**Chosen option:** "Privacy-First Architecture with PII redaction"

Implement a Privacy Guardian component that automatically detects and redacts Personally Identifiable Information (PII) before sending data to AI services. This approach provides strong privacy protection while maintaining the utility of AI processing.

### Positive Consequences

- Automatic PII detection and redaction reduces human error
- AI processing happens on de-identified data
- Audit logging provides transparency and compliance
- Confidence scoring helps users understand AI reliability
- Reversible redaction allows authorized access when needed
- Clear separation of concerns in architecture
- Reduces liability and compliance risk

### Negative Consequences

- Additional processing overhead for PII detection
- Potential for false positives/negatives in PII detection
- Complexity in managing redaction and restoration
- May impact AI model accuracy if context is lost

## Pros and Cons of the Options

### Privacy-First Architecture with PII redaction

- **Good:** Automatic protection against accidental PHI exposure
- **Good:** Maintains AI functionality on de-identified data
- **Good:** Audit trail for compliance
- **Good:** Confidence scoring for transparency
- **Good:** Flexible and extensible
- **Bad:** Processing overhead
- **Bad:** Potential for detection errors

### End-to-End Encryption with secure enclaves

- **Good:** Strong cryptographic protection
- **Good:** Data encrypted at rest and in transit
- **Bad:** Complex key management
- **Bad:** Doesn't prevent AI from seeing PHI
- **Bad:** Higher implementation complexity

### Anonymization at source

- **Good:** Simple approach
- **Good:** No PHI ever enters system
- **Bad:** Requires manual user action
- **Bad:** Prone to human error
- **Bad:** Reduces usability

### No privacy layer

- **Good:** Simplest implementation
- **Good:** No performance overhead
- **Bad:** High compliance risk
- **Bad:** Exposes PHI to AI services
- **Bad:** Potential regulatory violations

## Architecture Components

### Privacy Guardian
- Detects and redacts PII (names, MRNs, dates, locations)
- Uses pattern matching and NLP techniques
- Maintains redaction map for authorized restoration
- Provides confidence scores for redactions

### Audit Logger
- Logs all data access and processing
- Records user actions and system events
- Immutable audit trail
- Supports compliance reporting

### Confidence Scoring
- Evaluates AI output reliability
- Considers multiple factors (completeness, consistency, specificity)
- Provides transparency to users
- Helps users make informed decisions

## Implementation Details

**Privacy Guardian Features:**
- Name detection and redaction
- Medical Record Number (MRN) detection
- Date redaction (preserving relative timing)
- Location redaction
- Configurable sensitivity levels
- Reversible redaction for authorized users

**Audit Logging:**
- User identification
- Action timestamps
- Data accessed
- Processing results
- Confidence scores
- Retention policy

## Links

- [HIPAA Privacy Rule](https://www.hhs.gov/hipaa/for-professionals/privacy/index.html)
- [GDPR Guidelines](https://gdpr.eu/)
- Related: [ADR-001: AWS Bedrock for AI](001-use-aws-bedrock-for-ai.md)
- Implementation: `app/core/privacy_guardian.py`
- Implementation: `app/core/confidence_scoring.py`

## Notes

This architecture prioritizes privacy by design, ensuring that patient data is protected at every stage of processing. The Privacy Guardian acts as a gatekeeper, preventing PHI from reaching external AI services while maintaining the clinical utility of the documentation assistant.

Regular audits and updates to the PII detection patterns are necessary to maintain effectiveness as new data patterns emerge.

