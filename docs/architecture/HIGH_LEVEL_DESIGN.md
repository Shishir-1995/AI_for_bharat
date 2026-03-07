# High-Level Design (HLD)

**Clinical Documentation Assistant**  
**Version:** 1.0.0  
**Date:** March 7, 2026

---

## 1. Architecture Overview

### 1.1 System Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                         User Layer                               │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐                │
│  │  Doctors   │  │   Nurses   │  │   Staff    │                │
│  └──────┬─────┘  └──────┬─────┘  └──────┬─────┘                │
│         │                │                │                       │
│         └────────────────┴────────────────┘                       │
│                          │                                        │
└──────────────────────────┼────────────────────────────────────────┘
                           │ HTTPS
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│                    Frontend Layer (EC2)                          │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  React Application (Nginx)                                 │ │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │ │
│  │  │Dashboard │ │ Process  │ │ Results  │ │Education │     │ │
│  │  │          │ │   Note   │ │          │ │          │     │ │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘     │ │
│  │  ┌──────────┐ ┌──────────────────────────────────┐       │ │
│  │  │ Audit    │ │  API Client (Axios)              │       │ │
│  │  │   Log    │ │  - HTTP requests                 │       │ │
│  │  └──────────┘ │  - Error handling                │       │ │
│  │                │  - State management              │       │ │
│  │                └──────────────────────────────────┘       │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────┬───────────────────────────────────────┘
                           │ REST API (JSON)
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│                    Backend Layer (EC2)                           │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  FastAPI Application (Gunicorn + Uvicorn)                  │ │
│  │  ┌──────────────────────────────────────────────────────┐ │ │
│  │  │  API Endpoints                                       │ │ │
│  │  │  /health, /validate, /process, /review, /audit      │ │ │
│  │  └──────────────────────────────────────────────────────┘ │ │
│  │  ┌──────────────────────────────────────────────────────┐ │ │
│  │  │  Request Processing Pipeline                         │ │ │
│  │  │  1. Validation → 2. Privacy → 3. AI → 4. Response   │ │ │
│  │  └──────────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│                    Core Services Layer                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Privacy    │  │ Summarizer   │  │ Terminology  │          │
│  │   Guardian   │  │              │  │   Mapper     │          │
│  │              │  │              │  │              │          │
│  │ - PII detect │  │ - AI summary │  │ - Extract    │          │
│  │ - Risk calc  │  │ - Confidence │  │ - ICD-10     │          │
│  │ - Validation │  │ - Flagging   │  │ - SNOMED CT  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐                            │
│  │  Education   │  │  Confidence  │                            │
│  │  Generator   │  │   Scoring    │                            │
│  │              │  │              │                            │
│  │ - Generate   │  │ - Score calc │                            │
│  │ - Simplify   │  │ - Hallucin.  │                            │
│  │ - Reading lvl│  │ - Validation │                            │
│  └──────────────┘  └──────────────┘                            │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│                    Integration Layer                             │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Bedrock Client                                            │ │
│  │  - Model invocation                                        │ │
│  │  - Retry logic                                             │ │
│  │  - Timeout handling                                        │ │
│  │  - Error management                                        │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────┬───────────────────────────────────────┘
                           │ AWS SDK (Boto3)
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│                    AWS Services Layer                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  AWS Bedrock                                               │ │
│  │  - Amazon Nova Pro Model                                   │ │
│  │  - Text generation                                         │ │
│  │  - Medical NLP                                             │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  AWS IAM                                                   │ │
│  │  - Role-based authentication                               │ │
│  │  - Policy management                                       │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  AWS CloudWatch                                            │ │
│  │  - Logging                                                 │ │
│  │  - Monitoring                                              │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

---

## 2. Component Details

### 2.1 Frontend Components

#### Dashboard Component
- **Purpose**: System overview and navigation
- **Features**: Quick stats, recent activity, navigation
- **Technology**: React functional component

#### Process Note Component
- **Purpose**: Clinical note input and processing
- **Features**: Text input, validation, submission, progress tracking
- **State Management**: React hooks (useState, useEffect)

