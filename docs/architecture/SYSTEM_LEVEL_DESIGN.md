# System Level Design (SLD)

**Clinical Documentation Assistant**  
**Version:** 1.0.0  
**Date:** March 7, 2026

---

## 1. System Overview

The Clinical Documentation Assistant is an AI-powered web application that helps healthcare professionals process clinical notes with privacy-first design. The system uses AWS Bedrock for AI capabilities and is deployed on AWS infrastructure.

### 1.1 System Purpose

- Process clinical notes with AI-powered summarization
- Extract medical terminology and map to standard codes (ICD-10, SNOMED CT)
- Generate patient-friendly educational materials
- Ensure privacy compliance through PII detection
- Provide confidence scoring for AI outputs
- Maintain audit trails for compliance

### 1.2 System Scope

**In Scope:**
- Clinical note processing and summarization
- Medical terminology extraction
- Patient education generation
- Privacy validation (PII detection)
- Confidence scoring
- Audit logging
- Web-based user interface

**Out of Scope:**
- Electronic Health Record (EHR) integration
- Real patient data storage
- Billing and insurance processing
- Prescription management
- Direct patient communication

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Internet/Users                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  React Frontend (Port 80)                            │  │
│  │  - Dashboard, Process Note, Results, Education       │  │
│  │  - Nginx Web Server                                  │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST API
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  FastAPI Backend (Port 8000)                         │  │
│  │  - API Endpoints                                     │  │
│  │  - Business Logic                                    │  │
│  │  - Request Validation                                │  │
│  │  - Gunicorn + Uvicorn Workers                        │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Service Layer                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Privacy    │  │ Summarizer   │  │ Terminology  │     │
│  │   Guardian   │  │              │  │   Mapper     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐                       │
│  │  Education   │  │  Confidence  │                       │
│  │  Generator   │  │   Scoring    │                       │
│  └──────────────┘  └──────────────┘                       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    External Services                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  AWS Bedrock (AI/ML)                                 │  │
│  │  - Amazon Nova Pro Model                             │  │
│  │  - Text Generation                                   │  │
│  │  - Medical NLP                                       │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 System Components

#### 2.2.1 Frontend (Presentation Layer)
- **Technology**: React 18, TypeScript, Vite
- **Deployment**: Nginx on EC2 (44.198.77.89)
- **Responsibilities**:
  - User interface rendering
  - Form validation
  - API communication
  - State management
  - Error handling

#### 2.2.2 Backend (Application Layer)
- **Technology**: Python 3.9+, FastAPI, Gunicorn
- **Deployment**: Systemd service on EC2 (34.197.242.21:8000)
- **Responsibilities**:
  - API endpoint management
  - Request validation
  - Business logic orchestration
  - Response formatting
  - Error handling

#### 2.2.3 Core Services (Service Layer)
- **Privacy Guardian**: PII detection and validation
- **Summarizer**: Clinical note summarization
- **Terminology Mapper**: Medical term extraction and coding
- **Education Generator**: Patient education content
- **Confidence Scorer**: AI output confidence assessment

#### 2.2.4 External Services
- **AWS Bedrock**: AI/ML processing
- **IAM**: Authentication and authorization
- **CloudWatch**: Logging and monitoring

---

## 3. System Interfaces

### 3.1 User Interfaces

#### 3.1.1 Web Application
- **URL**: http://44.198.77.89
- **Pages**:
  - Dashboard: System overview and quick actions
  - Process Note: Clinical note input and processing
  - Results: Processing results display
  - Patient Education: Education material generation
  - Audit Log: Compliance audit trail

### 3.2 API Interfaces

#### 3.2.1 REST API
- **Base URL**: http://34.197.242.21:8000
- **Format**: JSON
- **Authentication**: IAM role-based (for AWS services)
- **Endpoints**:
  - `GET /health` - Health check
  - `POST /validate` - Privacy validation
  - `POST /process` - Clinical note processing
  - `POST /review/approve` - Approval workflow
  - `GET /audit/{request_id}` - Audit log retrieval

### 3.3 External Interfaces

#### 3.3.1 AWS Bedrock API
- **Protocol**: HTTPS
- **Authentication**: AWS IAM
- **Model**: amazon.nova-pro-v1:0
- **Timeout**: 120 seconds
- **Retry**: 3 attempts with adaptive backoff

---

## 4. Data Flow

### 4.1 Clinical Note Processing Flow

```
User → Frontend → Backend → Privacy Guardian → Bedrock → Backend → Frontend → User
  │       │          │              │              │         │         │        │
  │       │          │              │              │         │         │        │
  1       2          3              4              5         6         7        8

1. User enters clinical note
2. Frontend sends to backend API
3. Backend validates request
4. Privacy Guardian checks for PII
5. Bedrock processes with AI
6. Backend formats response
7. Frontend receives results
8. User views processed note
```

