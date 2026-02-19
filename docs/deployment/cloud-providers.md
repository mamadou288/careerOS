# Cloud Providers Deployment Guide

Platform-specific deployment guides for deploying the Django + Nuxt monorepo to major cloud providers. Each guide covers infrastructure setup, configuration, and best practices specific to each platform.

## Table of Contents

- [Overview](#overview)
- [AWS Deployment](#aws-deployment)
  - [Architecture Overview](#aws-architecture-overview)
  - [Prerequisites](#aws-prerequisites)
  - [Step 1: Set Up VPC and Networking](#aws-step-1-set-up-vpc-and-networking)
  - [Step 2: Create RDS PostgreSQL](#aws-step-2-create-rds-postgresql)
  - [Step 3: Create ElastiCache Redis](#aws-step-3-create-elasticache-redis)
  - [Step 4: Deploy with ECS Fargate](#aws-step-4-deploy-with-ecs-fargate)
  - [Step 5: Configure ALB and SSL](#aws-step-5-configure-alb-and-ssl)
  - [Step 6: Set Up S3 for Media Files](#aws-step-6-set-up-s3-for-media-files)
  - [AWS Cost Optimization](#aws-cost-optimization)
- [Google Cloud Platform Deployment](#google-cloud-platform-deployment)
  - [Architecture Overview](#gcp-architecture-overview)
  - [Prerequisites](#gcp-prerequisites)
  - [Step 1: Set Up VPC Network](#gcp-step-1-set-up-vpc-network)
  - [Step 2: Create Cloud SQL PostgreSQL](#gcp-step-2-create-cloud-sql-postgresql)
  - [Step 3: Create Memorystore Redis](#gcp-step-3-create-memorystore-redis)
  - [Step 4: Deploy with Cloud Run](#gcp-step-4-deploy-with-cloud-run)
  - [Step 5: Configure Load Balancer and SSL](#gcp-step-5-configure-load-balancer-and-ssl)
  - [Step 6: Set Up Cloud Storage](#gcp-step-6-set-up-cloud-storage)
  - [GCP Cost Optimization](#gcp-cost-optimization)
- [DigitalOcean Deployment](#digitalocean-deployment)
  - [Architecture Overview](#do-architecture-overview)
  - [Prerequisites](#do-prerequisites)
  - [Step 1: Create Droplet or App Platform](#do-step-1-create-droplet-or-app-platform)
  - [Step 2: Set Up Managed Database](#do-step-2-set-up-managed-database)
  - [Step 3: Set Up Managed Redis](#do-step-3-set-up-managed-redis)
  - [Step 4: Deploy with Docker](#do-step-4-deploy-with-docker)
  - [Step 5: Configure Domain and SSL](#do-step-5-configure-domain-and-ssl)
  - [Step 6: Set Up Spaces for Media](#do-step-6-set-up-spaces-for-media)
  - [DigitalOcean Cost Optimization](#digitalocean-cost-optimization)
- [Comparison: Choosing a Cloud Provider](#comparison-choosing-a-cloud-provider)
- [Related Documentation](#related-documentation)

---

## Overview

This guide provides detailed deployment instructions for three major cloud providers:

| Provider | Best For | Managed Services | Complexity |
|----------|----------|------------------|------------|
| **AWS** | Enterprise, scalability, extensive services | RDS, ElastiCache, ECS/EKS, S3, CloudFront | High |
| **GCP** | Kubernetes, ML/AI workloads, simplicity | Cloud SQL, Memorystore, Cloud Run/GKE | Medium |
| **DigitalOcean** | Startups, simplicity, cost-effectiveness | Managed DB, Managed Redis, App Platform | Low |

### Common Requirements

All deployments require:

- **Domain name** configured with DNS
- **SSL certificate** (Let's Encrypt or provider-managed)
- **Docker images** pushed to a container registry
- **Environment variables** configured for production

### Production Environment Variables

Regardless of cloud provider, configure these essential variables:

```bash
# Core Settings
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=<your-secret-key>
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com

# URLs
BASE_URL=https://api.yourdomain.com/api
NUXT_BASE_URL=https://api.yourdomain.com/api
FRONTEND_URL=https://yourdomain.com

# Database (provider-specific values)
POSTGRESQL_HOST=<managed-db-host>
POSTGRESQL_PORT=5432
POSTGRESQL_DBNAME=<database-name>
POSTGRESQL_USER=<database-user>
POSTGRESQL_PASSWORD=<secure-password>

# Redis (provider-specific values)
REDIS_HOST=<managed-redis-host>
REDIS_PORT=6379
REDIS_PASSWORD=<redis-password>
```

---

## AWS Deployment

### AWS Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                  Route 53                                        │
│                            (DNS Management)                                      │
└────────────────────────────────────┬────────────────────────────────────────────┘
                                     │
┌────────────────────────────────────▼────────────────────────────────────────────┐
│                        CloudFront (CDN - Optional)                               │
│                     Static assets, SSL termination                               │
└────────────────────────────────────┬────────────────────────────────────────────┘
                                     │
┌────────────────────────────────────▼────────────────────────────────────────────┐
│                     Application Load Balancer (ALB)                              │
│                   SSL Certificate (ACM), Health Checks                           │
└───────────────────────┬─────────────────────────────────┬───────────────────────┘
                        │ /api/*                          │ /*
┌───────────────────────▼─────────────────┐  ┌───────────▼────────────────────────┐
│        ECS Service: Backend             │  │      ECS Service: Frontend          │
│   ┌─────────────────────────────────┐   │  │  ┌─────────────────────────────────┐│
│   │  Task: Django + Gunicorn        │   │  │  │  Task: Nuxt Node Server         ││
│   │  (2-4 replicas)                 │   │  │  │  (2-4 replicas)                 ││
│   └─────────────────────────────────┘   │  │  └─────────────────────────────────┘│
│   ┌─────────────────────────────────┐   │  └─────────────────────────────────────┘
│   │  Task: Celery Worker            │   │
│   │  (1-2 replicas)                 │   │
│   └─────────────────────────────────┘   │
│   ┌─────────────────────────────────┐   │
│   │  Task: Celery Beat              │   │
│   │  (1 replica)                    │   │
│   └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
                        │
         ┌──────────────┴───────────────┐
         │                              │
┌────────▼──────────┐      ┌───────────▼──────────┐      ┌─────────────────────────┐
│   RDS PostgreSQL  │      │   ElastiCache Redis  │      │        S3 Bucket        │
│   (Multi-AZ)      │      │   (Cluster Mode)     │      │    (Media/Static)       │
└───────────────────┘      └──────────────────────┘      └─────────────────────────┘
```

### AWS Prerequisites

Before starting, ensure you have:

- AWS Account with appropriate IAM permissions
- AWS CLI installed and configured (`aws configure`)
- Docker installed locally
- Domain name (can use Route 53 or external)

```bash
# Verify AWS CLI configuration
aws sts get-caller-identity

# Expected output:
# {
#     "UserId": "...",
#     "Account": "123456789012",
#     "Arn": "arn:aws:iam::123456789012:user/your-user"
# }
```

### AWS Step 1: Set Up VPC and Networking

#### Create VPC with Public and Private Subnets

```bash
# Create VPC
aws ec2 create-vpc \
  --cidr-block 10.0.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=monorepo-vpc}]'

# Note the VpcId from output (e.g., vpc-1234567890abcdef0)
```

**Using AWS Console (Recommended for VPC):**

1. Go to **VPC Dashboard** > **Create VPC**
2. Select **VPC and more** for automatic subnet creation
3. Configure:
   - Name: `monorepo-vpc`
   - IPv4 CIDR: `10.0.0.0/16`
   - Number of AZs: `2`
   - Public subnets: `2`
   - Private subnets: `2`
   - NAT gateways: `1 per AZ` (or 1 for cost savings)
   - VPC endpoints: `S3` (optional)

### AWS Step 2: Create RDS PostgreSQL

```bash
# Create DB subnet group
aws rds create-db-subnet-group \
  --db-subnet-group-name monorepo-db-subnet \
  --db-subnet-group-description "Subnet group for monorepo database" \
  --subnet-ids subnet-private-1 subnet-private-2

# Create security group for RDS
aws ec2 create-security-group \
  --group-name monorepo-rds-sg \
  --description "Security group for RDS" \
  --vpc-id vpc-xxxx

# Allow PostgreSQL from ECS tasks (update with your security group)
aws ec2 authorize-security-group-ingress \
  --group-id sg-rds-xxxx \
  --protocol tcp \
  --port 5432 \
  --source-group sg-ecs-tasks-xxxx

# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier monorepo-db \
  --db-instance-class db.t3.small \
  --engine postgres \
  --engine-version 14.10 \
  --master-username dbadmin \
  --master-user-password "YourSecurePassword123!" \
  --allocated-storage 20 \
  --storage-type gp3 \
  --db-subnet-group-name monorepo-db-subnet \
  --vpc-security-group-ids sg-rds-xxxx \
  --multi-az \
  --backup-retention-period 7 \
  --storage-encrypted
```

**Recommended RDS Settings:**

| Setting | Development | Production |
|---------|-------------|------------|
| Instance Class | db.t3.micro | db.t3.small or larger |
| Multi-AZ | No | Yes |
| Storage | 20 GB GP2 | 50+ GB GP3 |
| Backups | 7 days | 30 days |
| Encryption | Yes | Yes |

### AWS Step 3: Create ElastiCache Redis

```bash
# Create subnet group for ElastiCache
aws elasticache create-cache-subnet-group \
  --cache-subnet-group-name monorepo-redis-subnet \
  --cache-subnet-group-description "Subnet group for Redis" \
  --subnet-ids subnet-private-1 subnet-private-2

# Create security group for Redis
aws ec2 create-security-group \
  --group-name monorepo-redis-sg \
  --description "Security group for Redis" \
  --vpc-id vpc-xxxx

# Allow Redis from ECS tasks
aws ec2 authorize-security-group-ingress \
  --group-id sg-redis-xxxx \
  --protocol tcp \
  --port 6379 \
  --source-group sg-ecs-tasks-xxxx

# Create Redis cluster
aws elasticache create-cache-cluster \
  --cache-cluster-id monorepo-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --engine-version 7.0 \
  --num-cache-nodes 1 \
  --cache-subnet-group-name monorepo-redis-subnet \
  --security-group-ids sg-redis-xxxx
```

### AWS Step 4: Deploy with ECS Fargate

#### 4.1 Create ECR Repositories

```bash
# Create repositories for backend and frontend
aws ecr create-repository --repository-name monorepo-backend
aws ecr create-repository --repository-name monorepo-frontend

# Get login credentials
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# Build and push images
docker build -t monorepo-backend ./apps/backend
docker tag monorepo-backend:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/monorepo-backend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/monorepo-backend:latest

docker build -t monorepo-frontend ./apps/frontend
docker tag monorepo-frontend:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/monorepo-frontend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/monorepo-frontend:latest
```

#### 4.2 Create ECS Cluster

```bash
# Create ECS cluster
aws ecs create-cluster --cluster-name monorepo-cluster --capacity-providers FARGATE

# Create CloudWatch log group
aws logs create-log-group --log-group-name /ecs/monorepo
```

#### 4.3 Create Task Definitions

**Backend Task Definition (`task-definition-backend.json`):**

```json
{
  "family": "monorepo-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::123456789012:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::123456789012:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "123456789012.dkr.ecr.us-east-1.amazonaws.com/monorepo-backend:latest",
      "essential": true,
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "DJANGO_SETTINGS_MODULE", "value": "app.settings"},
        {"name": "ENVIRONMENT", "value": "production"},
        {"name": "DEBUG", "value": "False"}
      ],
      "secrets": [
        {"name": "SECRET_KEY", "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789012:secret:monorepo/secret-key"},
        {"name": "POSTGRESQL_PASSWORD", "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789012:secret:monorepo/db-password"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/monorepo",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "backend"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8000/api/health/ || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

```bash
# Register task definitions
aws ecs register-task-definition --cli-input-json file://task-definition-backend.json
aws ecs register-task-definition --cli-input-json file://task-definition-frontend.json
aws ecs register-task-definition --cli-input-json file://task-definition-celery.json
```

#### 4.4 Create ECS Services

```bash
# Create backend service
aws ecs create-service \
  --cluster monorepo-cluster \
  --service-name backend \
  --task-definition monorepo-backend \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-private-1,subnet-private-2],securityGroups=[sg-ecs-tasks],assignPublicIp=DISABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=backend,containerPort=8000"

# Create frontend service
aws ecs create-service \
  --cluster monorepo-cluster \
  --service-name frontend \
  --task-definition monorepo-frontend \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-private-1,subnet-private-2],securityGroups=[sg-ecs-tasks],assignPublicIp=DISABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=frontend,containerPort=3000"

# Create Celery worker service
aws ecs create-service \
  --cluster monorepo-cluster \
  --service-name celery-worker \
  --task-definition monorepo-celery \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-private-1,subnet-private-2],securityGroups=[sg-ecs-tasks],assignPublicIp=DISABLED}"
```

### AWS Step 5: Configure ALB and SSL

#### 5.1 Create Application Load Balancer

```bash
# Create ALB
aws elbv2 create-load-balancer \
  --name monorepo-alb \
  --subnets subnet-public-1 subnet-public-2 \
  --security-groups sg-alb \
  --scheme internet-facing \
  --type application

# Create target groups
aws elbv2 create-target-group \
  --name monorepo-backend-tg \
  --protocol HTTP \
  --port 8000 \
  --vpc-id vpc-xxxx \
  --target-type ip \
  --health-check-path /api/health/

aws elbv2 create-target-group \
  --name monorepo-frontend-tg \
  --protocol HTTP \
  --port 3000 \
  --vpc-id vpc-xxxx \
  --target-type ip \
  --health-check-path /
```

#### 5.2 Request SSL Certificate (ACM)

```bash
# Request certificate
aws acm request-certificate \
  --domain-name yourdomain.com \
  --subject-alternative-names "*.yourdomain.com" \
  --validation-method DNS

# Follow DNS validation steps in AWS Console
```

#### 5.3 Configure Listeners

```bash
# Create HTTPS listener with routing rules
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:... \
  --protocol HTTPS \
  --port 443 \
  --certificates CertificateArn=arn:aws:acm:us-east-1:123456789012:certificate/xxxx \
  --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:...frontend-tg

# Add rule for API routing
aws elbv2 create-rule \
  --listener-arn arn:aws:elasticloadbalancing:... \
  --conditions Field=path-pattern,Values='/api/*' \
  --priority 10 \
  --actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:...backend-tg

# Add rule for admin routing
aws elbv2 create-rule \
  --listener-arn arn:aws:elasticloadbalancing:... \
  --conditions Field=path-pattern,Values='/admin/*' \
  --priority 20 \
  --actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:...backend-tg

# Create HTTP to HTTPS redirect
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:... \
  --protocol HTTP \
  --port 80 \
  --default-actions Type=redirect,RedirectConfig='{Protocol=HTTPS,Port=443,StatusCode=HTTP_301}'
```

### AWS Step 6: Set Up S3 for Media Files

```bash
# Create S3 bucket for media files
aws s3api create-bucket \
  --bucket monorepo-media-bucket \
  --region us-east-1

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket monorepo-media-bucket \
  --versioning-configuration Status=Enabled

# Configure CORS
aws s3api put-bucket-cors \
  --bucket monorepo-media-bucket \
  --cors-configuration '{
    "CORSRules": [{
      "AllowedHeaders": ["*"],
      "AllowedMethods": ["GET", "PUT", "POST"],
      "AllowedOrigins": ["https://yourdomain.com"],
      "MaxAgeSeconds": 3600
    }]
  }'

# Block public access (use signed URLs)
aws s3api put-public-access-block \
  --bucket monorepo-media-bucket \
  --public-access-block-configuration \
    BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

**Configure Django for S3:**

```python
# apps/backend/app/settings.py

# AWS S3 Configuration
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = config('AWS_STORAGE_BUCKET_NAME')
AWS_S3_REGION_NAME = config('AWS_S3_REGION_NAME', default='us-east-1')
AWS_S3_FILE_OVERWRITE = False
AWS_DEFAULT_ACL = None
AWS_QUERYSTRING_AUTH = True  # Use signed URLs

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}
```

### AWS Cost Optimization

| Service | Cost-Saving Tips |
|---------|------------------|
| **ECS Fargate** | Use Fargate Spot for non-critical tasks (up to 70% savings) |
| **RDS** | Use Reserved Instances for 1-3 year commitments (up to 60% savings) |
| **ElastiCache** | Use Reserved Nodes for predictable workloads |
| **Data Transfer** | Use CloudFront to reduce egress costs |
| **NAT Gateway** | Consider NAT Instance for low-traffic environments |

**Estimated Monthly Costs (Production):**

| Resource | Size | Estimated Cost |
|----------|------|----------------|
| ECS Fargate (4 tasks) | 0.5 vCPU, 1GB each | ~$50-80 |
| RDS PostgreSQL | db.t3.small, Multi-AZ | ~$50-70 |
| ElastiCache Redis | cache.t3.micro | ~$15-25 |
| ALB | Per hour + LCU | ~$20-30 |
| S3 + CloudFront | Varies by usage | ~$5-20 |
| **Total** | | **~$140-225/month** |

---

## Google Cloud Platform Deployment

### GCP Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                             Cloud DNS                                            │
└────────────────────────────────────┬────────────────────────────────────────────┘
                                     │
┌────────────────────────────────────▼────────────────────────────────────────────┐
│                    Cloud Load Balancer (HTTPS)                                   │
│                 Managed SSL, Health Checks, CDN                                  │
└───────────────────────┬─────────────────────────────────┬───────────────────────┘
                        │ /api/*                          │ /*
┌───────────────────────▼─────────────────┐  ┌───────────▼────────────────────────┐
│         Cloud Run: Backend              │  │      Cloud Run: Frontend            │
│   ┌─────────────────────────────────┐   │  │  ┌─────────────────────────────────┐│
│   │  Django + Gunicorn              │   │  │  │  Nuxt Node Server               ││
│   │  Auto-scales 0-10 instances     │   │  │  │  Auto-scales 0-10 instances     ││
│   └─────────────────────────────────┘   │  │  └─────────────────────────────────┘│
└─────────────────────────────────────────┘  └─────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────────────────────────┐
│                       Compute Engine (for Celery)                                │
│   ┌─────────────────────────────────┐  ┌─────────────────────────────────┐      │
│   │  Celery Worker (Docker)         │  │  Celery Beat (Docker)           │      │
│   └─────────────────────────────────┘  └─────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────────────────┘
                        │
         ┌──────────────┴───────────────┐
         │                              │
┌────────▼──────────┐      ┌───────────▼──────────┐      ┌─────────────────────────┐
│ Cloud SQL         │      │  Memorystore Redis   │      │   Cloud Storage         │
│ PostgreSQL        │      │  (Standard)          │      │   (Media Bucket)        │
└───────────────────┘      └──────────────────────┘      └─────────────────────────┘
```

### GCP Prerequisites

```bash
# Install gcloud CLI and authenticate
gcloud auth login
gcloud config set project your-project-id

# Enable required APIs
gcloud services enable \
  run.googleapis.com \
  sqladmin.googleapis.com \
  redis.googleapis.com \
  compute.googleapis.com \
  artifactregistry.googleapis.com \
  secretmanager.googleapis.com
```

### GCP Step 1: Set Up VPC Network

```bash
# Create VPC network
gcloud compute networks create monorepo-vpc \
  --subnet-mode=auto

# Create firewall rules for internal communication
gcloud compute firewall-rules create allow-internal \
  --network=monorepo-vpc \
  --allow=tcp,udp,icmp \
  --source-ranges=10.128.0.0/9

# Allow health checks from GCP
gcloud compute firewall-rules create allow-health-check \
  --network=monorepo-vpc \
  --allow=tcp \
  --source-ranges=35.191.0.0/16,130.211.0.0/22
```

### GCP Step 2: Create Cloud SQL PostgreSQL

```bash
# Create Cloud SQL instance
gcloud sql instances create monorepo-db \
  --database-version=POSTGRES_14 \
  --tier=db-f1-micro \
  --region=us-central1 \
  --network=monorepo-vpc \
  --no-assign-ip \
  --storage-type=SSD \
  --storage-size=10GB \
  --backup-start-time=03:00

# Set root password
gcloud sql users set-password postgres \
  --instance=monorepo-db \
  --password="YourSecurePassword123!"

# Create database
gcloud sql databases create monorepo_production \
  --instance=monorepo-db

# Create application user
gcloud sql users create monorepo_user \
  --instance=monorepo-db \
  --password="AppUserPassword123!"
```

### GCP Step 3: Create Memorystore Redis

```bash
# Create Redis instance
gcloud redis instances create monorepo-redis \
  --size=1 \
  --region=us-central1 \
  --network=monorepo-vpc \
  --redis-version=redis_7_0

# Get connection info
gcloud redis instances describe monorepo-redis \
  --region=us-central1 \
  --format="value(host)"
```

### GCP Step 4: Deploy with Cloud Run

#### 4.1 Create Artifact Registry

```bash
# Create repository
gcloud artifacts repositories create monorepo \
  --repository-format=docker \
  --location=us-central1

# Configure Docker authentication
gcloud auth configure-docker us-central1-docker.pkg.dev
```

#### 4.2 Build and Push Images

```bash
# Build and push backend
docker build -t us-central1-docker.pkg.dev/your-project/monorepo/backend:latest ./apps/backend
docker push us-central1-docker.pkg.dev/your-project/monorepo/backend:latest

# Build and push frontend
docker build -t us-central1-docker.pkg.dev/your-project/monorepo/frontend:latest ./apps/frontend
docker push us-central1-docker.pkg.dev/your-project/monorepo/frontend:latest
```

#### 4.3 Store Secrets

```bash
# Create secrets
echo -n "YourSecretKey" | gcloud secrets create django-secret-key --data-file=-
echo -n "DbPassword123!" | gcloud secrets create db-password --data-file=-
echo -n "RedisPassword!" | gcloud secrets create redis-password --data-file=-
```

#### 4.4 Deploy Backend to Cloud Run

```bash
# Deploy backend
gcloud run deploy backend \
  --image=us-central1-docker.pkg.dev/your-project/monorepo/backend:latest \
  --platform=managed \
  --region=us-central1 \
  --allow-unauthenticated \
  --port=8000 \
  --cpu=1 \
  --memory=512Mi \
  --min-instances=1 \
  --max-instances=10 \
  --set-env-vars="ENVIRONMENT=production,DEBUG=False" \
  --set-secrets="SECRET_KEY=django-secret-key:latest,POSTGRESQL_PASSWORD=db-password:latest" \
  --vpc-connector=monorepo-connector \
  --vpc-egress=all-traffic

# Note: Create VPC connector first
gcloud compute networks vpc-access connectors create monorepo-connector \
  --region=us-central1 \
  --network=monorepo-vpc \
  --range=10.8.0.0/28
```

#### 4.5 Deploy Frontend to Cloud Run

```bash
gcloud run deploy frontend \
  --image=us-central1-docker.pkg.dev/your-project/monorepo/frontend:latest \
  --platform=managed \
  --region=us-central1 \
  --allow-unauthenticated \
  --port=3000 \
  --cpu=1 \
  --memory=512Mi \
  --min-instances=0 \
  --max-instances=10 \
  --set-env-vars="NODE_ENV=production,NUXT_BASE_URL=https://api.yourdomain.com/api"
```

#### 4.6 Deploy Celery on Compute Engine

Cloud Run doesn't support long-running background tasks, so deploy Celery on Compute Engine:

```bash
# Create VM for Celery workers
gcloud compute instances create-with-container celery-worker \
  --zone=us-central1-a \
  --machine-type=e2-small \
  --container-image=us-central1-docker.pkg.dev/your-project/monorepo/backend:latest \
  --container-command="celery" \
  --container-arg="-A" \
  --container-arg="app" \
  --container-arg="worker" \
  --container-arg="--loglevel=info" \
  --network=monorepo-vpc \
  --tags=celery

# Create VM for Celery Beat
gcloud compute instances create-with-container celery-beat \
  --zone=us-central1-a \
  --machine-type=e2-micro \
  --container-image=us-central1-docker.pkg.dev/your-project/monorepo/backend:latest \
  --container-command="celery" \
  --container-arg="-A" \
  --container-arg="app" \
  --container-arg="beat" \
  --container-arg="--loglevel=info" \
  --network=monorepo-vpc \
  --tags=celery
```

### GCP Step 5: Configure Load Balancer and SSL

```bash
# Create serverless NEG for backend
gcloud compute network-endpoint-groups create backend-neg \
  --region=us-central1 \
  --network-endpoint-type=serverless \
  --cloud-run-service=backend

# Create serverless NEG for frontend
gcloud compute network-endpoint-groups create frontend-neg \
  --region=us-central1 \
  --network-endpoint-type=serverless \
  --cloud-run-service=frontend

# Create backend services
gcloud compute backend-services create backend-service \
  --global \
  --load-balancing-scheme=EXTERNAL

gcloud compute backend-services add-backend backend-service \
  --global \
  --network-endpoint-group=backend-neg \
  --network-endpoint-group-region=us-central1

gcloud compute backend-services create frontend-service \
  --global \
  --load-balancing-scheme=EXTERNAL

gcloud compute backend-services add-backend frontend-service \
  --global \
  --network-endpoint-group=frontend-neg \
  --network-endpoint-group-region=us-central1

# Create URL map with routing rules
gcloud compute url-maps create monorepo-lb \
  --default-service=frontend-service

gcloud compute url-maps add-path-matcher monorepo-lb \
  --path-matcher-name=api-matcher \
  --default-service=frontend-service \
  --path-rules="/api/*=backend-service,/admin/*=backend-service"

# Create managed SSL certificate
gcloud compute ssl-certificates create monorepo-cert \
  --domains=yourdomain.com,www.yourdomain.com

# Create HTTPS proxy
gcloud compute target-https-proxies create monorepo-https-proxy \
  --url-map=monorepo-lb \
  --ssl-certificates=monorepo-cert

# Create global forwarding rule
gcloud compute forwarding-rules create monorepo-https-rule \
  --global \
  --target-https-proxy=monorepo-https-proxy \
  --ports=443
```

### GCP Step 6: Set Up Cloud Storage

```bash
# Create bucket
gsutil mb -l us-central1 gs://monorepo-media-bucket

# Set CORS configuration
cat > cors.json << 'EOF'
[
  {
    "origin": ["https://yourdomain.com"],
    "method": ["GET", "PUT", "POST"],
    "responseHeader": ["Content-Type"],
    "maxAgeSeconds": 3600
  }
]
EOF

gsutil cors set cors.json gs://monorepo-media-bucket

# Grant service account access
gsutil iam ch serviceAccount:your-service-account@your-project.iam.gserviceaccount.com:objectAdmin gs://monorepo-media-bucket
```

**Configure Django for Cloud Storage:**

```python
# apps/backend/app/settings.py

from google.oauth2 import service_account

GS_BUCKET_NAME = config('GS_BUCKET_NAME')
GS_PROJECT_ID = config('GCP_PROJECT_ID')

# Use default credentials when running on GCP
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.gcloud.GoogleCloudStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}
```

### GCP Cost Optimization

| Service | Cost-Saving Tips |
|---------|------------------|
| **Cloud Run** | Scale to 0 for dev/staging, use committed use discounts |
| **Cloud SQL** | Use shared-core machines for dev, reserved for production |
| **Memorystore** | Use basic tier for non-critical environments |
| **Compute Engine** | Use preemptible VMs for batch Celery tasks |

**Estimated Monthly Costs (Production):**

| Resource | Size | Estimated Cost |
|----------|------|----------------|
| Cloud Run (2 services) | Auto-scaling | ~$30-60 |
| Cloud SQL | db-f1-micro | ~$10-15 |
| Memorystore Redis | 1GB | ~$35-40 |
| Compute Engine (Celery) | e2-small + e2-micro | ~$15-25 |
| Cloud Storage | Varies by usage | ~$5-10 |
| Load Balancer | Per hour | ~$20-25 |
| **Total** | | **~$115-175/month** |

---

## DigitalOcean Deployment

### DO Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         DigitalOcean DNS                                         │
└────────────────────────────────────┬────────────────────────────────────────────┘
                                     │
┌────────────────────────────────────▼────────────────────────────────────────────┐
│                      DigitalOcean Load Balancer                                  │
│                    SSL Certificate (Let's Encrypt)                               │
└────────────────────────────────────┬────────────────────────────────────────────┘
                                     │
┌────────────────────────────────────▼────────────────────────────────────────────┐
│                        Droplet / App Platform                                    │
│  ┌─────────────────────────────────────────────────────────────────────────┐    │
│  │                     Docker Compose Stack                                  │    │
│  │  ┌──────────────┐ ┌──────────────┐ ┌────────────┐ ┌───────────────────┐ │    │
│  │  │    Nginx     │ │   Backend    │ │  Frontend  │ │  Celery Worker    │ │    │
│  │  │  (Reverse    │ │   (Django)   │ │   (Nuxt)   │ │  Celery Beat      │ │    │
│  │  │   Proxy)     │ │              │ │            │ │                   │ │    │
│  │  └──────────────┘ └──────────────┘ └────────────┘ └───────────────────┘ │    │
│  └─────────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────────┘
                        │
         ┌──────────────┴───────────────┐
         │                              │
┌────────▼──────────┐      ┌───────────▼──────────┐      ┌─────────────────────────┐
│ Managed Database  │      │   Managed Redis      │      │   Spaces (S3)           │
│ PostgreSQL        │      │                      │      │   + CDN                 │
└───────────────────┘      └──────────────────────┘      └─────────────────────────┘
```

### DO Prerequisites

```bash
# Install doctl CLI
brew install doctl  # macOS
# or
snap install doctl  # Linux

# Authenticate
doctl auth init

# Verify authentication
doctl account get
```

### DO Step 1: Create Droplet or App Platform

#### Option A: Droplet (More Control)

```bash
# Create Droplet
doctl compute droplet create monorepo-server \
  --region nyc1 \
  --size s-2vcpu-4gb \
  --image docker-20-04 \
  --ssh-keys $(doctl compute ssh-key list --format ID --no-header) \
  --tag-names monorepo,production

# Get Droplet IP
doctl compute droplet get monorepo-server --format PublicIPv4 --no-header
```

**Connect and Set Up Docker:**

```bash
# SSH into droplet
ssh root@<droplet-ip>

# Docker is pre-installed with docker-20-04 image
# Verify Docker
docker --version
docker-compose --version

# Create app directory
mkdir -p /app
cd /app
```

#### Option B: App Platform (Managed)

```bash
# Create app spec file
cat > app.yaml << 'EOF'
name: monorepo
region: nyc
services:
  - name: backend
    github:
      repo: your-org/your-repo
      branch: main
      deploy_on_push: true
    source_dir: apps/backend
    dockerfile_path: apps/backend/Dockerfile
    http_port: 8000
    instance_count: 1
    instance_size_slug: basic-xxs
    routes:
      - path: /api
      - path: /admin
    envs:
      - key: ENVIRONMENT
        value: production
      - key: DEBUG
        value: "False"
      - key: SECRET_KEY
        type: SECRET
        value: your-secret-key

  - name: frontend
    github:
      repo: your-org/your-repo
      branch: main
      deploy_on_push: true
    source_dir: apps/frontend
    dockerfile_path: apps/frontend/Dockerfile
    http_port: 3000
    instance_count: 1
    instance_size_slug: basic-xxs
    routes:
      - path: /

databases:
  - name: db
    engine: PG
    version: "14"
    size: db-s-1vcpu-1gb
    num_nodes: 1

  - name: redis
    engine: REDIS
    version: "7"
    size: db-s-1vcpu-1gb
    num_nodes: 1
EOF

# Create app
doctl apps create --spec app.yaml
```

### DO Step 2: Set Up Managed Database

```bash
# Create PostgreSQL cluster
doctl databases create monorepo-db \
  --engine pg \
  --version 14 \
  --size db-s-1vcpu-1gb \
  --region nyc1 \
  --num-nodes 1

# Get connection details
doctl databases connection monorepo-db --format Host,Port,User,Password,Database

# Create database
doctl databases db create monorepo-db monorepo_production

# Create user
doctl databases user create monorepo-db monorepo_user

# Add trusted sources (Droplet IP or VPC)
doctl databases firewalls append monorepo-db \
  --rule droplet:<droplet-id>
```

### DO Step 3: Set Up Managed Redis

```bash
# Create Redis cluster
doctl databases create monorepo-redis \
  --engine redis \
  --version 7 \
  --size db-s-1vcpu-1gb \
  --region nyc1 \
  --num-nodes 1

# Get connection details
doctl databases connection monorepo-redis --format Host,Port,Password

# Add trusted sources
doctl databases firewalls append monorepo-redis \
  --rule droplet:<droplet-id>
```

### DO Step 4: Deploy with Docker

#### 4.1 Create Production Docker Compose

```yaml
# /app/docker-compose.prod.yml
name: monorepo-production

services:
  nginx:
    image: nginx:alpine
    container_name: nginx
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - backend_static:/app/staticfiles:ro
      - backend_media:/app/media:ro
    depends_on:
      - backend
      - frontend
    networks:
      - monorepo_network

  backend:
    image: your-registry/monorepo-backend:latest
    container_name: backend
    restart: always
    command: gunicorn --bind 0.0.0.0:8000 --workers 2 --threads 2 app.wsgi:application
    volumes:
      - backend_static:/app/staticfiles
      - backend_media:/app/media
    env_file:
      - .env.production
    networks:
      - monorepo_network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health/"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    image: your-registry/monorepo-frontend:latest
    container_name: frontend
    restart: always
    env_file:
      - .env.production
    networks:
      - monorepo_network
    healthcheck:
      test: ["CMD", "node", "-e", "require('http').get('http://localhost:3000', (r) => process.exit(r.statusCode === 200 ? 0 : 1))"]
      interval: 30s
      timeout: 10s
      retries: 3

  celery:
    image: your-registry/monorepo-backend:latest
    container_name: celery
    restart: always
    command: celery -A app worker --loglevel=info --concurrency=2
    env_file:
      - .env.production
    networks:
      - monorepo_network

  celery-beat:
    image: your-registry/monorepo-backend:latest
    container_name: celery-beat
    restart: always
    command: celery -A app beat --loglevel=info
    env_file:
      - .env.production
    depends_on:
      - celery
    networks:
      - monorepo_network

volumes:
  backend_static:
  backend_media:

networks:
  monorepo_network:
    driver: bridge
```

#### 4.2 Create Environment File

```bash
# /app/.env.production
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=your-generated-secret-key

# From doctl databases connection monorepo-db
POSTGRESQL_HOST=db-postgresql-nyc1-xxxxx-do-user-xxxxx.b.db.ondigitalocean.com
POSTGRESQL_PORT=25060
POSTGRESQL_DBNAME=monorepo_production
POSTGRESQL_USER=monorepo_user
POSTGRESQL_PASSWORD=db-password
# Add for SSL connection
POSTGRESQL_SSLMODE=require

# From doctl databases connection monorepo-redis
REDIS_HOST=db-redis-nyc1-xxxxx-do-user-xxxxx.b.db.ondigitalocean.com
REDIS_PORT=25061
REDIS_PASSWORD=redis-password

# URLs
BASE_URL=https://api.yourdomain.com/api
NUXT_BASE_URL=https://api.yourdomain.com/api
FRONTEND_URL=https://yourdomain.com

# Application
TOKEN_ACCESS_LIFETIME_SECONDS=900
TOKEN_REFRESH_LIFETIME_SECONDS=86400
```

#### 4.3 Deploy

```bash
# SSH into Droplet
ssh root@<droplet-ip>

# Clone repository or copy files
cd /app
git clone https://github.com/your-org/your-repo.git .

# Or use docker-compose directly with images from registry

# Pull images
docker-compose -f docker-compose.prod.yml pull

# Run migrations
docker-compose -f docker-compose.prod.yml run --rm backend python manage.py migrate

# Collect static files
docker-compose -f docker-compose.prod.yml run --rm backend python manage.py collectstatic --noinput

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Check logs
docker-compose -f docker-compose.prod.yml logs -f
```

### DO Step 5: Configure Domain and SSL

#### 5.1 Create Load Balancer (Optional)

```bash
# Create load balancer
doctl compute load-balancer create \
  --name monorepo-lb \
  --region nyc1 \
  --forwarding-rules "entry_protocol:https,entry_port:443,target_protocol:http,target_port:80,certificate_id:<cert-id>,tls_passthrough:false" \
  --forwarding-rules "entry_protocol:http,entry_port:80,target_protocol:http,target_port:80" \
  --health-check "protocol:http,port:80,path:/,check_interval_seconds:10,response_timeout_seconds:5,healthy_threshold:5,unhealthy_threshold:3" \
  --droplet-ids <droplet-id>
```

#### 5.2 Configure Let's Encrypt on Droplet

If not using Load Balancer with managed certificates:

```bash
# Install Certbot
apt-get update
apt-get install certbot

# Get certificates
certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Certificates will be at:
# /etc/letsencrypt/live/yourdomain.com/fullchain.pem
# /etc/letsencrypt/live/yourdomain.com/privkey.pem

# Copy to nginx ssl directory
mkdir -p /app/nginx/ssl
cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem /app/nginx/ssl/
cp /etc/letsencrypt/live/yourdomain.com/privkey.pem /app/nginx/ssl/

# Set up auto-renewal
echo "0 0 1 * * root certbot renew --quiet && docker-compose -f /app/docker-compose.prod.yml exec nginx nginx -s reload" >> /etc/crontab
```

#### 5.3 Configure DNS

```bash
# Add domain to DigitalOcean
doctl compute domain create yourdomain.com

# Create A record pointing to Droplet or Load Balancer
doctl compute domain records create yourdomain.com \
  --record-type A \
  --record-name @ \
  --record-data <ip-address>

doctl compute domain records create yourdomain.com \
  --record-type A \
  --record-name www \
  --record-data <ip-address>
```

### DO Step 6: Set Up Spaces for Media

```bash
# Create Space
doctl compute volume create monorepo-media \
  --region nyc3 \
  --size 50GiB

# Using s3cmd for Spaces (S3-compatible)
pip install s3cmd

# Configure s3cmd
s3cmd --configure
# Use Spaces credentials from DigitalOcean dashboard

# Create bucket
s3cmd mb s3://monorepo-media

# Configure CORS
cat > cors.xml << 'EOF'
<CORSConfiguration>
  <CORSRule>
    <AllowedOrigin>https://yourdomain.com</AllowedOrigin>
    <AllowedMethod>GET</AllowedMethod>
    <AllowedMethod>PUT</AllowedMethod>
    <AllowedMethod>POST</AllowedMethod>
    <AllowedHeader>*</AllowedHeader>
    <MaxAgeSeconds>3600</MaxAgeSeconds>
  </CORSRule>
</CORSConfiguration>
EOF

s3cmd setcors cors.xml s3://monorepo-media
```

**Configure Django for Spaces:**

```python
# apps/backend/app/settings.py

# DigitalOcean Spaces (S3-compatible)
AWS_ACCESS_KEY_ID = config('DO_SPACES_KEY')
AWS_SECRET_ACCESS_KEY = config('DO_SPACES_SECRET')
AWS_STORAGE_BUCKET_NAME = config('DO_SPACES_BUCKET')
AWS_S3_REGION_NAME = config('DO_SPACES_REGION', default='nyc3')
AWS_S3_ENDPOINT_URL = f"https://{AWS_S3_REGION_NAME}.digitaloceanspaces.com"
AWS_S3_OBJECT_PARAMETERS = {
    'CacheControl': 'max-age=86400',
}
AWS_DEFAULT_ACL = 'public-read'

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

# Optional: Use Spaces CDN
AWS_S3_CUSTOM_DOMAIN = f"{AWS_STORAGE_BUCKET_NAME}.{AWS_S3_REGION_NAME}.cdn.digitaloceanspaces.com"
```

### DigitalOcean Cost Optimization

| Service | Cost-Saving Tips |
|---------|------------------|
| **Droplets** | Use Basic Droplets for low-traffic sites, resize as needed |
| **Databases** | Use smallest tier for development, scale up for production |
| **Spaces** | Use CDN to reduce bandwidth costs |
| **Load Balancer** | Skip for single-droplet deployments, use Nginx directly |

**Estimated Monthly Costs (Production):**

| Resource | Size | Estimated Cost |
|----------|------|----------------|
| Droplet | s-2vcpu-4gb | $24 |
| Managed PostgreSQL | db-s-1vcpu-1gb | $15 |
| Managed Redis | db-s-1vcpu-1gb | $15 |
| Spaces | 250GB storage | $5 |
| Load Balancer (optional) | Small | $12 |
| **Total** | | **~$59-71/month** |

---

## Comparison: Choosing a Cloud Provider

### Feature Comparison

| Feature | AWS | GCP | DigitalOcean |
|---------|-----|-----|--------------|
| **Managed Containers** | ECS/EKS | Cloud Run/GKE | App Platform |
| **Managed PostgreSQL** | RDS | Cloud SQL | Managed Databases |
| **Managed Redis** | ElastiCache | Memorystore | Managed Redis |
| **Object Storage** | S3 | Cloud Storage | Spaces |
| **CDN** | CloudFront | Cloud CDN | Spaces CDN |
| **SSL Certificates** | ACM (free) | Managed (free) | Let's Encrypt |
| **Auto-scaling** | Yes | Yes | Limited |
| **Global Presence** | 30+ regions | 35+ regions | 15+ regions |

### When to Choose Each Provider

| Provider | Best For |
|----------|----------|
| **AWS** | Enterprise applications, complex architectures, global scale, compliance requirements (HIPAA, SOC2) |
| **GCP** | Kubernetes workloads, ML/AI integration, strong PostgreSQL features, startup credits ($300 free) |
| **DigitalOcean** | Startups, MVPs, simple architectures, cost-conscious projects, developer-friendly experience |

### Cost Comparison (Production Setup)

| Configuration | AWS | GCP | DigitalOcean |
|--------------|-----|-----|--------------|
| **Minimal** | ~$150/mo | ~$120/mo | ~$60/mo |
| **Standard** | ~$300/mo | ~$250/mo | ~$120/mo |
| **High Availability** | ~$600/mo | ~$500/mo | ~$250/mo |

### Migration Considerations

If you need to migrate between providers:

1. **Database Migration**
   - Export PostgreSQL dump
   - Use managed migration tools (DMS for AWS, Database Migration Service for GCP)

2. **Object Storage Migration**
   - Use `rclone` for cross-cloud storage migration
   - All providers support S3-compatible APIs

3. **Container Registry**
   - Re-tag and push images to new registry
   - Update deployment configurations

---

## Related Documentation

- [Production Checklist](./production-checklist.md) - Complete deployment checklist
- [Deploy to Production Cookbook](../cookbooks/deploy-to-production.md) - Step-by-step deployment guide
- [Docker Configuration](../configuration/docker.md) - Docker setup guide
- [Environment Variables](../configuration/environment-variables.md) - Complete env var reference
- [Backend Architecture](../architecture/backend.md) - Backend architecture overview
- [Frontend Architecture](../architecture/frontend.md) - Frontend architecture overview