#### Results Component
- **Purpose**: Display processing results
- **Features**: Summary display, terminology view, confidence scores
- **Data Flow**: Receives data from API, formats for display

#### Patient Education Component
- **Purpose**: Generate and display patient education
- **Features**: Topic input, content generation, reading level display
- **Integration**: Calls education API endpoint

#### Audit Log Component
- **Purpose**: Compliance audit trail
- **Features**: Log viewing, filtering, export
- **Data Source**: Audit API endpoint

### 2.2 Backend Components

#### API Layer (`app/api/`)
- **main.py**: FastAPI application, endpoints, middleware
- **schemas.py**: Pydantic models for request/response validation

#### Core Services (`app/core/`)
- **privacy_guardian.py**: PII detection and validation
- **summarizer.py**: Clinical note summarization
- **terminology_mapper.py**: Medical term extraction and coding
- **education_generator.py**: Patient education content generation
- **confidence_scoring.py**: AI output confidence assessment

#### Services (`app/services/`)
- **bedrock_client.py**: AWS Bedrock integration

#### Models (`app/models/`)
- **data_models.py**: Data models and enums

---

## 3. Data Flow Diagrams

### 3.1 Clinical Note Processing Flow

```
┌─────────┐
│  User   │
└────┬────┘
     │ 1. Enter clinical note
     ▼
┌─────────────────┐
│   Frontend      │
│  Process Note   │
└────┬────────────┘
     │ 2. POST /process
     ▼
┌─────────────────┐
│   Backend API   │
│  /process       │
└────┬────────────┘
     │ 3. Validate request
     ▼
┌─────────────────┐
│ Privacy Guardian│
│  validate()     │
└────┬────────────┘
     │ 4. Check PII
     ├─ If invalid → Return error
     │
     │ 5. If valid
     ▼
┌─────────────────┐
│  Summarizer     │
│  summarize()    │
└────┬────────────┘
     │ 6. Call Bedrock
     ▼
┌─────────────────┐
│ Bedrock Client  │
│  invoke_model() │
└────┬────────────┘
     │ 7. AI processing
     ▼
┌─────────────────┐
│  AWS Bedrock    │
│  Nova Pro Model │
└────┬────────────┘
     │ 8. Return summary
     ▼
┌─────────────────┐
│ Terminology     │
│  extract_terms()│
└────┬────────────┘
     │ 9. Extract & map terms
     ▼
┌─────────────────┐
│ Confidence      │
│  score_output() │
└────┬────────────┘
     │ 10. Calculate confidence
     ▼
┌─────────────────┐
│  Backend API    │
│  Format response│
└────┬────────────┘
     │ 11. Return JSON
     ▼
┌─────────────────┐
│   Frontend      │
│  Display results│
└────┬────────────┘
     │ 12. Show to user
     ▼
┌─────────┐
│  User   │
└─────────┘
```

### 3.2 Privacy Validation Flow

```
Input Text
    │
    ▼
┌─────────────────────┐
│ Privacy Guardian    │
│                     │
│ 1. Detect PII       │
│    - Names          │
│    - Dates          │
│    - IDs            │
│    - Addresses      │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Calculate Risk      │
│ - Count identifiers │
│ - Assess severity   │
└──────┬──────────────┘
       │
       ├─ High Risk → Reject
       │
       ├─ Medium Risk → Warn
       │
       └─ Low/None → Accept
              │
              ▼
       Continue Processing
```

---

## 4. API Design

### 4.1 REST API Endpoints

#### Health Check
```
GET /health
Response: {
  "status": "healthy",
  "version": "0.1.0",
  "timestamp": "2026-03-07T..."
}
```

#### Privacy Validation
```
POST /validate
Request: {
  "clinical_text": "string",
  "user_id": "string"
}
Response: {
  "is_valid": boolean,
  "risk_level": "none|low|medium|high",
  "rejection_reason": "string|null",
  "detected_identifiers_count": number
}
```

