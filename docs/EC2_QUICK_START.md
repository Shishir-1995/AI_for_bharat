# EC2 Quick Start Guide
## Clinical Documentation Assistant - Fast Deployment

**For detailed instructions, see: [EC2_DEPLOYMENT_GUIDE.md](EC2_DEPLOYMENT_GUIDE.md)**

---

## 🚀 Quick Deployment (30 Minutes)

### Prerequisites
```bash
# Install AWS CLI
brew install awscli  # macOS
# or download from https://aws.amazon.com/cli/

# Configure AWS
aws configure
```

### Step 1: Create IAM Role (2 minutes)
```bash
aws iam create-role --role-name ClinicalDocEC2Role --assume-role-policy-document '{
  "Version": "2012-10-17",
  "Statement": [{"Effect": "Allow","Principal": {"Service": "ec2.amazonaws.com"},"Action": "sts:AssumeRole"}]
}'

aws iam attach-role-policy --role-name ClinicalDocEC2Role --policy-arn arn:aws:iam::aws:policy/AmazonBedrockFullAccess
aws iam attach-role-policy --role-name ClinicalDocEC2Role --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess
aws iam attach-role-policy --role-name ClinicalDocEC2Role --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess

aws iam create-instance-profile --instance-profile-name ClinicalDocEC2Profile
aws iam add-role-to-instance-profile --instance-profile-name ClinicalDocEC2Profile --role-name ClinicalDocEC2Role
```

### Step 2: Create Key Pair (1 minute)
```bash
aws ec2 create-key-pair --key-name clinical-doc-key --query 'KeyMaterial' --output text > clinical-doc-key.pem
chmod 400 clinical-doc-key.pem
```

### Step 3: Launch Instances (3 minutes)
```bash
# Backend
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t3.medium \
  --key-name clinical-doc-key \
  --iam-instance-profile Name=ClinicalDocEC2Profile \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=clinical-doc-backend}]'

# Frontend
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t3.small \
  --key-name clinical-doc-key \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=clinical-doc-frontend}]'

# Get IPs
aws ec2 describe-instances --filters "Name=tag:Name,Values=clinical-doc-backend" --query 'Reservations[0].Instances[0].PublicIpAddress'
aws ec2 describe-instances --filters "Name=tag:Name,Values=clinical-doc-frontend" --query 'Reservations[0].Instances[0].PublicIpAddress'
```

### Step 4: Deploy Backend (10 minutes)
```bash
# SSH into backend
ssh -i clinical-doc-key.pem ubuntu@<BACKEND_IP>

# Quick setup
sudo apt update && sudo apt install -y python3.9 python3.9-venv python3-pip nginx git
sudo mkdir -p /opt/clinical-doc && sudo chown ubuntu:ubuntu /opt/clinical-doc
cd /opt/clinical-doc

# Clone repo (or upload files)
git clone https://github.com/your-repo/clinical-documentation-assistant.git .

# Setup Python
python3.9 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure
cat > .env << 'EOF'
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
API_HOST=0.0.0.0
API_PORT=8000
EOF

# Install Gunicorn
pip install gunicorn uvicorn[standard]

# Create systemd service
sudo tee /etc/systemd/system/clinical-doc-backend.service << 'EOF'
[Unit]
Description=Clinical Documentation Backend
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/opt/clinical-doc
Environment="PATH=/opt/clinical-doc/venv/bin"
EnvironmentFile=/opt/clinical-doc/.env
ExecStart=/opt/clinical-doc/venv/bin/gunicorn -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000 app.api.main:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable clinical-doc-backend
sudo systemctl start clinical-doc-backend

# Configure Nginx
sudo tee /etc/nginx/sites-available/default << 'EOF'
server {
    listen 80;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
    }
}
EOF

sudo systemctl restart nginx
```

### Step 5: Deploy Frontend (10 minutes)
```bash
# SSH into frontend
ssh -i clinical-doc-key.pem ubuntu@<FRONTEND_IP>

# Quick setup
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs nginx git
sudo mkdir -p /opt/clinical-doc-frontend && sudo chown ubuntu:ubuntu /opt/clinical-doc-frontend
cd /opt/clinical-doc-frontend

# Clone repo
git clone https://github.com/your-repo/clinical-documentation-assistant.git .
cd frontend

# Configure
cat > .env << 'EOF'
VITE_API_BASE_URL=http://<BACKEND_IP>
EOF

# Build
npm install
npm run build

# Configure Nginx
sudo tee /etc/nginx/sites-available/default << 'EOF'
server {
    listen 80;
    root /opt/clinical-doc-frontend/frontend/dist;
    index index.html;
    location / {
        try_files $uri $uri/ /index.html;
    }
}
EOF

sudo systemctl restart nginx
```

### Step 6: Test (2 minutes)
```bash
# Test backend
curl http://<BACKEND_IP>/health

# Test frontend
curl http://<FRONTEND_IP>/

# Open in browser
open http://<FRONTEND_IP>
```

---

## 🔧 Common Commands

### Backend
```bash
# View logs
sudo journalctl -u clinical-doc-backend -f

# Restart service
sudo systemctl restart clinical-doc-backend

# Check status
sudo systemctl status clinical-doc-backend
```

### Frontend
```bash
# Rebuild
cd /opt/clinical-doc-frontend/frontend
npm run build
sudo systemctl restart nginx

# View logs
sudo tail -f /var/log/nginx/error.log
```

### Database
```bash
# Create DynamoDB table
aws dynamodb create-table \
  --table-name clinical-doc-data \
  --attribute-definitions AttributeName=id,AttributeType=S \
  --key-schema AttributeName=id,KeyType=HASH \
  --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5
```

---

## 🆘 Quick Troubleshooting

### Backend not responding
```bash
sudo systemctl restart clinical-doc-backend
sudo systemctl restart nginx
```

### Frontend not loading
```bash
cd /opt/clinical-doc-frontend/frontend
npm run build
sudo systemctl restart nginx
```

### Check logs
```bash
# Backend
sudo journalctl -u clinical-doc-backend -n 50

# Nginx
sudo tail -f /var/log/nginx/error.log
```

---

## 📚 Full Documentation

For complete step-by-step instructions, see:
- **[EC2_DEPLOYMENT_GUIDE.md](EC2_DEPLOYMENT_GUIDE.md)** - Complete deployment guide
- **[AWS_INTEGRATION.md](AWS_INTEGRATION.md)** - AWS services integration
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - General deployment options

---

**Quick Start Version**: 1.0.0  
**Team**: Bharat_One  
**Leader**: Shishir Kumar Padhan