### 4.2 Data Processing Steps

1. **Input Validation**
   - Check required fields
   - Validate data types
   - Sanitize input

2. **Privacy Validation**
   - Detect PII (names, dates, IDs)
   - Calculate risk level
   - Reject if high risk

3. **AI Processing**
   - Send to Bedrock API
   - Generate summary
   - Extract terminology
   - Create education content

4. **Post-Processing**
   - Calculate confidence scores
   - Map terminology to codes
   - Format response
   - Log audit trail

5. **Response Delivery**
   - Return JSON response
   - Include metadata
   - Provide disclaimers

---

## 5. System Characteristics

### 5.1 Performance

- **Response Time**:
  - Health check: <1 second
  - Privacy validation: <1 second
  - AI processing: 10-15 seconds
  - Patient education: 10-15 seconds

- **Throughput**:
  - Concurrent requests: 5+ simultaneous
  - Daily capacity: 1000+ requests

- **Scalability**:
  - Horizontal: Add more EC2 instances
  - Vertical: Increase instance size

### 5.2 Reliability

- **Availability**: 99.9% uptime target
- **Error Handling**: Graceful degradation
- **Retry Logic**: 3 attempts for transient failures
- **Timeout Management**: 120-second timeout for AI calls

### 5.3 Security

- **Data Encryption**: TLS in transit
- **Authentication**: IAM role-based
- **Authorization**: Least privilege principle
- **PII Protection**: Privacy Guardian validation
- **Audit Logging**: Complete audit trail

### 5.4 Maintainability

- **Code Quality**: Type hints, docstrings
- **Testing**: Unit, integration, E2E tests
- **Documentation**: Comprehensive docs
- **Monitoring**: CloudWatch integration
- **Deployment**: Automated scripts

---

## 6. System Constraints

### 6.1 Technical Constraints

- **AWS Region**: us-east-1 (Bedrock availability)
- **Python Version**: 3.9+ required
- **Node Version**: 18+ required
- **Browser Support**: Modern browsers (Chrome, Firefox, Safari)

### 6.2 Business Constraints

- **Synthetic Data Only**: No real patient data
- **Demo Purpose**: Educational/demonstration use
- **Compliance**: HIPAA-aware design (not certified)

### 6.3 Operational Constraints

- **Bedrock Limits**: API rate limits apply
- **Cost**: Pay-per-use pricing
- **Network**: Internet connectivity required

---

## 7. System Dependencies

### 7.1 External Dependencies

- **AWS Bedrock**: AI processing
- **AWS IAM**: Authentication
- **AWS EC2**: Hosting infrastructure
- **Internet**: Network connectivity

### 7.2 Internal Dependencies

- **Python Libraries**: FastAPI, Boto3, Pydantic
- **Node Packages**: React, Axios, TypeScript
- **System Services**: Nginx, Systemd, Gunicorn

---

## 8. Deployment Architecture

### 8.1 Production Environment

```
┌─────────────────────────────────────────────────────────┐
│                    AWS Cloud (us-east-1)                │
│                                                         │
│  ┌─────────────────┐         ┌─────────────────┐      │
│  │  Frontend EC2   │         │  Backend EC2    │      │
│  │  44.198.77.89   │         │  34.197.242.21  │      │
│  │  - Nginx        │         │  - FastAPI      │      │
│  │  - React App    │◄───────►│  - Gunicorn     │      │
│  └─────────────────┘         └────────┬────────┘      │
│                                        │               │
│                                        ▼               │
│                              ┌─────────────────┐      │
│                              │  AWS Bedrock    │      │
│                              │  Nova Pro Model │      │
│                              └─────────────────┘      │
│                                                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  IAM Role: ClinicalDocEC2Role                   │  │
│  │  - Bedrock access                               │  │
│  │  - CloudWatch logs                              │  │
│  └─────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 8.2 Network Configuration

- **Frontend**: Public IP with Elastic IP
- **Backend**: Public IP with Elastic IP
- **Security Groups**: HTTP/HTTPS access
- **CORS**: Configured for cross-origin requests

---

## 9. Future Enhancements

### 9.1 Planned Features

- EHR integration capabilities
- Advanced analytics dashboard
- Multi-language support
- Voice input for clinical notes
- Mobile application

### 9.2 Scalability Improvements

- Load balancer for multiple instances
- Database for persistent storage
- Caching layer (Redis)
- CDN for static assets
- Auto-scaling groups

---

## 10. References

- [High-Level Design](HIGH_LEVEL_DESIGN.md)
- [Low-Level Design](LOW_LEVEL_DESIGN.md)
- [Deployment Diagram](../diagrams/DEPLOYMENT_DIAGRAM.md)
- [Network Diagram](../diagrams/NETWORK_DIAGRAM.md)
- [ADR Index](../adr/README.md)
