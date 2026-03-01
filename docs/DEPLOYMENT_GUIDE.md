# Deployment Guide - Clinical Documentation Assistant

Complete guide for deploying the Clinical Documentation Assistant to AWS.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Architecture Overview](#architecture-overview)
3. [Deployment Options](#deployment-options)
4. [Step-by-Step Deployment](#step-by-step-deployment)
5. [Configuration](#configuration)
6. [Monitoring](#monitoring)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Tools
- AWS CLI v2
- Node.js 18+
- Python 3.9+
- Docker (optional)
- Terraform or AWS CDK (optional)

### AWS Account Setup
1. AWS Account with admin access
2. AWS CLI configured: `aws configure`
3. Bedrock access enabled in your region
4. Sign AWS BAA for HIPAA compliance

### Cost Estimate
- **Development**: $50-100/month
- **Production (low traffic)**: $100-200/month
- **Production (high traffic)**: $500-1000/month

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         Internet                             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   Route 53 (DNS)     │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   CloudFront (CDN)   │
              └──────────┬───────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌─────────────────┐           ┌─────────────────┐
│  S3 (Frontend)  │           │  API Gateway    │
│  React App      │           │  REST API       │
└─────────────────┘           └────────┬────────┘
                                       │
                    ┌──────────────────┼──────────────────┐
                    │                  │                  │
                    ▼                  ▼                  ▼
          ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
          │  Lambda         │ │  Lambda         │ │  Lambda         │
          │  (Validate)     │ │  (Process)      │ │  (Approve)      │
          └────────┬────────┘ └────────┬────────┘ └────────┬────────┘
                   │                   │                   │
                   └───────────────────┴───────────────────┘
                                       │
                    ┌──────────────────┼──────────────────┐
                    │                  │                  │
                    ▼                  ▼                  ▼
          ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
          │  DynamoDB       │ │  S3 (Data)      │ │  Bedrock        │
          │  (Database)     │ │  (Storage)      │ │  (AI)           │
          └─────────────────┘ └─────────────────┘ └─────────────────┘
                                       │
                                       ▼
                            ┌─────────────────┐
                            │  CloudWatch     │
                            │  (Monitoring)   │
                            └─────────────────┘
```

---

## Deployment Options

### Option 1: Serverless (Recommended)

**Best For**: Most use cases, cost-effective, auto-scaling

**Components**:
- Frontend: S3 + CloudFront
- Backend: Lambda + API Gateway
- Database: DynamoDB
- AI: Bedrock
- Auth: Cognito

**Pros**:
- ✅ Lowest cost for variable traffic
- ✅ Zero server management
- ✅ Auto-scaling
- ✅ High availability

**Cons**:
- ❌ Cold start latency
- ❌ 15-minute Lambda timeout

### Option 2: Container-based (ECS Fargate)

**Best For**: Long-running processes, WebSockets, consistent traffic

**Components**:
- Frontend: S3 + CloudFront
- Backend: ECS Fargate + ALB
- Database: DynamoDB
- AI: Bedrock
- Auth: Cognito

**Pros**:
- ✅ No cold starts
- ✅ Full control over runtime
- ✅ Better for long processes

**Cons**:
- ❌ Higher cost
- ❌ More management overhead

### Option 3: EC2-based

**Best For**: Custom requirements, cost optimization for steady traffic

**Components**:
- Frontend: S3 + CloudFront
- Backend: EC2 + ALB
- Database: DynamoDB or RDS
- AI: Bedrock
- Auth: Cognito

**Pros**:
- ✅ Full control
- ✅ Cost-effective for steady traffic

**Cons**:
- ❌ Most management overhead
- ❌ Manual scaling

---

## Step-by-Step Deployment

### Phase 1: Backend Infrastructure

#### 1.1 Create DynamoDB Tables

```bash
# Processing Requests Table
aws dynamodb create-table \
  --table-name ProcessingRequests \
  --attribute-definitions \
    AttributeName=request_id,AttributeType=S \
    AttributeName=timestamp,AttributeType=N \
  --key-schema \
    AttributeName=request_id,KeyType=HASH \
    AttributeName=timestamp,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --region us-east-1

# Audit Log Table
aws dynamodb create-table \
  --table-name AuditLog \
  --attribute-definitions \
    AttributeName=log_id,AttributeType=S \
    AttributeName=timestamp,AttributeType=N \
  --key-schema \
    AttributeName=log_id,KeyType=HASH \
    AttributeName=timestamp,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --region us-east-1
```

#### 1.2 Create S3 Buckets

```bash
# Data bucket
aws s3 mb s3://clinical-doc-data-${AWS_ACCOUNT_ID} --region us-east-1

# Enable encryption
aws s3api put-bucket-encryption \
  --bucket clinical-doc-data-${AWS_ACCOUNT_ID} \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket clinical-doc-data-${AWS_ACCOUNT_ID} \
  --versioning-configuration Status=Enabled
```

#### 1.3 Create IAM Role for Lambda

```bash
# Create trust policy
cat > lambda-trust-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "lambda.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}
EOF

# Create role
aws iam create-role \
  --role-name ClinicalDocLambdaRole \
  --assume-role-policy-document file://lambda-trust-policy.json

# Attach policies
aws iam attach-role-policy \
  --role-name ClinicalDocLambdaRole \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

# Create custom policy for Bedrock, DynamoDB, S3
cat > lambda-permissions.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:Query",
        "dynamodb:Scan"
      ],
      "Resource": "arn:aws:dynamodb:us-east-1:*:table/ProcessingRequests"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::clinical-doc-data-*/*"
    }
  ]
}
EOF

aws iam put-role-policy \
  --role-name ClinicalDocLambdaRole \
  --policy-name ClinicalDocPermissions \
  --policy-document file://lambda-permissions.json
```

#### 1.4 Deploy Lambda Functions

```bash
# Package backend code
cd app
pip install -r requirements.txt -t package/
cd package
zip -r ../deployment-package.zip .
cd ..
zip -g deployment-package.zip -r app/

# Create Lambda function
aws lambda create-function \
  --function-name clinical-doc-process \
  --runtime python3.9 \
  --role arn:aws:iam::${AWS_ACCOUNT_ID}:role/ClinicalDocLambdaRole \
  --handler app.api.lambda_handler.handler \
  --zip-file fileb://deployment-package.zip \
  --timeout 300 \
  --memory-size 1024 \
  --environment Variables="{
    AWS_REGION=us-east-1,
    BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0,
    DYNAMODB_TABLE=ProcessingRequests
  }"
```

#### 1.5 Create API Gateway

```bash
# Create REST API
aws apigateway create-rest-api \
  --name clinical-doc-api \
  --description "Clinical Documentation Assistant API" \
  --endpoint-configuration types=REGIONAL

# Get API ID
API_ID=$(aws apigateway get-rest-apis \
  --query "items[?name=='clinical-doc-api'].id" \
  --output text)

# Create resources and methods
# (Use AWS Console or CloudFormation for complex setup)
```

### Phase 2: Authentication

#### 2.1 Create Cognito User Pool

```bash
# Create user pool
aws cognito-idp create-user-pool \
  --pool-name clinical-doc-users \
  --auto-verified-attributes email \
  --mfa-configuration OPTIONAL \
  --policies '{
    "PasswordPolicy": {
      "MinimumLength": 12,
      "RequireUppercase": true,
      "RequireLowercase": true,
      "RequireNumbers": true,
      "RequireSymbols": true
    }
  }'

# Get user pool ID
USER_POOL_ID=$(aws cognito-idp list-user-pools \
  --max-results 10 \
  --query "UserPools[?Name=='clinical-doc-users'].Id" \
  --output text)

# Create app client
aws cognito-idp create-user-pool-client \
  --user-pool-id ${USER_POOL_ID} \
  --client-name clinical-doc-web \
  --no-generate-secret \
  --explicit-auth-flows \
    ALLOW_USER_PASSWORD_AUTH \
    ALLOW_REFRESH_TOKEN_AUTH \
    ALLOW_USER_SRP_AUTH

# Create identity pool
aws cognito-identity create-identity-pool \
  --identity-pool-name clinical_doc_identity \
  --allow-unauthenticated-identities false \
  --cognito-identity-providers \
    ProviderName=cognito-idp.us-east-1.amazonaws.com/${USER_POOL_ID},ClientId=${CLIENT_ID}
```

### Phase 3: Frontend Deployment

#### 3.1 Build Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cat > .env <<EOF
VITE_API_URL=https://${API_ID}.execute-api.us-east-1.amazonaws.com/prod
VITE_AWS_REGION=us-east-1
VITE_AWS_USER_POOL_ID=${USER_POOL_ID}
VITE_AWS_USER_POOL_CLIENT_ID=${CLIENT_ID}
VITE_AWS_IDENTITY_POOL_ID=${IDENTITY_POOL_ID}
EOF

# Build
npm run build
```

#### 3.2 Deploy to S3

```bash
# Create S3 bucket for frontend
aws s3 mb s3://clinical-doc-frontend-${AWS_ACCOUNT_ID}

# Configure as static website
aws s3 website s3://clinical-doc-frontend-${AWS_ACCOUNT_ID} \
  --index-document index.html \
  --error-document index.html

# Upload build
aws s3 sync dist/ s3://clinical-doc-frontend-${AWS_ACCOUNT_ID}

# Set bucket policy for public read
cat > bucket-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "PublicReadGetObject",
    "Effect": "Allow",
    "Principal": "*",
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::clinical-doc-frontend-${AWS_ACCOUNT_ID}/*"
  }]
}
EOF

aws s3api put-bucket-policy \
  --bucket clinical-doc-frontend-${AWS_ACCOUNT_ID} \
  --policy file://bucket-policy.json
```

#### 3.3 Create CloudFront Distribution

```bash
# Create distribution
aws cloudfront create-distribution \
  --origin-domain-name clinical-doc-frontend-${AWS_ACCOUNT_ID}.s3.amazonaws.com \
  --default-root-object index.html

# Get distribution ID
DIST_ID=$(aws cloudfront list-distributions \
  --query "DistributionList.Items[0].Id" \
  --output text)

# Wait for deployment
aws cloudfront wait distribution-deployed \
  --id ${DIST_ID}
```

### Phase 4: Monitoring & Logging

#### 4.1 Enable CloudWatch Logs

```bash
# Create log group
aws logs create-log-group \
  --log-group-name /aws/lambda/clinical-doc-process

# Set retention
aws logs put-retention-policy \
  --log-group-name /aws/lambda/clinical-doc-process \
  --retention-in-days 30
```

#### 4.2 Create CloudWatch Dashboard

```bash
# Create dashboard
aws cloudwatch put-dashboard \
  --dashboard-name ClinicalDocAssistant \
  --dashboard-body file://dashboard.json
```

#### 4.3 Set Up Alarms

```bash
# High error rate alarm
aws cloudwatch put-metric-alarm \
  --alarm-name clinical-doc-high-errors \
  --alarm-description "Alert when error rate is high" \
  --metric-name Errors \
  --namespace AWS/Lambda \
  --statistic Sum \
  --period 300 \
  --threshold 10 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 1

# High latency alarm
aws cloudwatch put-metric-alarm \
  --alarm-name clinical-doc-high-latency \
  --alarm-description "Alert when latency is high" \
  --metric-name Duration \
  --namespace AWS/Lambda \
  --statistic Average \
  --period 300 \
  --threshold 5000 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2
```

---

## Configuration

### Environment Variables

**Backend (.env)**:
```env
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
DYNAMODB_TABLE=ProcessingRequests
S3_BUCKET=clinical-doc-data-${AWS_ACCOUNT_ID}
LOG_LEVEL=INFO
```

**Frontend (.env)**:
```env
VITE_API_URL=https://api.example.com
VITE_AWS_REGION=us-east-1
VITE_AWS_USER_POOL_ID=us-east-1_XXXXXXXXX
VITE_AWS_USER_POOL_CLIENT_ID=XXXXXXXXXXXXXXXXXX
```

### Security Configuration

1. **Enable WAF**:
```bash
aws wafv2 create-web-acl \
  --name clinical-doc-waf \
  --scope REGIONAL \
  --default-action Allow={} \
  --rules file://waf-rules.json
```

2. **Enable CloudTrail**:
```bash
aws cloudtrail create-trail \
  --name clinical-doc-trail \
  --s3-bucket-name clinical-doc-logs-${AWS_ACCOUNT_ID}

aws cloudtrail start-logging \
  --name clinical-doc-trail
```

---

## Monitoring

### Key Metrics to Track

1. **Application Metrics**:
   - Request latency (p50, p95, p99)
   - Error rate
   - Throughput
   - Bedrock token usage

2. **Infrastructure Metrics**:
   - Lambda concurrent executions
   - DynamoDB read/write capacity
   - S3 request rate
   - API Gateway 4xx/5xx errors

3. **Business Metrics**:
   - Summaries generated per day
   - Validation success rate
   - User satisfaction
   - Cost per request

### CloudWatch Insights Queries

**Error Analysis**:
```
fields @timestamp, @message
| filter @message like /ERROR/
| stats count() by bin(5m)
```

**Latency Analysis**:
```
fields @timestamp, @duration
| stats avg(@duration), max(@duration), pct(@duration, 95)
```

---

## Troubleshooting

### Common Issues

#### 1. Lambda Timeout
**Symptom**: 504 Gateway Timeout
**Solution**: 
- Increase Lambda timeout
- Optimize Bedrock prompts
- Use Step Functions for long processes

#### 2. Cold Start Latency
**Symptom**: First request slow
**Solution**:
- Enable provisioned concurrency
- Use Lambda SnapStart
- Implement warming strategy

#### 3. Bedrock Throttling
**Symptom**: Rate limit errors
**Solution**:
- Request quota increase
- Implement exponential backoff
- Use caching

#### 4. High Costs
**Symptom**: Unexpected AWS bill
**Solution**:
- Review CloudWatch metrics
- Optimize Bedrock token usage
- Implement caching
- Use smaller models when appropriate

### Debug Commands

```bash
# View Lambda logs
aws logs tail /aws/lambda/clinical-doc-process --follow

# Check API Gateway logs
aws logs tail /aws/apigateway/clinical-doc-api --follow

# View DynamoDB metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/DynamoDB \
  --metric-name ConsumedReadCapacityUnits \
  --dimensions Name=TableName,Value=ProcessingRequests \
  --start-time 2024-01-01T00:00:00Z \
  --end-time 2024-01-02T00:00:00Z \
  --period 3600 \
  --statistics Sum
```

---

## Rollback Procedure

If deployment fails:

```bash
# Rollback Lambda
aws lambda update-function-code \
  --function-name clinical-doc-process \
  --s3-bucket my-deployment-bucket \
  --s3-key previous-version.zip

# Rollback Frontend
aws s3 sync s3://backup-bucket/ s3://clinical-doc-frontend-${AWS_ACCOUNT_ID}/

# Invalidate CloudFront
aws cloudfront create-invalidation \
  --distribution-id ${DIST_ID} \
  --paths "/*"
```

---

## Next Steps

1. Set up CI/CD pipeline
2. Implement automated testing
3. Configure backup and disaster recovery
4. Set up monitoring alerts
5. Document runbooks
6. Train operations team

---

## Support

For deployment issues:
- AWS Support: https://console.aws.amazon.com/support
- Documentation: /docs
- GitHub Issues: https://github.com/your-repo/issues
