# Deployment Diagram

**Clinical Documentation Assistant**  
**Version:** 1.0.0  
**Date:** March 7, 2026

---

## AWS Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          AWS Cloud (us-east-1)                              │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │                         VPC (Default)                                 │ │
│  │                                                                       │ │
│  │  ┌─────────────────────────────┐  ┌─────────────────────────────┐   │ │
│  │  │  Availability Zone 1        │  │  Availability Zone 2        │   │ │
│  │  │                             │  │                             │   │ │
│  │  │  ┌───────────────────────┐  │  │  ┌───────────────────────┐  │   │ │
│  │  │  │  Frontend EC2         │  │  │  │  Backend EC2          │  │   │ │
│  │  │  │  Instance             │  │  │  │  Instance             │  │   │ │
│  │  │  │                       │  │  │  │                       │  │   │ │
│  │  │  │  ID: i-0d472ad7...    │  │  │  │  ID: i-073ca58a...    │  │   │ │
│  │  │  │  Type: t2.medium      │  │  │  │  Type: t2.medium      │  │   │ │
│  │  │  │  OS: Ubuntu 22.04     │  │  │  │  OS: Ubuntu 22.04     │  │   │ │
│  │  │  │                       │  │  │  │                       │  │   │ │
│  │  │  │  ┌─────────────────┐  │  │  │  │  ┌─────────────────┐  │  │   │ │
│  │  │  │  │  Nginx          │  │  │  │  │  │  Gunicorn       │  │  │   │ │
│  │  │  │  │  Port: 80       │  │  │  │  │  │  + Uvicorn      │  │  │   │ │
│  │  │  │  │                 │  │  │  │  │  │  Port: 8000     │  │  │   │ │
│  │  │  │  │  ┌───────────┐  │  │  │  │  │  │  ┌───────────┐  │  │  │   │ │
│  │  │  │  │  │  React    │  │  │  │  │  │  │  │  FastAPI  │  │  │  │   │ │
│  │  │  │  │  │  App      │  │  │  │  │  │  │  │  App      │  │  │  │   │ │
│  │  │  │  │  │  (Build)  │  │  │  │  │  │  │  │  (Python) │  │  │  │   │ │
│  │  │  │  │  └───────────┘  │  │  │  │  │  │  └───────────┘  │  │  │   │ │
│  │  │  │  └─────────────────┘  │  │  │  │  └─────────────────┘  │  │   │ │
│  │  │  │                       │  │  │  │                       │  │   │ │
│  │  │  │  Elastic IP:          │  │  │  │  Elastic IP:          │  │   │ │
│  │  │  │  44.198.77.89         │  │  │  │  34.197.242.21        │  │   │ │
│  │  │  │  (eipalloc-0f492...)  │  │  │  │  (eipalloc-0d418...)  │  │   │ │
│  │  │  └───────────────────────┘  │  │  └───────────────────────┘  │   │ │
│  │  │                             │  │                             │   │ │
│  │  │  Security Group:            │  │  Security Group:            │   │ │
│  │  │  - HTTP (80)                │  │  - HTTP (8000)              │   │ │
│  │  │  - HTTPS (443)              │  │  - SSH (22)                 │   │ │
│  │  │  - SSH (22)                 │  │                             │   │ │
│  │  └─────────────────────────────┘  └─────────────────────────────┘   │ │
│  │                                                                       │ │
│  │  ┌─────────────────────────────────────────────────────────────────┐ │ │
│  │  │  IAM Role: ClinicalDocEC2Role                                   │ │ │
│  │  │  Attached to: Backend EC2                                       │ │ │
│  │  │  Permissions:                                                   │ │ │
│  │  │  - bedrock:InvokeModel                                          │ │ │
│  │  │  - logs:CreateLogGroup, PutLogEvents                            │ │ │
│  │  └─────────────────────────────────────────────────────────────────┘ │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │  AWS Bedrock                                                          │ │
│  │  ┌─────────────────────────────────────────────────────────────────┐ │ │
│  │  │  Model: amazon.nova-pro-v1:0                                    │ │ │
│  │  │  Region: us-east-1                                              │ │ │
│  │  │  Access: Via IAM Role                                           │ │ │
│  │  └─────────────────────────────────────────────────────────────────┘ │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │  AWS CloudWatch                                                       │ │
│  │  - Application Logs                                                   │ │
│  │  - System Metrics                                                     │ │
│  │  - Error Tracking                                                     │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

                                    ▲
                                    │
                                    │ HTTPS
                                    │
                            ┌───────┴────────┐
                            │   Internet     │
                            │   Users        │
                            └────────────────┘
