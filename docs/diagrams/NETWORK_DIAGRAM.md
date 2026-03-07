# Network Diagram

**Clinical Documentation Assistant**  
**Version:** 1.0.0  
**Date:** March 7, 2026

---

## Network Architecture

```
                            Internet
                               │
                               │
                    ┌──────────┴──────────┐
                    │                     │
                    │   AWS Region        │
                    │   us-east-1         │
                    │                     │
                    └──────────┬──────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        │                      │                      │
   ┌────▼─────┐         ┌─────▼──────┐        ┌─────▼──────┐
   │ Frontend │         │  Backend   │        │  Bedrock   │
   │   EC2    │◄───────►│    EC2     │◄──────►│  Service   │
   └──────────┘         └────────────┘        └────────────┘
   44.198.77.89         34.197.242.21
   Port: 80             Port: 8000
        │                      │                      │
        │                      │                      │
   ┌────▼─────┐         ┌─────▼──────┐        ┌─────▼──────┐
   │ Security │         │  Security  │        │    IAM     │
   │  Group   │         │   Group    │        │   Role     │
   └──────────┘         └────────────┘        └────────────┘
```

---

## Detailed Network Flow

### 1. User to Frontend

```
User Browser
    │
    │ HTTPS/HTTP Request
    │ (Port 80)
    ▼
Internet Gateway
    │
    │
    ▼
Frontend EC2 (44.198.77.89)
    │
    │ Security Group Check
    │ - Allow HTTP (80)
    │ - Allow HTTPS (443)
    ▼
Nginx Web Server
    │
    │ Serve Static Files
    ▼
React Application
```

### 2. Frontend to Backend

```
React App (Frontend)
    │
    │ HTTP REST API
    │ (axios client)
    │ Timeout: 120s
    ▼
Internet
    │
    │ HTTP Request
    │ (Port 8000)
    ▼
Backend EC2 (34.197.242.21)
    │
    │ Security Group Check
    │ - Allow HTTP (8000)
    ▼
Gunicorn + Uvicorn
    │
    │ ASGI Protocol
    ▼
FastAPI Application
```

### 3. Backend to Bedrock

```
FastAPI Application
    │
    │ boto3 SDK
    │ IAM Role Auth
    ▼
AWS SDK (Boto3)
    │
    │ HTTPS
    │ Timeout: 120s
    │ Retry: 3 attempts
    ▼
AWS Bedrock Runtime API
    │
    │ Model Invocation
    ▼
Amazon Nova Pro Model
    │
    │ AI Processing
    │ (10-15 seconds)
    ▼
Response (JSON)
```

---

## Network Topology

### VPC Configuration

```
VPC: Default VPC (us-east-1)
CIDR: 172.31.0.0/16

Subnets:
├── us-east-1a (Frontend)
│   └── CIDR: 172.31.0.0/20
│       └── EC2: i-0d472ad7107bda455
│
└── us-east-1b (Backend)
    └── CIDR: 172.31.16.0/20
        └── EC2: i-073ca58a9f65f8838
```

### Internet Gateway

```
IGW: igw-xxxxxxxx
Attached to: Default VPC
Routes:
- 0.0.0.0/0 → Internet Gateway
```

### Route Tables

```
Main Route Table:
├── Local: 172.31.0.0/16 → local
└── Internet: 0.0.0.0/0 → igw-xxxxxxxx
```

---

## Security Groups

### Frontend Security Group

```
Name: frontend-sg
VPC: Default

Inbound Rules:
┌──────────┬──────┬─────────────┬─────────────┐
│ Type     │ Port │ Source      │ Description │
├──────────┼──────┼─────────────┼─────────────┤
│ HTTP     │ 80   │ 0.0.0.0/0   │ Web traffic │
│ HTTPS    │ 443  │ 0.0.0.0/0   │ Secure web  │
│ SSH      │ 22   │ Admin IP    │ Management  │
└──────────┴──────┴─────────────┴─────────────┘

Outbound Rules:
┌──────────┬──────┬─────────────┬─────────────┐
│ Type     │ Port │ Destination │ Description │
├──────────┼──────┼─────────────┼─────────────┤
│ All      │ All  │ 0.0.0.0/0   │ All traffic │
└──────────┴──────┴─────────────┴─────────────┘
```

### Backend Security Group

