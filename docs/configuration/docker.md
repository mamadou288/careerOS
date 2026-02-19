# Docker Configuration

This document provides a comprehensive reference for Docker configuration in the Django + Nuxt Monorepo Starter. It covers all services, their configuration options, volumes, networking, and common operations.

## Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Services Reference](#services-reference)
  - [Database Services](#database-services)
  - [Backend Services](#backend-services)
  - [Frontend Service](#frontend-service)
- [Volumes](#volumes)
- [Networking](#networking)
- [Environment Variables](#environment-variables)
- [Dockerfiles](#dockerfiles)
  - [Backend Dockerfile](#backend-dockerfile)
  - [Frontend Dockerfile](#frontend-dockerfile)
- [Common Operations](#common-operations)
- [Development vs Production](#development-vs-production)
- [Troubleshooting](#troubleshooting)
- [Best Practices](#best-practices)
- [Related Documentation](#related-documentation)

---

## Overview

The monorepo uses Docker Compose to orchestrate all services in a unified development and deployment environment.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     monorepo_network (bridge)                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────┐    ┌──────────┐    ┌──────────────────────────┐   │
│  │    db    │    │  redis   │    │        backend           │   │
│  │(postgres)│    │ (cache)  │    │       (Django)           │   │
│  │  :5432   │    │  :6379   │    │        :8000             │   │
│  └────┬─────┘    └────┬─────┘    └────────────┬─────────────┘   │
│       │               │                       │                  │
│       │               │          ┌────────────┼────────────┐     │
│       │               │          │            │            │     │
│  ┌────┴───────────────┴──────────┴───┐  ┌─────┴────┐ ┌─────┴───┐│
│  │           celery                   │  │ celery-  │ │frontend ││
│  │          (worker)                  │  │   beat   │ │ (Nuxt)  ││
│  │                                    │  │(scheduler)│ │  :3000  ││
│  └────────────────────────────────────┘  └──────────┘ └─────────┘│
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Key Features

| Feature | Description |
|---------|-------------|
| **Service Orchestration** | Single `docker-compose.yml` manages all services |
| **Health Checks** | Database and Redis verify availability before dependent services start |
| **Hot Reloading** | Source code mounted for development live-reload |
| **Persistent Data** | Named volumes preserve database and Redis data |
| **Isolated Network** | Bridge network for inter-service communication |

---

## Quick Start

### Start All Services

```bash
# Start all services with build
docker-compose up --build

# Start in detached mode (background)
docker-compose up -d --build

# Using Makefile
make docker-up
```

### Initial Setup

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Start services
docker-compose up --build -d

# 3. Run migrations
docker-compose exec backend python manage.py migrate

# 4. Create superuser
docker-compose exec backend python manage.py createsuperuser
```

### Service URLs

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Nuxt application |
| Backend | http://localhost:8000 | Django API |
| Admin | http://localhost:8000/admin/ | Django admin panel |
| API Docs | http://localhost:8000/api/docs/ | API documentation |

---

## Services Reference

### Database Services

#### PostgreSQL (`db`)

PostgreSQL 14 database service for persistent data storage.

```yaml
db:
  image: postgres:14
  container_name: monorepo_db
  restart: unless-stopped
  ports:
    - "${POSTGRESQL_PORT:-5432}:5432"
```

| Configuration | Default | Description |
|--------------|---------|-------------|
| Image | `postgres:14` | PostgreSQL version 14 |
| Container Name | `monorepo_db` | Fixed container name |
| Restart Policy | `unless-stopped` | Auto-restart unless manually stopped |
| Port | `5432` | Default PostgreSQL port |

**Environment Variables:**

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_DB` | `monorepo_db` | Database name |
| `POSTGRES_USER` | `monorepo_user` | Database username |
| `POSTGRES_PASSWORD` | `monorepo_password` | Database password |

**Health Check:**

```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U ${POSTGRESQL_USER:-monorepo_user} -d ${POSTGRESQL_DBNAME:-monorepo_db}"]
  interval: 10s
  timeout: 5s
  retries: 5
  start_period: 10s
```

**Volumes:**

| Volume | Mount Point | Purpose |
|--------|-------------|---------|
| `postgres_data` | `/var/lib/postgresql/data` | Persistent database storage |

**Database Initialization Scripts:**

To run custom SQL on first container creation:

```yaml
# Uncomment in docker-compose.yml
volumes:
  - ./apps/backend/docker/postgres/init:/docker-entrypoint-initdb.d
```

Create scripts in `apps/backend/docker/postgres/init/`:

```sql
-- 01-init.sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
```

---

#### Redis (`redis`)

Redis 7 Alpine for caching and Celery message broker.

```yaml
redis:
  image: redis:7-alpine
  container_name: monorepo_redis
  restart: unless-stopped
  ports:
    - "${REDIS_PORT:-6379}:6379"
```

| Configuration | Default | Description |
|--------------|---------|-------------|
| Image | `redis:7-alpine` | Lightweight Redis 7 |
| Container Name | `monorepo_redis` | Fixed container name |
| Restart Policy | `unless-stopped` | Auto-restart unless manually stopped |
| Port | `6379` | Default Redis port |

**Command:**

```yaml
command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD:-monorepo_password}
```

| Flag | Description |
|------|-------------|
| `--appendonly yes` | Enable append-only file persistence |
| `--requirepass` | Require password authentication |

**Health Check:**

```yaml
healthcheck:
  test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD:-monorepo_password}", "ping"]
  interval: 10s
  timeout: 5s
  retries: 5
  start_period: 10s
```

**Volumes:**

| Volume | Mount Point | Purpose |
|--------|-------------|---------|
| `redis_data` | `/data` | Persistent Redis data |

---

### Backend Services

#### Django Backend (`backend`)

Main Django application server.

```yaml
backend:
  build:
    context: ./apps/backend
    dockerfile: Dockerfile
  container_name: monorepo_backend
  restart: unless-stopped
  command: python manage.py runserver 0.0.0.0:8000
  ports:
    - "${BACKEND_PORT:-8000}:8000"
```

| Configuration | Default | Description |
|--------------|---------|-------------|
| Build Context | `./apps/backend` | Backend source directory |
| Dockerfile | `Dockerfile` | Backend Dockerfile |
| Container Name | `monorepo_backend` | Fixed container name |
| Port | `8000` | Django development server port |

**Environment Variables:**

| Variable | Value | Description |
|----------|-------|-------------|
| `DEBUG` | `${DEBUG:-1}` | Django debug mode |
| `PORT` | `8000` | Server port |
| `DJANGO_SETTINGS_MODULE` | `app.settings` | Django settings module |
| `POSTGRESQL_HOST` | `db` | Docker service name for database |
| `POSTGRESQL_PORT` | `5432` | Database port |
| `REDIS_HOST` | `redis` | Docker service name for Redis |
| `REDIS_PORT` | `6379` | Redis port |
| `FRONTEND_URL` | `http://localhost:${FRONTEND_PORT:-3000}` | Frontend URL for CORS |

**Volumes:**

| Volume | Mount Point | Purpose |
|--------|-------------|---------|
| `./apps/backend` | `/app` | Source code (development hot-reload) |
| `backend_static` | `/app/staticfiles` | Collected static files |
| `backend_media` | `/app/media` | User-uploaded media files |

**Dependencies:**

```yaml
depends_on:
  db:
    condition: service_healthy
  redis:
    condition: service_healthy
```

The backend service waits for both `db` and `redis` health checks to pass before starting.

---

#### Celery Worker (`celery`)

Background task worker for async job processing.

```yaml
celery:
  build:
    context: ./apps/backend
    dockerfile: Dockerfile
  container_name: monorepo_celery
  restart: unless-stopped
  command: celery -A app worker -l info
```

| Configuration | Default | Description |
|--------------|---------|-------------|
| Build Context | `./apps/backend` | Same as backend |
| Container Name | `monorepo_celery` | Fixed container name |
| Command | `celery -A app worker -l info` | Run Celery worker |

**Command Options:**

| Option | Description |
|--------|-------------|
| `-A app` | Celery application module |
| `worker` | Run as worker |
| `-l info` | Log level info |

**Volumes:**

| Volume | Mount Point | Purpose |
|--------|-------------|---------|
| `./apps/backend` | `/app` | Source code for task definitions |
| `backend_media` | `/app/media` | Access to media files for processing |

---

#### Celery Beat (`celery-beat`)

Periodic task scheduler.

```yaml
celery-beat:
  build:
    context: ./apps/backend
    dockerfile: Dockerfile
  container_name: monorepo_celery_beat
  restart: unless-stopped
  command: celery -A app beat -l info
```

| Configuration | Default | Description |
|--------------|---------|-------------|
| Container Name | `monorepo_celery_beat` | Fixed container name |
| Command | `celery -A app beat -l info` | Run Celery beat scheduler |

**Command Options:**

| Option | Description |
|--------|-------------|
| `-A app` | Celery application module |
| `beat` | Run as beat scheduler |
| `-l info` | Log level info |

---

### Frontend Service

#### Nuxt Frontend (`frontend`)

Nuxt 4 application server.

```yaml
frontend:
  build:
    context: ./apps/frontend
    dockerfile: Dockerfile
  container_name: monorepo_frontend
  restart: unless-stopped
  command: npm run dev
  ports:
    - "${FRONTEND_PORT:-3000}:3000"
```

| Configuration | Default | Description |
|--------------|---------|-------------|
| Build Context | `./apps/frontend` | Frontend source directory |
| Dockerfile | `Dockerfile` | Frontend Dockerfile |
| Container Name | `monorepo_frontend` | Fixed container name |
| Port | `3000` | Nuxt development server port |

**Environment Variables:**

| Variable | Value | Description |
|----------|-------|-------------|
| `NODE_ENV` | `${NODE_ENV:-development}` | Node.js environment |
| `BASE_URL` | `http://backend:8000/api` | API URL (Docker service name) |
| `NUXT_BASE_URL` | `http://backend:8000/api` | API URL (Nuxt alias) |
| `HOST` | `0.0.0.0` | Bind to all interfaces |

**Volumes:**

| Volume | Mount Point | Purpose |
|--------|-------------|---------|
| `./apps/frontend` | `/app` | Source code (development hot-reload) |
| `/app/node_modules` | Anonymous volume | Preserve container node_modules |
| `/app/.nuxt` | Anonymous volume | Preserve Nuxt build cache |

---

## Volumes

Named volumes provide persistent storage across container restarts.

### Volume Definitions

```yaml
volumes:
  postgres_data:    # PostgreSQL database files
  redis_data:       # Redis persistence
  backend_static:   # Django static files
  backend_media:    # User uploads
```

### Volume Management

```bash
# List all volumes
docker volume ls | grep monorepo

# Inspect a volume
docker volume inspect monorepo-django-nuxt_postgres_data

# Backup PostgreSQL data
docker-compose exec db pg_dump -U monorepo_user monorepo_db > backup.sql

# Restore PostgreSQL data
cat backup.sql | docker-compose exec -T db psql -U monorepo_user monorepo_db

# Remove all volumes (WARNING: Deletes all data!)
docker-compose down -v
# Or use Makefile
make docker-clean
```

---

## Networking

### Network Configuration

```yaml
networks:
  monorepo_network:
    driver: bridge
```

All services connect to `monorepo_network`, enabling:

- **Service Discovery**: Use service names as hostnames (e.g., `db`, `redis`, `backend`)
- **Isolation**: Services isolated from host network
- **Port Mapping**: Only specified ports exposed to host

### Service Communication

| From | To | Hostname | Port |
|------|-----|----------|------|
| Backend | PostgreSQL | `db` | `5432` |
| Backend | Redis | `redis` | `6379` |
| Frontend | Backend | `backend` | `8000` |
| Celery | PostgreSQL | `db` | `5432` |
| Celery | Redis | `redis` | `6379` |
| Celery Beat | Redis | `redis` | `6379` |

### External Access

Services are accessed from the host via mapped ports:

| Service | Host URL | Container Port |
|---------|----------|----------------|
| Frontend | `http://localhost:3000` | `3000` |
| Backend | `http://localhost:8000` | `8000` |
| PostgreSQL | `localhost:5432` | `5432` |
| Redis | `localhost:6379` | `6379` |

---

## Environment Variables

### Docker-Specific Configuration

When running with Docker Compose, use Docker service names instead of `localhost`:

```bash
# .env for Docker
POSTGRESQL_HOST=db
REDIS_HOST=redis
BASE_URL=http://backend:8000/api
NUXT_BASE_URL=http://backend:8000/api

# Frontend URL remains localhost (accessed from browser)
FRONTEND_URL=http://localhost:3000
```

### Port Configuration

Override default ports using environment variables:

```bash
# .env
POSTGRESQL_PORT=5433    # Change PostgreSQL port
REDIS_PORT=6380         # Change Redis port
BACKEND_PORT=8001       # Change backend port
FRONTEND_PORT=3001      # Change frontend port
```

### Credentials

```bash
# Database credentials
POSTGRESQL_DBNAME=myapp_db
POSTGRESQL_USER=myapp_user
POSTGRESQL_PASSWORD=secure_password

# Redis password
REDIS_PASSWORD=secure_redis_password
```

---

## Dockerfiles

### Backend Dockerfile

Location: `apps/backend/Dockerfile`

```dockerfile
# Base image
FROM python:3.13-slim

# Environment settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    libcairo2-dev \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    gcc g++ pkg-config \
    libpq-dev \
    libjpeg-dev libpng-dev \
    curl gnupg \
    && apt-get clean

# Install Node.js (for Postman collection generation)
RUN curl -fsSL https://deb.nodesource.com/setup_lts.x | bash - \
    && apt-get install -y nodejs

# Python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . /app/

# Create directories and collect static files
RUN mkdir -p /app/staticfiles /app/media
RUN python manage.py collectstatic --noinput

# Security: non-root user
RUN adduser --disabled-password --gecos '' appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

**Key Features:**

| Feature | Description |
|---------|-------------|
| Python 3.13 Slim | Latest Python with minimal image size |
| WeasyPrint Support | Cairo and Pango libraries for PDF generation |
| Node.js LTS | For Postman collection generation |
| Non-root User | Security best practice |
| Static Collection | Pre-collected static files |

---

### Frontend Dockerfile

Location: `apps/frontend/Dockerfile`

```dockerfile
# Multi-stage build

# Base stage
FROM node:22-slim AS base
ENV NODE_ENV=production
ENV HOST=0.0.0.0
ENV PORT=3000
WORKDIR /app

# Dependencies stage
FROM base AS deps
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

# Build stage
FROM base AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM base AS runner
WORKDIR /app
RUN addgroup --system --gid 1001 nodejs && \
    adduser --system --uid 1001 nuxtuser
COPY --from=builder --chown=nuxtuser:nodejs /app/.output ./.output
USER nuxtuser
EXPOSE 3000
CMD ["node", ".output/server/index.mjs"]
```

**Key Features:**

| Feature | Description |
|---------|-------------|
| Multi-stage Build | Smaller final image (~100MB vs ~500MB) |
| Node.js 22 Slim | Latest LTS with minimal image size |
| Optimized Layers | Separate dependency and build stages |
| Non-root User | Security best practice |
| Production Build | Pre-built Nuxt application |

---

## Common Operations

### Service Management

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# Restart a specific service
docker-compose restart backend

# Rebuild and start
docker-compose up --build -d

# View running containers
docker-compose ps
```

### Logs

```bash
# All services logs
docker-compose logs

# Follow logs
docker-compose logs -f

# Specific service logs
docker-compose logs backend
docker-compose logs -f frontend

# Using Makefile
make docker-logs
```

### Executing Commands

```bash
# Django shell
docker-compose exec backend python manage.py shell

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Run tests
docker-compose exec backend python manage.py test

# Frontend shell
docker-compose exec frontend sh
```

### Database Operations

```bash
# Access PostgreSQL shell
docker-compose exec db psql -U monorepo_user -d monorepo_db

# Backup database
docker-compose exec db pg_dump -U monorepo_user monorepo_db > backup.sql

# Restore database
cat backup.sql | docker-compose exec -T db psql -U monorepo_user monorepo_db

# Reset database
docker-compose exec backend python manage.py flush --no-input
docker-compose exec backend python manage.py migrate
```

### Redis Operations

```bash
# Access Redis CLI
docker-compose exec redis redis-cli -a monorepo_password

# Flush Redis cache
docker-compose exec redis redis-cli -a monorepo_password FLUSHALL

# Monitor Redis commands
docker-compose exec redis redis-cli -a monorepo_password MONITOR
```

---

## Development vs Production

### Development Configuration

The default `docker-compose.yml` is optimized for development:

| Feature | Development Setting |
|---------|---------------------|
| Hot Reload | Source code mounted as volumes |
| Debug Mode | `DEBUG=1` |
| Dev Server | `python manage.py runserver` |
| Node Env | `NODE_ENV=development` |
| Exposed Ports | All services accessible on host |

### Production Configuration

For production, create a `docker-compose.prod.yml` override:

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  backend:
    command: gunicorn app.wsgi:application --bind 0.0.0.0:8000 --workers 4
    volumes:
      # Remove source code mount
      - backend_static:/app/staticfiles
      - backend_media:/app/media
    environment:
      - DEBUG=0
      - DJANGO_SETTINGS_MODULE=app.settings

  frontend:
    command: node .output/server/index.mjs
    volumes: []  # Remove source code mount
    environment:
      - NODE_ENV=production

  celery:
    volumes:
      - backend_media:/app/media  # Only media, no source mount

  celery-beat:
    volumes: []  # No source mount needed
```

**Run Production:**

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Production Checklist

| Item | Description |
|------|-------------|
| `DEBUG=False` | Disable Django debug mode |
| `SECRET_KEY` | Set secure, random secret key |
| `ALLOWED_HOSTS` | Configure production domains |
| Remove Volumes | Don't mount source code |
| Use Gunicorn | Replace dev server with Gunicorn |
| SSL/TLS | Add reverse proxy (nginx) for HTTPS |
| Resource Limits | Set memory and CPU limits |

---

## Troubleshooting

### Container Won't Start

**Check logs:**
```bash
docker-compose logs backend
docker-compose logs --tail=50 frontend
```

**Check container status:**
```bash
docker-compose ps
docker ps -a
```

### Database Connection Errors

**Symptoms:** `OperationalError: could not connect to server`

**Solutions:**

1. Verify database is healthy:
```bash
docker-compose ps db
docker-compose logs db
```

2. Check credentials:
```bash
docker-compose exec backend env | grep POSTGRESQL
```

3. Wait for database readiness:
```bash
# Health check should handle this, but verify
docker-compose exec db pg_isready -U monorepo_user
```

### Port Already in Use

**Symptoms:** `Bind for 0.0.0.0:8000 failed: port is already allocated`

**Solutions:**

1. Find process using port:
```bash
lsof -i :8000
# or
netstat -tulpn | grep 8000
```

2. Kill process or change port:
```bash
# Change port in .env
BACKEND_PORT=8001
```

### Volume Permission Errors

**Symptoms:** Permission denied errors on mounted volumes

**Solutions:**

1. Check file ownership:
```bash
ls -la apps/backend
```

2. Fix permissions:
```bash
sudo chown -R $(whoami):$(whoami) apps/
```

3. For persistent issues, use named volumes instead of bind mounts

### Frontend Can't Connect to Backend

**Symptoms:** Network errors, CORS errors

**Solutions:**

1. Verify service names:
```bash
# Inside frontend container
docker-compose exec frontend ping backend
```

2. Check environment variables:
```bash
docker-compose exec frontend env | grep URL
```

3. Verify CORS configuration:
```bash
docker-compose exec backend python -c "from django.conf import settings; print(settings.CORS_ALLOWED_ORIGINS)"
```

### Reset Everything

```bash
# Stop and remove containers, networks, volumes
docker-compose down -v

# Remove all images
docker-compose down --rmi all

# Clean Docker system
docker system prune -a --volumes

# Fresh start
docker-compose up --build
```

---

## Best Practices

### Security

| Practice | Implementation |
|----------|---------------|
| Non-root users | Both Dockerfiles create non-root users |
| No secrets in images | Use environment variables or secrets |
| Minimal base images | Use `slim` and `alpine` variants |
| Pin versions | Use specific tags (e.g., `postgres:14`, not `latest`) |
| Health checks | All services have health checks |

### Performance

| Practice | Implementation |
|----------|---------------|
| Multi-stage builds | Frontend uses multi-stage for smaller image |
| Layer caching | Dependencies copied before source code |
| Named volumes | Use named volumes for persistent data |
| Resource limits | Set in production compose file |

### Development

| Practice | Implementation |
|----------|---------------|
| Bind mounts | Mount source code for hot-reload |
| Anonymous volumes | Preserve node_modules in container |
| Depends on | Ensure service startup order |
| Health checks | Wait for dependencies to be ready |

---

## Related Documentation

- [Environment Variables](./environment-variables.md) - Complete environment configuration reference
- [Enable/Disable Features](./enable-disable-features.md) - Feature toggle reference
- [Installation Guide](../getting-started/installation.md) - Initial setup instructions
- [Production Deployment](../deployment/production-checklist.md) - Production readiness guide
- [Backend Architecture](../architecture/backend.md) - Django application structure
- [Frontend Architecture](../architecture/frontend.md) - Nuxt application structure