```

---

## Deployment Components

### 1. Frontend EC2 Instance

**Instance Details:**
- **Instance ID**: i-0d472ad7107bda455
- **Instance Type**: t2.medium
- **OS**: Ubuntu 22.04 LTS
- **Public IP**: 44.198.77.89 (Elastic IP)
- **Region**: us-east-1
- **Availability Zone**: us-east-1a

**Software Stack:**
- **Web Server**: Nginx 1.18+
- **Application**: React 18 (production build)
- **Process Manager**: Systemd
- **SSL/TLS**: Not configured (HTTP only)

**Directory Structure:**
```
/var/www/clinical-doc-frontend/
├── index.html
├── assets/
│   ├── index-*.js
│   └── index-*.css
└── medical-icon.svg
```

**Nginx Configuration:**
```nginx
server {
    listen 80;
    server_name _;
    root /var/www/clinical-doc-frontend;
    index index.html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

### 2. Backend EC2 Instance

**Instance Details:**
- **Instance ID**: i-073ca58a9f65f8838
- **Instance Type**: t2.medium
- **OS**: Ubuntu 22.04 LTS
- **Public IP**: 34.197.242.21 (Elastic IP)
- **Region**: us-east-1
- **Availability Zone**: us-east-1b

**Software Stack:**
- **Application Server**: Gunicorn + Uvicorn workers
- **Framework**: FastAPI
- **Python**: 3.9+
- **Process Manager**: Systemd
- **Service Name**: clinical-doc-backend

**Directory Structure:**
```
/home/ubuntu/clinical-doc-backend/
├── app/
│   ├── api/
│   ├── core/
│   ├── models/
│   └── services/
├── config/
├── tests/
├── requirements.txt
└── .env
```

**Systemd Service:**
```ini
[Unit]
Description=Clinical Documentation Backend
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/clinical-doc-backend
Environment="PATH=/home/ubuntu/clinical-doc-backend/venv/bin"
ExecStart=/home/ubuntu/clinical-doc-backend/venv/bin/gunicorn \
    -w 4 -k uvicorn.workers.UvicornWorker \
    -b 0.0.0.0:8000 app.api.main:app

[Install]
WantedBy=multi-user.target
```

### 3. IAM Role Configuration

**Role Name**: ClinicalDocEC2Role

**Trust Policy:**
```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "ec2.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}
```

**Permissions Policy:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-pro-v1:0"
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:us-east-1:*:*"
    }
  ]
}
```

---

## Network Configuration

### Security Groups

**Frontend Security Group:**
```
Inbound Rules:
- HTTP (80) from 0.0.0.0/0
- HTTPS (443) from 0.0.0.0/0
- SSH (22) from [Admin IP]

Outbound Rules:
- All traffic to 0.0.0.0/0
```

**Backend Security Group:**
```
Inbound Rules:
- HTTP (8000) from 0.0.0.0/0
- SSH (22) from [Admin IP]

Outbound Rules:
- All traffic to 0.0.0.0/0
```

### Elastic IPs

**Frontend:**
- Allocation ID: eipalloc-0f492b7b03d5126d6
- Public IP: 44.198.77.89
- Associated with: i-0d472ad7107bda455

**Backend:**
- Allocation ID: eipalloc-0d418f2e34748b0b3
- Public IP: 34.197.242.21
- Associated with: i-073ca58a9f65f8838

---

## Deployment Process

### 1. Backend Deployment

```bash
# SSH to backend server
ssh -i clinical-doc-key.pem ubuntu@34.197.242.21

# Update code
cd /home/ubuntu/clinical-doc-backend
git pull origin main

# Install dependencies
source venv/bin/activate
pip install -r requirements.txt

# Restart service
sudo systemctl restart clinical-doc-backend
sudo systemctl status clinical-doc-backend
```

### 2. Frontend Deployment

```bash
# Build locally
cd frontend
npm run build

# Deploy to server
scp -i clinical-doc-key.pem -r dist/* \
    ubuntu@44.198.77.89:/var/www/clinical-doc-frontend/

# Restart Nginx
ssh -i clinical-doc-key.pem ubuntu@44.198.77.89 \
    "sudo systemctl restart nginx"
```

### 3. Automated Deployment

```bash
# Deploy both
./deploy_all.sh

# Or individually
./deploy_backend.sh
./deploy_frontend.sh
```

---

## Monitoring & Maintenance

### Health Checks

**Backend:**
```bash
curl http://34.197.242.21:8000/health
```

**Frontend:**
```bash
curl http://44.198.77.89
```

### Log Locations

**Backend Logs:**
```bash
# Application logs
sudo journalctl -u clinical-doc-backend -f

# System logs
/var/log/syslog
```

**Frontend Logs:**
```bash
# Nginx access logs
/var/log/nginx/access.log

# Nginx error logs
/var/log/nginx/error.log
```

### Service Management

**Backend:**
```bash
sudo systemctl start clinical-doc-backend
sudo systemctl stop clinical-doc-backend
sudo systemctl restart clinical-doc-backend
sudo systemctl status clinical-doc-backend
```

**Frontend:**
```bash
sudo systemctl start nginx
sudo systemctl stop nginx
sudo systemctl restart nginx
sudo systemctl status nginx
```

---

## Disaster Recovery

### Backup Strategy

**Code:**
- Git repository (primary backup)
- Regular commits and pushes

**Configuration:**
- `.env` files backed up separately
- Nginx configuration in version control

**Data:**
- No persistent data storage
- Audit logs in CloudWatch

### Recovery Procedure

1. Launch new EC2 instances
2. Attach Elastic IPs
3. Deploy code from repository
4. Configure environment variables
5. Start services
6. Verify health checks

---

## Cost Estimation

**Monthly Costs (Approximate):**

| Resource | Cost |
|----------|------|
| EC2 t2.medium (Frontend) | $30 |
| EC2 t2.medium (Backend) | $30 |
| Elastic IP (2) | $7 |
| Bedrock API calls | Variable |
| Data Transfer | $5-10 |
| **Total** | **~$75-80/month** |

---

## References

- [Deployment Guide](../../documentation/AWS_DEPLOYMENT_SUCCESS.md)
- [Network Diagram](NETWORK_DIAGRAM.md)
- [System Architecture](../architecture/SYSTEM_LEVEL_DESIGN.md)