```
Name: backend-sg
VPC: Default

Inbound Rules:
┌──────────┬──────┬─────────────┬─────────────┐
│ Type     │ Port │ Source      │ Description │
├──────────┼──────┼─────────────┼─────────────┤
│ HTTP     │ 8000 │ 0.0.0.0/0   │ API traffic │
│ SSH      │ 22   │ Admin IP    │ Management  │
└──────────┴──────┴─────────────┴─────────────┘

Outbound Rules:
┌──────────┬──────┬─────────────┬─────────────┐
│ Type     │ Port │ Destination │ Description │
├──────────┼──────┼─────────────┼─────────────┤
│ All      │ All  │ 0.0.0.0/0   │ All traffic │
└──────────┴──────┴─────────────┴─────────────┘
```

---

## Data Flow Paths

### Path 1: Clinical Note Processing

```
1. User → Frontend (HTTP)
   Protocol: HTTP
   Port: 80
   Latency: <100ms

2. Frontend → Backend (HTTP REST)
   Protocol: HTTP
   Port: 8000
   Timeout: 120s
   Latency: <100ms

3. Backend → Bedrock (HTTPS)
   Protocol: HTTPS
   Service: bedrock-runtime
   Timeout: 120s
   Latency: 10-15s (AI processing)

4. Bedrock → Backend (HTTPS Response)
   Protocol: HTTPS
   Data: JSON response
   Size: 1-5 KB

5. Backend → Frontend (HTTP Response)
   Protocol: HTTP
   Data: JSON response
   Size: 5-20 KB

6. Frontend → User (HTML/JS)
   Protocol: HTTP
   Data: Rendered UI
```

### Path 2: Health Check

```
1. Monitoring → Backend (HTTP)
   GET /health
   Port: 8000
   Frequency: Every 60s
   Timeout: 5s

2. Backend → Response
   Status: 200 OK
   Body: {"status":"healthy"}
   Latency: <500ms
```

---

## Network Performance

### Latency Measurements

| Path | Average | P95 | P99 |
|------|---------|-----|-----|
| User → Frontend | 50ms | 100ms | 200ms |
| Frontend → Backend | 10ms | 20ms | 50ms |
| Backend → Bedrock | 10s | 15s | 20s |
| Total (AI Processing) | 10-15s | 15-20s | 20-25s |

### Bandwidth Usage

| Component | Inbound | Outbound |
|-----------|---------|----------|
| Frontend | 1-5 MB/day | 10-50 MB/day |
| Backend | 5-10 MB/day | 5-10 MB/day |
| Bedrock API | 1-2 MB/day | 1-2 MB/day |

---

## Network Security

### Encryption

**In Transit:**
- Frontend ↔ Backend: HTTP (TLS recommended)
- Backend ↔ Bedrock: HTTPS (TLS 1.2+)
- User ↔ Frontend: HTTP (TLS recommended)

**At Rest:**
- No persistent data storage
- Temporary data in memory only

### Access Control

**IAM Policies:**
```json
{
  "Effect": "Allow",
  "Action": "bedrock:InvokeModel",
  "Resource": "arn:aws:bedrock:us-east-1::foundation-model/*"
}
```

**Security Group Rules:**
- Principle of least privilege
- Only required ports open
- Admin access restricted by IP

---

## Network Monitoring

### CloudWatch Metrics

- Network In/Out
- Request Count
- Error Rate
- Latency

### Alarms

- High error rate (>5%)
- High latency (>30s)
- Instance health check failures

---

## Network Optimization

### Current Optimizations

1. **Connection Pooling**: Reuse HTTP connections
2. **Timeout Configuration**: 120s for AI calls
3. **Retry Logic**: 3 attempts with backoff
4. **Async Processing**: Non-blocking I/O

### Future Optimizations

1. **CDN**: CloudFront for static assets
2. **Load Balancer**: ALB for multiple instances
3. **VPC Endpoints**: Direct Bedrock access
4. **Caching**: ElastiCache for responses

---

## Disaster Recovery

### Network Failover

1. **Elastic IPs**: Quick reassignment
2. **Multi-AZ**: Deploy across zones
3. **Health Checks**: Automatic detection
4. **DNS**: Route 53 for failover

### Recovery Time Objectives

- **RTO**: 15 minutes
- **RPO**: 0 (no data loss, stateless)

---

## References

- [Deployment Diagram](DEPLOYMENT_DIAGRAM.md)
- [System Architecture](../architecture/SYSTEM_LEVEL_DESIGN.md)
- [AWS VPC Documentation](https://docs.aws.amazon.com/vpc/)