#### Clinical Note Processing
```
POST /process
Request: {
  "clinical_note": "string",
  "user_id": "string",
  "include_summary": boolean,
  "include_terminology": boolean,
  "include_education": boolean,
  "education_topic": "string|null"
}
Response: {
  "request_id": "string",
  "summary": {...},
  "terminology": {...},
  "patient_education": {...},
  "confidence_score": number,
  "high_review_flags": [...],
  "requires_approval": boolean
}
```

---

## 5. Security Architecture

### 5.1 Security Layers

```
┌─────────────────────────────────────┐
│  Network Security                   │
│  - HTTPS/TLS                        │
│  - Security Groups                  │
│  - Firewall Rules                   │
└─────────────────┬───────────────────┘
                  │
                  ▼
┌─────────────────────────────────────┐
│  Application Security               │
│  - Input Validation                 │
│  - CORS Configuration               │
│  - Rate Limiting (future)           │
└─────────────────┬───────────────────┘
                  │
                  ▼
┌─────────────────────────────────────┐
│  Data Security                      │
│  - PII Detection                    │
│  - Privacy Validation               │
│  - No Data Persistence              │
└─────────────────┬───────────────────┘
                  │
                  ▼
┌─────────────────────────────────────┐
│  AWS Security                       │
│  - IAM Roles                        │
│  - Least Privilege                  │
│  - Audit Logging                    │
└─────────────────────────────────────┘
```

### 5.2 Authentication & Authorization

- **Frontend to Backend**: No authentication (demo)
- **Backend to AWS**: IAM role-based authentication
- **IAM Role**: ClinicalDocEC2Role
- **Permissions**: Bedrock access, CloudWatch logs

---

## 6. Performance Considerations

### 6.1 Response Time Targets

| Operation | Target | Actual |
|-----------|--------|--------|
| Health Check | <1s | 0.3-0.6s |
| Privacy Validation | <1s | 0.3-0.6s |
| AI Processing | <30s | 10-15s |
| Patient Education | <30s | 10-15s |

### 6.2 Optimization Strategies

- **Async Processing**: FastAPI async endpoints
- **Connection Pooling**: Reuse HTTP connections
- **Timeout Configuration**: 120s for AI calls
- **Retry Logic**: 3 attempts with backoff
- **Caching**: (Future) Cache common requests

---

## 7. Error Handling

### 7.1 Error Types

1. **Validation Errors** (400): Invalid input
2. **Privacy Errors** (400): PII detected
3. **Processing Errors** (500): AI processing failed
4. **Timeout Errors** (504): Request timeout
5. **Service Errors** (503): External service unavailable

### 7.2 Error Response Format

```json
{
  "detail": "Error message",
  "error_code": "ERROR_CODE",
  "timestamp": "2026-03-07T..."
}
```

---

## 8. Monitoring & Logging

### 8.1 Logging Strategy

- **Application Logs**: Python logging module
- **Access Logs**: Nginx access logs
- **Error Logs**: Nginx error logs, Python exceptions
- **Audit Logs**: Privacy Guardian audit trail
- **AWS Logs**: CloudWatch logs

### 8.2 Monitoring Metrics

- Request count
- Response times
- Error rates
- Bedrock API calls
- System resources (CPU, memory)

---

## 9. Scalability

### 9.1 Current Capacity

- **Concurrent Users**: 10-20
- **Requests/Day**: 1000+
- **AI Calls/Hour**: 100+

### 9.2 Scaling Strategy

**Horizontal Scaling:**
- Add more EC2 instances
- Load balancer distribution
- Session management

**Vertical Scaling:**
- Increase instance size
- More CPU/memory
- Better network bandwidth

---

## 10. References

- [System Level Design](SYSTEM_LEVEL_DESIGN.md)
- [Low-Level Design](LOW_LEVEL_DESIGN.md)
- [Deployment Diagram](../diagrams/DEPLOYMENT_DIAGRAM.md)
- [API Documentation](http://34.197.242.21:8000/docs)
