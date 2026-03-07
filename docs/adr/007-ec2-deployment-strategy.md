# ADR-007: Use EC2 for Deployment

**Status:** Accepted  
**Date:** 2026-03-02  
**Deciders:** Development Team, DevOps Team  
**Technical Story:** Deployment strategy for Clinical Documentation Assistant

## Context

The Clinical Documentation Assistant requires a deployment strategy that supports both frontend and backend services, integrates with AWS Bedrock, provides reliable uptime, and allows for easy management and updates. We need to choose between various AWS deployment options including EC2, ECS, Lambda, and Elastic Beanstalk.

## Decision Drivers

- Need for persistent backend service
- Integration with AWS Bedrock requiring IAM roles
- Cost optimization for development/testing phase
- Flexibility for configuration and debugging
- Simple deployment and management
- Support for both frontend and backend
- Ability to SSH for troubleshooting

## Considered Options

- EC2 instances with systemd services
- AWS Lambda with API Gateway
- ECS (Elastic Container Service) with Fargate
- AWS Elastic Beanstalk
- AWS App Runner

## Decision Outcome

**Chosen option:** "EC2 instances with systemd services"

Deploy frontend and backend on separate EC2 instances with systemd for service management. This provides full control, easy debugging, and straightforward integration with AWS services while maintaining cost efficiency.

### Positive Consequences

- Full control over server configuration
- Easy SSH access for debugging
- Simple systemd service management
- Straightforward IAM role attachment
- Predictable costs with on-demand instances
- No cold start issues
- Easy to update and rollback
- Direct integration with AWS Bedrock via IAM role

### Negative Consequences

- Manual scaling required
- Need to manage OS updates and security patches
- Higher operational overhead compared to serverless
- Requires monitoring and health checks
- Single point of failure without load balancing

## Pros and Cons of the Options

### EC2 instances with systemd

- **Good:** Full control and flexibility
- **Good:** Easy debugging with SSH access
- **Good:** Simple IAM role integration
- **Good:** No cold starts
- **Good:** Predictable performance
- **Good:** Cost-effective for persistent workloads
- **Bad:** Manual scaling
- **Bad:** OS maintenance required
- **Bad:** Higher operational overhead

### AWS Lambda with API Gateway

- **Good:** Automatic scaling
- **Good:** Pay per request
- **Good:** No server management
- **Bad:** Cold start latency (critical for AI processing)
- **Bad:** 15-minute timeout limit
- **Bad:** Complex debugging
- **Bad:** Limited control over environment

### ECS with Fargate

- **Good:** Container orchestration
- **Good:** Automatic scaling
- **Good:** No server management
- **Bad:** Higher cost than EC2
- **Bad:** More complex setup
- **Bad:** Overkill for simple deployment

### AWS Elastic Beanstalk

- **Good:** Managed platform
- **Good:** Easy deployment
- **Good:** Automatic scaling
- **Bad:** Less control over configuration
- **Bad:** Can be more expensive
- **Bad:** Abstraction can complicate debugging

### AWS App Runner

- **Good:** Simple container deployment
- **Good:** Automatic scaling
- **Bad:** Limited customization
- **Bad:** Newer service with less maturity
- **Bad:** Higher cost for persistent workloads

## Implementation Details

### Architecture

**Backend EC2 Instance:**
- Instance Type: t2.medium (or t3.medium)
- OS: Ubuntu 22.04 LTS
- Service: systemd (clinical-doc-backend)
- Port: 8000
- Elastic IP: Attached for stable endpoint

**Frontend EC2 Instance:**
- Instance Type: t2.micro (or t3.micro)
- OS: Ubuntu 22.04 LTS
- Service: systemd (clinical-doc-frontend)
- Port: 80
- Elastic IP: Attached for stable access

### IAM Configuration

**IAM Role:** ClinicalDocEC2Role

**Permissions:**
- Bedrock: Full access for AI processing
- CloudWatch: Logs and metrics
- S3: Optional for data storage
- DynamoDB: Optional for audit logs

### Service Management

**Systemd Service (Backend):**
```ini
[Unit]
Description=Clinical Documentation Backend
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/clinical-doc-backend
ExecStart=/home/ubuntu/clinical-doc-backend/venv/bin/uvicorn app.api.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

**Systemd Service (Frontend):**
```ini
[Unit]
Description=Clinical Documentation Frontend
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/clinical-doc-frontend
ExecStart=/usr/bin/npx serve -s dist -l 80
Restart=always

[Install]
WantedBy=multi-user.target
```

### Deployment Process

1. Launch EC2 instances
2. Attach IAM role
3. Install dependencies
4. Clone/upload application code
5. Configure systemd services
6. Start services
7. Attach Elastic IPs
8. Configure security groups

### Security Groups

**Backend Security Group:**
- Port 8000: Open to frontend IP
- Port 22: SSH access (restricted IP)

**Frontend Security Group:**
- Port 80: Open to internet (0.0.0.0/0)
- Port 22: SSH access (restricted IP)

## Cost Analysis

**Monthly Costs (Estimated):**
- Backend EC2 (t2.medium): ~$30/month
- Frontend EC2 (t2.micro): ~$8/month
- Elastic IPs (2): Free when attached
- Data transfer: ~$5-10/month
- **Total: ~$43-48/month**

**Compared to alternatives:**
- Lambda: Variable, potentially higher for persistent load
- ECS Fargate: ~$60-80/month for similar capacity
- Elastic Beanstalk: ~$50-70/month

## Monitoring and Maintenance

**CloudWatch Monitoring:**
- CPU utilization
- Memory usage
- Network traffic
- Disk usage
- Application logs

**Maintenance Tasks:**
- OS security updates (monthly)
- Application updates (as needed)
- Log rotation
- Backup configuration
- Health checks

## Scaling Strategy

**Vertical Scaling:**
- Upgrade instance types as needed
- t2.medium → t2.large → t2.xlarge

**Horizontal Scaling (Future):**
- Add Application Load Balancer
- Deploy multiple backend instances
- Implement auto-scaling groups

## Links

- [EC2 Instance Types](https://aws.amazon.com/ec2/instance-types/)
- [Systemd Documentation](https://systemd.io/)
- [AWS IAM Roles for EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)
- Related: [ADR-001: AWS Bedrock for AI](001-use-aws-bedrock-for-ai.md)

## Notes

EC2 deployment provides the right balance of control, cost, and simplicity for the current phase of the project. As the application scales, we can migrate to more sophisticated deployment strategies like ECS or implement auto-scaling with load balancers.

The decision prioritizes:
1. Development velocity (easy debugging)
2. Cost efficiency (predictable costs)
3. Operational simplicity (straightforward management)
4. Integration ease (direct IAM role attachment)

Future considerations:
- Implement auto-scaling when traffic increases
- Add load balancer for high availability
- Consider containerization with ECS
- Implement blue-green deployments
- Add CDN for frontend assets

