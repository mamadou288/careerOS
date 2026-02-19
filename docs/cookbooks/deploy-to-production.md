# Cookbook: Deploy to Production

This cookbook provides a comprehensive guide for deploying the Django + Nuxt monorepo to a production environment. Learn how to configure services, secure your application, optimize performance, and monitor your deployment.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Step 1: Prepare Environment Variables](#step-1-prepare-environment-variables)
- [Step 2: Build Docker Images](#step-2-build-docker-images)
- [Step 3: Configure Django for Production](#step-3-configure-django-for-production)
- [Step 4: Configure Nuxt for Production](#step-4-configure-nuxt-for-production)
- [Step 5: Database Setup](#step-5-database-setup)
- [Step 6: Configure Celery Workers](#step-6-configure-celery-workers)
- [Step 7: Set Up Reverse Proxy](#step-7-set-up-reverse-proxy)
- [Step 8: SSL/TLS Configuration](#step-8-ssltls-configuration)
- [Step 9: Static Files and Media](#step-9-static-files-and-media)
- [Step 10: Deploy and Verify](#step-10-deploy-and-verify)
- [Docker Compose for Production](#docker-compose-for-production)
- [Deployment Strategies](#deployment-strategies)
- [Monitoring and Logging](#monitoring-and-logging)
- [Scaling Considerations](#scaling-considerations)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

---

## Overview

Deploying to production requires careful configuration of security settings, environment variables, and infrastructure. This guide walks you through transforming the development setup into a production-ready deployment.

### Production Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           Load Balancer / CDN                            │
│                        (CloudFlare, AWS ALB, etc.)                       │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │ HTTPS
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         Reverse Proxy (Nginx)                            │
│                    SSL Termination, Static Files                         │
└───────────────┬─────────────────────────────────────┬───────────────────┘
                │ /api/*                              │ /*
                ▼                                     ▼
┌──────────────────────────────┐    ┌──────────────────────────────────────┐
│      Backend (Django)         │    │         Frontend (Nuxt)               │
│   Gunicorn WSGI Server        │    │     Node.js Production Server         │
│   - API endpoints             │    │     - SSR rendering                   │
│   - Admin panel               │    │     - Client application              │
│   - Authentication            │    │                                       │
└──────────────┬───────────────┘    └──────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                           Background Workers                              │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────────────────┐  │
│  │  Celery Worker  │  │  Celery Beat    │  │       Redis              │  │
│  │  (async tasks)  │  │  (scheduler)    │  │   (broker + cache)       │  │
│  └─────────────────┘  └─────────────────┘  └──────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                        PostgreSQL Database                                │
│                   (Managed: RDS, Cloud SQL, etc.)                         │
└──────────────────────────────────────────────────────────────────────────┘
```

### What This Guide Covers

- Environment configuration for production
- Docker image optimization
- Security hardening
- SSL/TLS setup
- Database configuration
- Static file serving
- Monitoring and logging
- Scaling strategies

---

## Prerequisites

Before deploying to production, ensure you have:

- **Server or Cloud Provider** with:
  - Minimum 2 CPU cores, 4GB RAM
  - Docker and Docker Compose installed
  - Domain name configured with DNS

- **External Services** (recommended):
  - Managed PostgreSQL database (RDS, Cloud SQL, etc.)
  - Managed Redis (ElastiCache, Memorystore, etc.)
  - S3-compatible storage for media files
  - Email service (SendGrid, SES, etc.)

- **Development Environment**:
  - Successfully running local development setup
  - All tests passing
  - Environment variables documented

### Security Checklist Before Deployment

| Item | Status |
|------|--------|
| Strong SECRET_KEY generated | [ ] |
| DEBUG set to False | [ ] |
| ALLOWED_HOSTS configured | [ ] |
| CORS settings restricted | [ ] |
| Database credentials secured | [ ] |
| HTTPS enforced | [ ] |
| Static files collected | [ ] |

---

## Step 1: Prepare Environment Variables

Create a production `.env` file with secure settings:

### 1.1 Generate Secure Secret Key

```bash
# Generate a secure Django secret key
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 1.2 Production Environment File

```bash
# .env.production
# ===============================
# PRODUCTION ENVIRONMENT
# ===============================

# Environment settings
ENVIRONMENT=production
DEBUG=False

# Security
SECRET_KEY=your-generated-secret-key-here
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com

# ===============================
# DATABASE (PostgreSQL)
# ===============================
POSTGRESQL_DBNAME=your_production_db
POSTGRESQL_USER=your_db_user
POSTGRESQL_PASSWORD=strong-random-password-here
POSTGRESQL_HOST=your-database-host.rds.amazonaws.com
POSTGRESQL_PORT=5432

# ===============================
# REDIS
# ===============================
REDIS_HOST=your-redis-host.cache.amazonaws.com
REDIS_PORT=6379
REDIS_PASSWORD=strong-redis-password

# ===============================
# URLS
# ===============================
BASE_URL=https://api.yourdomain.com/api
NUXT_BASE_URL=https://api.yourdomain.com/api
FRONTEND_URL=https://yourdomain.com

# ===============================
# AUTHENTICATION (JWT)
# ===============================
TOKEN_ACCESS_LIFETIME_SECONDS=900
TOKEN_REFRESH_LIFETIME_SECONDS=86400

# ===============================
# APPLICATION SETTINGS
# ===============================
APP_ALLOW_OPEN_REGISTRATION=False
APP_REQUIRE_INVITATION_TO_REGISTER=True
APP_REQUIRE_EMAIL_VERIFICATION=True
APP_SEND_EMAILS_IN_DEV=False
APP_WEB_CONCURRENCY=4
APP_PYTHON_MAX_THREADS=2

# ===============================
# EMAIL (SMTP)
# ===============================
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_USE_TLS=False
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your-sendgrid-api-key
DEFAULT_FROM_EMAIL=noreply@yourdomain.com

# ===============================
# AWS S3 (Optional - for media files)
# ===============================
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1
AWS_S3_CUSTOM_DOMAIN=cdn.yourdomain.com
```

### 1.3 Environment Variable Security

**Never commit production secrets to version control!**

```bash
# Add to .gitignore
echo ".env.production" >> .gitignore
```

Use environment variable managers:
- **Docker Secrets** for Docker Swarm
- **AWS Systems Manager Parameter Store**
- **HashiCorp Vault**
- **Kubernetes Secrets**

---

## Step 2: Build Docker Images

### 2.1 Production Dockerfile for Backend

The backend Dockerfile is already optimized for production. Key features:

```dockerfile
# apps/backend/Dockerfile - Production optimizations

# Use Python slim image for smaller size
FROM python:3.13-slim

# Disable Python bytecode and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ... install dependencies ...

# Collect static files during build
RUN python manage.py collectstatic --noinput

# Create non-root user for security
RUN adduser --disabled-password --gecos '' appuser
USER appuser

# Use Gunicorn instead of runserver (see production command)
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "app.wsgi:application"]
```

### 2.2 Production Dockerfile for Frontend

The frontend Dockerfile uses multi-stage builds for optimization:

```dockerfile
# apps/frontend/Dockerfile - Already optimized

# Build stage
FROM node:22-slim AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage - minimal image
FROM node:22-slim AS runner
WORKDIR /app
ENV NODE_ENV=production

# Create non-root user
RUN addgroup --system --gid 1001 nodejs && \
    adduser --system --uid 1001 nuxtuser

# Copy only built output
COPY --from=builder --chown=nuxtuser:nodejs /app/.output ./.output

USER nuxtuser
EXPOSE 3000

CMD ["node", ".output/server/index.mjs"]
```

### 2.3 Build Images

```bash
# Build production images
docker build -t myapp-backend:prod ./apps/backend
docker build -t myapp-frontend:prod ./apps/frontend

# Tag for registry
docker tag myapp-backend:prod your-registry.com/myapp-backend:prod
docker tag myapp-frontend:prod your-registry.com/myapp-frontend:prod

# Push to registry
docker push your-registry.com/myapp-backend:prod
docker push your-registry.com/myapp-frontend:prod
```

---

## Step 3: Configure Django for Production

### 3.1 Security Settings

Update Django settings for production:

```python
# apps/backend/app/settings.py

from decouple import config

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=False, cast=bool)

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY')

# Allowed hosts
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='').split(',')

# HTTPS settings
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_BROWSER_XSS_FILTER = True
    X_FRAME_OPTIONS = 'DENY'

# CORS settings - restrict in production
CORS_ALLOWED_ORIGINS = [
    config('FRONTEND_URL', default='http://localhost:3000'),
]
CORS_ALLOW_CREDENTIALS = True
```

### 3.2 Gunicorn Configuration

Create a Gunicorn configuration file:

```python
# apps/backend/gunicorn.conf.py

import multiprocessing
from decouple import config

# Bind to all interfaces
bind = "0.0.0.0:8000"

# Number of worker processes
# Rule of thumb: (2 x CPU cores) + 1
workers = config('APP_WEB_CONCURRENCY', default=multiprocessing.cpu_count() * 2 + 1, cast=int)

# Worker class
worker_class = "sync"

# Threads per worker
threads = config('APP_PYTHON_MAX_THREADS', default=2, cast=int)

# Maximum requests before worker restart
max_requests = 1000
max_requests_jitter = 50

# Timeout for worker processes
timeout = 30
graceful_timeout = 30
keepalive = 5

# Logging
accesslog = "-"  # stdout
errorlog = "-"   # stderr
loglevel = "info"

# Process naming
proc_name = "monorepo-backend"

# Security
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190
```

### 3.3 Production Command

Update the production Docker command:

```yaml
# docker-compose.prod.yml
backend:
  command: gunicorn --config gunicorn.conf.py app.wsgi:application
```

---

## Step 4: Configure Nuxt for Production

### 4.1 Nuxt Configuration

Ensure production settings in `nuxt.config.ts`:

```typescript
// apps/frontend/nuxt.config.ts

export default defineNuxtConfig({
  // Runtime config
  runtimeConfig: {
    // Private keys (only available server-side)
    apiSecret: process.env.API_SECRET,

    // Public keys (exposed to client)
    public: {
      baseUrl: process.env.NUXT_BASE_URL || "http://localhost:8000/api",
    },
  },

  // Production optimizations
  nitro: {
    // Enable compression
    compressPublicAssets: true,

    // Preset for your deployment target
    preset: "node-server",

    // Route caching
    routeRules: {
      // Static pages
      "/": { prerender: true },
      "/login": { prerender: true },

      // API proxy (if needed)
      "/api/**": {
        proxy: process.env.NUXT_BASE_URL,
      },
    },
  },

  // Build optimizations
  vite: {
    build: {
      // Smaller chunks
      rollupOptions: {
        output: {
          manualChunks: {
            vendor: ["vue", "vue-router", "pinia"],
          },
        },
      },
    },
  },
});
```

### 4.2 Build for Production

```bash
cd apps/frontend

# Build the application
npm run build

# The output is in .output/
# Can be deployed to any Node.js hosting
```

---

## Step 5: Database Setup

### 5.1 Create Production Database

Using a managed PostgreSQL service (recommended):

```bash
# AWS RDS, Google Cloud SQL, or DigitalOcean
# Create a PostgreSQL 14+ instance

# Connect and create database
psql -h your-db-host -U postgres

CREATE DATABASE your_production_db;
CREATE USER your_db_user WITH ENCRYPTED PASSWORD 'strong-password';
GRANT ALL PRIVILEGES ON DATABASE your_production_db TO your_db_user;
\q
```

### 5.2 Run Migrations

```bash
# Using Docker
docker-compose -f docker-compose.prod.yml run --rm backend \
  python manage.py migrate

# Or connect to running container
docker-compose -f docker-compose.prod.yml exec backend \
  python manage.py migrate
```

### 5.3 Create Superuser

```bash
docker-compose -f docker-compose.prod.yml run --rm backend \
  python manage.py createsuperuser
```

### 5.4 Database Backups

Set up automated backups:

```bash
# Backup script
#!/bin/bash
# backup_db.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=/backups/postgresql

pg_dump -h $POSTGRESQL_HOST -U $POSTGRESQL_USER -d $POSTGRESQL_DBNAME \
  | gzip > $BACKUP_DIR/backup_$DATE.sql.gz

# Upload to S3 (optional)
aws s3 cp $BACKUP_DIR/backup_$DATE.sql.gz s3://your-backup-bucket/

# Delete backups older than 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

---

## Step 6: Configure Celery Workers

### 6.1 Celery Production Settings

```python
# apps/backend/app/celery.py

import os
from celery import Celery
from decouple import config

# Set the default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')

app = Celery('app')

# Configure Celery using Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Production settings
app.conf.update(
    # Broker settings
    broker_url=f"redis://:{config('REDIS_PASSWORD', default='')}@{config('REDIS_HOST', default='localhost')}:{config('REDIS_PORT', default=6379)}/0",

    # Result backend
    result_backend=f"redis://:{config('REDIS_PASSWORD', default='')}@{config('REDIS_HOST', default='localhost')}:{config('REDIS_PORT', default=6379)}/1",

    # Task settings
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,

    # Reliability
    task_acks_late=True,
    task_reject_on_worker_lost=True,

    # Performance
    worker_prefetch_multiplier=4,
    worker_concurrency=2,

    # Monitoring
    worker_send_task_events=True,
    task_send_sent_event=True,
)

# Auto-discover tasks from all registered Django apps
app.autodiscover_tasks()
```

### 6.2 Production Worker Command

```yaml
# docker-compose.prod.yml
celery:
  command: celery -A app worker --loglevel=info --concurrency=4

celery-beat:
  command: celery -A app beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

---

## Step 7: Set Up Reverse Proxy

### 7.1 Nginx Configuration

```nginx
# nginx/nginx.conf

upstream backend {
    server backend:8000;
}

upstream frontend {
    server frontend:3000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL configuration (see Step 8)
    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1000;
    gzip_proxied any;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;

    # Client max body size (for file uploads)
    client_max_body_size 100M;

    # API requests to backend
    location /api/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 60s;
        proxy_connect_timeout 60s;
    }

    # Django admin
    location /admin/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Django static files
    location /static/ {
        alias /app/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Media files (if not using S3)
    location /media/ {
        alias /app/media/;
        expires 7d;
        add_header Cache-Control "public";
    }

    # Frontend (Nuxt)
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### 7.2 Add Nginx to Docker Compose

```yaml
# docker-compose.prod.yml
nginx:
  image: nginx:alpine
  container_name: monorepo_nginx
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
```

---

## Step 8: SSL/TLS Configuration

### 8.1 Using Let's Encrypt (Certbot)

```bash
# Install certbot
apt-get update
apt-get install certbot python3-certbot-nginx

# Obtain certificate
certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (add to crontab)
0 0 1 * * /usr/bin/certbot renew --quiet
```

### 8.2 Using Docker with Certbot

```yaml
# docker-compose.prod.yml
certbot:
  image: certbot/certbot
  volumes:
    - ./nginx/ssl:/etc/letsencrypt
    - ./nginx/www:/var/www/certbot
  entrypoint: "/bin/sh -c 'trap exit TERM; while :; do certbot renew; sleep 12h & wait $${!}; done;'"
```

### 8.3 SSL Security Settings

```nginx
# nginx/ssl.conf

# SSL protocols
ssl_protocols TLSv1.2 TLSv1.3;

# Cipher suites
ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
ssl_prefer_server_ciphers off;

# Session settings
ssl_session_timeout 1d;
ssl_session_cache shared:SSL:50m;
ssl_session_tickets off;

# OCSP Stapling
ssl_stapling on;
ssl_stapling_verify on;
resolver 8.8.8.8 8.8.4.4 valid=300s;
resolver_timeout 5s;
```

---

## Step 9: Static Files and Media

### 9.1 Collect Static Files

```bash
# Run collectstatic during Docker build or as a command
docker-compose -f docker-compose.prod.yml run --rm backend \
  python manage.py collectstatic --noinput
```

### 9.2 S3 Configuration for Media Files

```python
# apps/backend/app/settings.py

from decouple import config

# Use S3 for media files in production
if not DEBUG:
    # AWS Settings
    AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
    AWS_STORAGE_BUCKET_NAME = config('AWS_STORAGE_BUCKET_NAME')
    AWS_S3_REGION_NAME = config('AWS_S3_REGION_NAME', default='us-east-1')
    AWS_S3_CUSTOM_DOMAIN = config('AWS_S3_CUSTOM_DOMAIN', default=None)

    # S3 settings
    AWS_S3_FILE_OVERWRITE = False
    AWS_DEFAULT_ACL = None
    AWS_QUERYSTRING_AUTH = True
    AWS_S3_OBJECT_PARAMETERS = {
        'CacheControl': 'max-age=86400',  # 1 day
    }

    # Storage backends
    STORAGES = {
        "default": {
            "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }
```

---

## Step 10: Deploy and Verify

### 10.1 Deployment Checklist

```bash
# Pre-deployment
[ ] All tests passing
[ ] Environment variables configured
[ ] Database migrations ready
[ ] Static files collected
[ ] SSL certificates ready
[ ] DNS configured

# Deployment
[ ] Pull latest code/images
[ ] Run database migrations
[ ] Restart services
[ ] Verify health checks

# Post-deployment
[ ] Test all critical paths
[ ] Monitor logs for errors
[ ] Check performance metrics
[ ] Verify email sending
[ ] Test authentication flow
```

### 10.2 Deploy Commands

```bash
# 1. Pull latest images (if using registry)
docker-compose -f docker-compose.prod.yml pull

# 2. Start services
docker-compose -f docker-compose.prod.yml up -d

# 3. Run migrations
docker-compose -f docker-compose.prod.yml exec backend \
  python manage.py migrate --noinput

# 4. Check logs
docker-compose -f docker-compose.prod.yml logs -f

# 5. Health check
curl -I https://yourdomain.com/api/health/
curl -I https://yourdomain.com/
```

### 10.3 Rollback Procedure

```bash
# Tag current version before deploy
docker tag myapp-backend:prod myapp-backend:rollback

# If issues occur, rollback
docker-compose -f docker-compose.prod.yml down
docker tag myapp-backend:rollback myapp-backend:prod
docker-compose -f docker-compose.prod.yml up -d
```

---

## Docker Compose for Production

### Complete Production Configuration

```yaml
# docker-compose.prod.yml
name: monorepo-production

services:
  # ===========================================
  # NGINX REVERSE PROXY
  # ===========================================
  nginx:
    image: nginx:alpine
    container_name: monorepo_nginx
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
    healthcheck:
      test: ["CMD", "nginx", "-t"]
      interval: 30s
      timeout: 10s
      retries: 3

  # ===========================================
  # BACKEND (Django + Gunicorn)
  # ===========================================
  backend:
    image: your-registry/myapp-backend:prod
    container_name: monorepo_backend
    restart: always
    command: gunicorn --config gunicorn.conf.py app.wsgi:application
    volumes:
      - backend_static:/app/staticfiles
      - backend_media:/app/media
    env_file:
      - .env.production
    environment:
      - DJANGO_SETTINGS_MODULE=app.settings
    depends_on:
      - redis
    networks:
      - monorepo_network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  # ===========================================
  # FRONTEND (Nuxt)
  # ===========================================
  frontend:
    image: your-registry/myapp-frontend:prod
    container_name: monorepo_frontend
    restart: always
    env_file:
      - .env.production
    environment:
      - NODE_ENV=production
      - NUXT_BASE_URL=${BASE_URL}
    networks:
      - monorepo_network
    healthcheck:
      test: ["CMD", "node", "-e", "require('http').get('http://localhost:3000', (r) => process.exit(r.statusCode === 200 ? 0 : 1))"]
      interval: 30s
      timeout: 10s
      retries: 3

  # ===========================================
  # CELERY WORKER
  # ===========================================
  celery:
    image: your-registry/myapp-backend:prod
    container_name: monorepo_celery
    restart: always
    command: celery -A app worker --loglevel=info --concurrency=4
    env_file:
      - .env.production
    environment:
      - DJANGO_SETTINGS_MODULE=app.settings
    depends_on:
      - redis
    networks:
      - monorepo_network

  # ===========================================
  # CELERY BEAT SCHEDULER
  # ===========================================
  celery-beat:
    image: your-registry/myapp-backend:prod
    container_name: monorepo_celery_beat
    restart: always
    command: celery -A app beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
    env_file:
      - .env.production
    environment:
      - DJANGO_SETTINGS_MODULE=app.settings
    depends_on:
      - redis
      - celery
    networks:
      - monorepo_network

  # ===========================================
  # REDIS (for cache and Celery broker)
  # ===========================================
  redis:
    image: redis:7-alpine
    container_name: monorepo_redis
    restart: always
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    networks:
      - monorepo_network
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  backend_static:
  backend_media:
  redis_data:

networks:
  monorepo_network:
    driver: bridge
```

---

## Deployment Strategies

### Blue-Green Deployment

Maintain two identical environments (blue and green):

```bash
# 1. Deploy to green (inactive)
docker-compose -f docker-compose.green.yml up -d

# 2. Run health checks on green
curl https://green.yourdomain.com/api/health/

# 3. Switch traffic (update load balancer or DNS)
# Point production to green

# 4. Keep blue as rollback
```

### Rolling Updates

Update containers one at a time:

```bash
# Using Docker Swarm
docker stack deploy -c docker-compose.prod.yml monorepo

# Using Kubernetes
kubectl apply -f k8s/deployment.yaml
kubectl rollout status deployment/backend
```

### Zero-Downtime Migrations

```bash
# 1. Check if migration is backwards compatible
python manage.py showmigrations

# 2. If safe, run migration while app is running
docker-compose -f docker-compose.prod.yml exec backend \
  python manage.py migrate --noinput

# 3. If not safe, use a multi-step deployment:
#    a. Deploy code that works with both schemas
#    b. Run migration
#    c. Deploy code that requires new schema
```

---

## Monitoring and Logging

### Application Logging

```python
# apps/backend/app/settings.py

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(timestamp)s %(level)s %(name)s %(message)s',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json' if not DEBUG else 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'celery': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
```

### Health Check Endpoint

```python
# apps/backend/core/views.py

from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache

def health_check(request):
    """Health check endpoint for load balancers."""
    checks = {
        'status': 'healthy',
        'database': False,
        'cache': False,
    }

    # Check database
    try:
        connection.ensure_connection()
        checks['database'] = True
    except Exception as e:
        checks['status'] = 'unhealthy'
        checks['database_error'] = str(e)

    # Check Redis/cache
    try:
        cache.set('health_check', 'ok', 10)
        if cache.get('health_check') == 'ok':
            checks['cache'] = True
    except Exception as e:
        checks['status'] = 'unhealthy'
        checks['cache_error'] = str(e)

    status_code = 200 if checks['status'] == 'healthy' else 503
    return JsonResponse(checks, status=status_code)
```

### Monitoring Tools

Consider integrating:
- **Sentry** - Error tracking
- **Prometheus + Grafana** - Metrics
- **ELK Stack** - Log aggregation
- **Datadog** or **New Relic** - APM

---

## Scaling Considerations

### Horizontal Scaling

```yaml
# docker-compose.prod.yml with scaling
backend:
  deploy:
    replicas: 3
    resources:
      limits:
        cpus: '0.5'
        memory: 512M

celery:
  deploy:
    replicas: 2
```

### Database Connection Pooling

```python
# apps/backend/app/settings.py

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('POSTGRESQL_DBNAME'),
        'USER': config('POSTGRESQL_USER'),
        'PASSWORD': config('POSTGRESQL_PASSWORD'),
        'HOST': config('POSTGRESQL_HOST'),
        'PORT': config('POSTGRESQL_PORT', default='5432'),
        'CONN_MAX_AGE': 60,  # Persistent connections
        'OPTIONS': {
            'connect_timeout': 10,
        },
    }
}
```

### Caching Strategy

```python
# apps/backend/app/settings.py

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': f"redis://:{config('REDIS_PASSWORD', default='')}@{config('REDIS_HOST', default='localhost')}:{config('REDIS_PORT', default='6379')}/2",
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'KEY_PREFIX': 'monorepo',
        'TIMEOUT': 300,
    }
}

# Cache entire views
CACHE_MIDDLEWARE_SECONDS = 60
CACHE_MIDDLEWARE_KEY_PREFIX = 'monorepo_cache'
```

---

## Best Practices

### Security Best Practices

1. **Environment Variables**
   - Never commit secrets to version control
   - Use secret management services
   - Rotate credentials regularly

2. **Network Security**
   - Use private networks for internal services
   - Restrict database access to app servers
   - Enable firewall rules (UFW, security groups)

3. **Updates**
   - Keep Docker images updated
   - Apply security patches promptly
   - Monitor for vulnerabilities (Dependabot, Snyk)

### Performance Best Practices

1. **Database**
   - Use connection pooling
   - Add appropriate indexes
   - Monitor slow queries

2. **Caching**
   - Cache database queries
   - Use CDN for static assets
   - Implement HTTP caching headers

3. **Assets**
   - Compress static files
   - Use a CDN (CloudFront, CloudFlare)
   - Optimize images

### Operational Best Practices

1. **Backups**
   - Automated daily database backups
   - Test restore procedures
   - Off-site backup storage

2. **Monitoring**
   - Set up alerts for errors
   - Monitor resource usage
   - Track response times

3. **Documentation**
   - Document deployment procedures
   - Maintain runbooks for incidents
   - Keep architecture diagrams updated

---

## Troubleshooting

### Common Issues

#### 1. "502 Bad Gateway"

**Problem**: Nginx can't reach backend.

**Solutions**:
1. Check if backend container is running:
   ```bash
   docker-compose -f docker-compose.prod.yml ps
   docker-compose -f docker-compose.prod.yml logs backend
   ```

2. Verify network connectivity:
   ```bash
   docker-compose -f docker-compose.prod.yml exec nginx ping backend
   ```

3. Check Gunicorn is listening:
   ```bash
   docker-compose -f docker-compose.prod.yml exec backend netstat -tlnp
   ```

#### 2. Database Connection Errors

**Problem**: "could not connect to server" or "connection refused"

**Solutions**:
1. Verify database credentials in `.env.production`
2. Check if database is accessible from container:
   ```bash
   docker-compose -f docker-compose.prod.yml exec backend \
     python -c "import django; django.setup(); from django.db import connection; connection.ensure_connection(); print('Connected!')"
   ```

3. Check security group/firewall rules

#### 3. Static Files Not Loading

**Problem**: 404 errors for static files.

**Solutions**:
1. Verify collectstatic was run:
   ```bash
   docker-compose -f docker-compose.prod.yml exec backend \
     python manage.py collectstatic --noinput
   ```

2. Check Nginx configuration and volume mounts:
   ```bash
   docker-compose -f docker-compose.prod.yml exec nginx ls -la /app/staticfiles/
   ```

#### 4. SSL Certificate Issues

**Problem**: SSL handshake failed or certificate errors.

**Solutions**:
1. Verify certificate files exist:
   ```bash
   ls -la ./nginx/ssl/
   ```

2. Check certificate validity:
   ```bash
   openssl x509 -in ./nginx/ssl/fullchain.pem -text -noout
   ```

3. Test SSL configuration:
   ```bash
   curl -I https://yourdomain.com
   ```

#### 5. Memory Issues

**Problem**: Containers being killed or OOM errors.

**Solutions**:
1. Check resource usage:
   ```bash
   docker stats
   ```

2. Increase container memory limits or reduce worker count:
   ```yaml
   backend:
     deploy:
       resources:
         limits:
           memory: 1G
   ```

3. Optimize Gunicorn workers:
   ```python
   # gunicorn.conf.py
   workers = 2  # Reduce if memory constrained
   ```

#### 6. Celery Tasks Not Running

**Problem**: Background tasks not executing.

**Solutions**:
1. Check Celery worker logs:
   ```bash
   docker-compose -f docker-compose.prod.yml logs celery
   ```

2. Verify Redis connection:
   ```bash
   docker-compose -f docker-compose.prod.yml exec celery \
     python -c "from app.celery import app; print(app.control.ping())"
   ```

3. Check task queue:
   ```bash
   docker-compose -f docker-compose.prod.yml exec celery \
     celery -A app inspect active
   ```

---

## Related Documentation

- [Production Checklist](../deployment/production-checklist.md) - Complete deployment checklist
- [Cloud Providers](../deployment/cloud-providers.md) - Platform-specific deployment guides
- [Environment Variables](../configuration/environment-variables.md) - Complete env var reference
- [Docker Configuration](../configuration/docker.md) - Docker setup guide
- [Backend Architecture](../architecture/backend.md) - Backend architecture overview
- [Frontend Architecture](../architecture/frontend.md) - Frontend architecture overview
