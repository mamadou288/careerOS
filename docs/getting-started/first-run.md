# First Run Guide

This guide walks you through the first-time setup after installation, ensuring all services are properly configured and operational.

## Table of Contents

- [Overview](#overview)
- [Pre-Flight Checklist](#pre-flight-checklist)
- [Step 1: Start Services](#step-1-start-services)
- [Step 2: Initialize Database](#step-2-initialize-database)
- [Step 3: Create Admin Account](#step-3-create-admin-account)
- [Step 4: Verify Services](#step-4-verify-services)
- [Step 5: Access the Application](#step-5-access-the-application)
- [Step 6: Load Sample Data (Optional)](#step-6-load-sample-data-optional)
- [First Run Walkthrough](#first-run-walkthrough)
- [Common First-Time Tasks](#common-first-time-tasks)
- [Troubleshooting First Run Issues](#troubleshooting-first-run-issues)
- [Next Steps](#next-steps)

---

## Overview

After completing the [Installation Guide](./installation.md), this guide will help you:

1. **Start all services** - Launch backend, frontend, and supporting services
2. **Initialize the database** - Run migrations to create database schema
3. **Create an admin account** - Set up your first superuser
4. **Verify everything works** - Confirm all services are healthy
5. **Access the application** - Log in and explore the features

**Estimated time**: 10-15 minutes

---

## Pre-Flight Checklist

Before starting, verify your environment is ready:

### Environment File

```bash
# Confirm .env file exists
ls -la .env

# If not, create it
cp .env.example .env
```

### Docker Setup (Recommended)

| Check | Command | Expected |
|-------|---------|----------|
| Docker running | `docker info` | System info displayed |
| Docker Compose | `docker compose version` | Version 2.0+ |
| No conflicting containers | `docker ps` | No containers on ports 3000, 8000, 5432, 6379 |

### Local Development Setup

| Check | Command | Expected |
|-------|---------|----------|
| Python environment | `python --version` | 3.11+ |
| Node.js | `node --version` | 18.0+ |
| PostgreSQL running | `pg_isready` | Accepting connections |
| Redis running | `redis-cli ping` | PONG |
| Database exists | `psql -d myapp_db -c "SELECT 1;"` | Success |

---

## Step 1: Start Services

### Option A: Docker (Recommended)

```bash
# Start all services in detached mode
make docker-up

# Or using docker-compose directly
docker-compose up -d

# Watch the logs to monitor startup
docker-compose logs -f
```

Wait until you see all services reporting as healthy (usually 30-60 seconds):

```
monorepo_db      | database system is ready to accept connections
monorepo_redis   | Ready to accept connections
monorepo_backend | Starting development server at http://0.0.0.0:8000/
monorepo_frontend| Listening on http://0.0.0.0:3000
```

**Verify services are running:**

```bash
# Check all containers are running
docker-compose ps

# Expected output:
# NAME                 STATUS          PORTS
# monorepo_db          running         0.0.0.0:5432->5432/tcp
# monorepo_redis       running         0.0.0.0:6379->6379/tcp
# monorepo_backend     running         0.0.0.0:8000->8000/tcp
# monorepo_frontend    running         0.0.0.0:3000->3000/tcp
# monorepo_celery      running
# monorepo_celery_beat running
```

### Option B: Local Development

**Terminal 1 - Backend:**

```bash
cd apps/backend
source .venv/bin/activate
python manage.py runserver
```

**Terminal 2 - Frontend:**

```bash
cd apps/frontend
npm run dev
```

**Terminal 3 - Celery Worker (Optional):**

```bash
cd apps/backend
source .venv/bin/activate
celery -A app worker -l info
```

**Terminal 4 - Celery Beat (Optional):**

```bash
cd apps/backend
source .venv/bin/activate
celery -A app beat -l info
```

---

## Step 2: Initialize Database

Run database migrations to create all required tables:

### Docker

```bash
# Run all migrations
docker-compose exec backend python manage.py migrate

# You should see output like:
# Operations to perform:
#   Apply all migrations: admin, app_users, auth, contenttypes, ...
# Running migrations:
#   Applying contenttypes.0001_initial... OK
#   Applying auth.0001_initial... OK
#   Applying app_users.0001_initial... OK
#   ...
```

### Local Development

```bash
cd apps/backend
source .venv/bin/activate
python manage.py migrate
```

### Using Make

```bash
# Works for both Docker and local setups
make migrate
```

**Verify migrations applied:**

```bash
# Check migration status
docker-compose exec backend python manage.py showmigrations

# All migrations should show [X] indicating they're applied
```

---

## Step 3: Create Admin Account

Create a superuser account to access Django Admin and manage the application:

### Docker

```bash
docker-compose exec backend python manage.py createsuperuser
```

### Local Development

```bash
cd apps/backend
source .venv/bin/activate
python manage.py createsuperuser
```

### Using Make

```bash
make createsuperuser
```

You'll be prompted for:

```
Email address: admin@example.com
Password:
Password (again):
```

**Requirements:**
- Email: Must be a valid email format
- Password: Minimum 8 characters

**Note:** Remember these credentials - you'll use them to access Django Admin and the application.

---

## Step 4: Verify Services

Run health checks to confirm all services are operational:

### Service Health Check Table

| Service | URL | Expected Result |
|---------|-----|-----------------|
| Frontend | http://localhost:3000 | Nuxt application loads |
| Backend API | http://localhost:8000/api/ | JSON response |
| Django Admin | http://localhost:8000/admin/ | Login page |
| API Documentation | http://localhost:8000/api/docs/ | Swagger UI |

### Command-Line Health Checks

```bash
# Check backend health
curl -s http://localhost:8000/api/ | head -c 100

# Check frontend
curl -s http://localhost:3000 | head -c 100

# Check database connection
docker-compose exec backend python manage.py check --database default
# Expected: System check identified no issues.

# Check Redis connection
docker-compose exec redis redis-cli ping
# Expected: PONG
```

### Automated Health Check Script

```bash
# Quick health check for all services
echo "Checking Frontend..." && curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 && echo ""
echo "Checking Backend API..." && curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/ && echo ""
echo "Checking Django Admin..." && curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/admin/ && echo ""
echo "Checking API Docs..." && curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/docs/ && echo ""
```

All should return `200`.

---

## Step 5: Access the Application

### Django Admin

1. Open http://localhost:8000/admin/
2. Log in with your superuser credentials
3. Explore the admin interface

**Key Admin Sections:**
- **Users**: Manage user accounts
- **Organizations**: Multi-tenant organization management
- **Roles & Permissions**: RBAC configuration
- **Feature Flags**: Enable/disable features (if django-waffle is configured)

### API Documentation

1. Open http://localhost:8000/api/docs/
2. Explore available API endpoints
3. Try out endpoints using the "Try it out" button

**Authentication for API Testing:**
1. Click "Authorize" button
2. Use token-based authentication (see [Authentication Guide](../features/authentication.md))

### Frontend Application

1. Open http://localhost:3000
2. You should see the Nuxt application
3. Navigate to the login page and sign in

**Default Pages:**
- Home: http://localhost:3000
- Login: http://localhost:3000/login (if auth layer is enabled)
- Demo: http://localhost:3000/demo (if demo layer is enabled)

---

## Step 6: Load Sample Data (Optional)

For development and testing, you can load sample data.

### Create Test Users

```bash
# Create additional test users via Django shell
docker-compose exec backend python manage.py shell
```

```python
from app_users.models import User

# Create a test user
User.objects.create_user(
    email='testuser@example.com',
    password='testpassword123',
    first_name='Test',
    last_name='User'
)

print("Test user created successfully!")
exit()
```

### Create Test Organization

```python
# In Django shell
from organizations.models import Organization
from app_users.models import User

# Get admin user
admin = User.objects.get(email='admin@example.com')

# Create organization
org = Organization.objects.create(
    name='Test Organization',
    created_by=admin
)

# Add admin to organization
org.members.add(admin)

print(f"Organization '{org.name}' created!")
exit()
```

### Using Fixtures (If Available)

```bash
# Load fixtures if they exist
docker-compose exec backend python manage.py loaddata initial_data

# Or for specific fixtures
docker-compose exec backend python manage.py loaddata app_users/fixtures/sample_users.json
```

---

## First Run Walkthrough

This is a complete walkthrough from zero to working application:

### Complete First Run Script (Docker)

```bash
#!/bin/bash
echo "=== Django + Nuxt First Run Setup ==="

# 1. Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# 2. Start services
echo "Starting Docker services..."
docker-compose up -d

# 3. Wait for services to be ready
echo "Waiting for services to start (30 seconds)..."
sleep 30

# 4. Run migrations
echo "Running database migrations..."
docker-compose exec -T backend python manage.py migrate

# 5. Verify services
echo "Verifying services..."
docker-compose ps

echo ""
echo "=== Setup Complete ==="
echo "Next: Run 'docker-compose exec backend python manage.py createsuperuser'"
echo ""
echo "Access URLs:"
echo "  Frontend:    http://localhost:3000"
echo "  Backend API: http://localhost:8000/api/"
echo "  Admin:       http://localhost:8000/admin/"
echo "  API Docs:    http://localhost:8000/api/docs/"
```

### Complete First Run Script (Local)

```bash
#!/bin/bash
echo "=== Django + Nuxt First Run Setup (Local) ==="

# 1. Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# 2. Backend setup
echo "Setting up backend..."
cd apps/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate

echo ""
echo "Creating superuser..."
python manage.py createsuperuser

cd ../..

# 3. Frontend setup
echo "Setting up frontend..."
cd apps/frontend
npm install
cd ../..

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Start servers:"
echo "  Terminal 1: cd apps/backend && source .venv/bin/activate && python manage.py runserver"
echo "  Terminal 2: cd apps/frontend && npm run dev"
echo ""
echo "Access URLs:"
echo "  Frontend:    http://localhost:3000"
echo "  Backend API: http://localhost:8000/api/"
echo "  Admin:       http://localhost:8000/admin/"
echo "  API Docs:    http://localhost:8000/api/docs/"
```

---

## Common First-Time Tasks

### Set Up Feature Flags

If using django-waffle for feature flags:

```bash
# Access Django shell
docker-compose exec backend python manage.py shell
```

```python
from waffle.models import Flag

# Create a feature flag
Flag.objects.create(
    name='new_dashboard',
    everyone=False,  # Disabled by default
    note='New dashboard feature'
)

print("Feature flag created!")
exit()
```

See [Feature Flags Guide](../features/feature-flags.md) for more details.

### Configure Email (Development)

For development, emails are printed to console by default. To test actual email sending:

1. Use a service like [Mailtrap](https://mailtrap.io/) for testing
2. Update `.env`:

```bash
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.mailtrap.io
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_mailtrap_user
EMAIL_HOST_PASSWORD=your_mailtrap_password
APP_SEND_EMAILS_IN_DEV=True
```

3. Restart the backend service

### Run Tests

Verify the codebase is working correctly:

```bash
# Run all tests
make test

# Backend tests only
make test-backend

# Frontend tests only
make test-frontend
```

### Enable HTTPS for Local Development

For testing HTTPS features locally:

1. Generate self-signed certificates
2. Configure a reverse proxy (nginx/caddy)
3. Update `.env` URLs to use `https://`

---

## Troubleshooting First Run Issues

### Database Connection Failed

**Symptom:** `django.db.utils.OperationalError: could not connect to server`

**Solutions:**

```bash
# Docker: Check if database container is running
docker-compose ps db

# Docker: Check database logs
docker-compose logs db

# Docker: Restart database
docker-compose restart db

# Local: Ensure PostgreSQL is running
pg_isready

# Local: Check database exists
psql -l | grep myapp_db
```

### Port Already in Use

**Symptom:** `Error starting userland proxy: listen tcp4 0.0.0.0:3000: bind: address already in use`

**Solutions:**

```bash
# Find process using the port
lsof -i :3000
lsof -i :8000
lsof -i :5432
lsof -i :6379

# Kill the process
kill -9 <PID>

# Or use different ports in docker-compose.yml
```

### Migration Errors

**Symptom:** `django.db.migrations.exceptions.InconsistentMigrationHistory`

**Solutions:**

```bash
# Docker: Reset the database (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d
docker-compose exec backend python manage.py migrate

# Check for pending migrations
docker-compose exec backend python manage.py showmigrations

# Make migrations if needed
docker-compose exec backend python manage.py makemigrations
```

### Frontend Not Loading

**Symptom:** Cannot access http://localhost:3000

**Solutions:**

```bash
# Docker: Check frontend logs
docker-compose logs frontend

# Docker: Restart frontend
docker-compose restart frontend

# Local: Check for Node errors
cd apps/frontend
npm run dev

# Check if correct Node version
node --version  # Should be 18+
```

### Backend API Returns 500 Error

**Symptom:** API calls return Internal Server Error

**Solutions:**

```bash
# Check backend logs
docker-compose logs backend

# Check Django for configuration issues
docker-compose exec backend python manage.py check

# Verify environment variables
docker-compose exec backend python manage.py shell
>>> import os
>>> print(os.environ.get('DEBUG'))
>>> print(os.environ.get('POSTGRESQL_HOST'))
```

### Redis Connection Refused

**Symptom:** `redis.exceptions.ConnectionError: Error connecting to redis`

**Solutions:**

```bash
# Docker: Check Redis container
docker-compose ps redis
docker-compose logs redis

# Docker: Restart Redis
docker-compose restart redis

# Local: Ensure Redis is running
redis-cli ping

# Check Redis configuration in .env
echo $REDIS_HOST
echo $REDIS_PORT
```

### Celery Tasks Not Running

**Symptom:** Background tasks are not processing

**Solutions:**

```bash
# Docker: Check Celery logs
docker-compose logs celery
docker-compose logs celery-beat

# Docker: Restart Celery services
docker-compose restart celery celery-beat

# Verify Celery can connect to Redis
docker-compose exec celery celery -A app inspect ping
```

---

## Next Steps

After completing your first run:

### Explore the Documentation

1. **[Architecture Overview](../architecture/overview.md)** - Understand system design
2. **[Features Documentation](../features/)** - Learn available features
3. **[Configuration Guide](./configuration.md)** - Customize settings

### Start Developing

1. **[Add a New API Endpoint](../cookbooks/add-new-api-endpoint.md)** - Extend the backend
2. **[Add a New Frontend Layer](../cookbooks/add-new-frontend-layer.md)** - Customize the frontend
3. **[Add a New Model](../cookbooks/add-new-model.md)** - Work with Django models

### Prepare for Production

1. **[Production Checklist](../deployment/production-checklist.md)** - Security and performance
2. **[Cloud Deployment](../deployment/cloud-providers.md)** - Deploy to cloud providers
3. **[Environment Variables](../configuration/environment-variables.md)** - Production configuration

---

## Quick Reference Card

### Essential Commands

| Task | Docker | Local |
|------|--------|-------|
| Start services | `make docker-up` | `make dev` |
| Stop services | `docker-compose down` | Ctrl+C |
| View logs | `docker-compose logs -f` | Terminal output |
| Run migrations | `make migrate` | `make migrate` |
| Create superuser | `make createsuperuser` | `make createsuperuser` |
| Open Django shell | `make shell` | `make shell` |
| Run tests | `make test` | `make test` |

### Important URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000/api/ |
| Django Admin | http://localhost:8000/admin/ |
| API Docs (Swagger) | http://localhost:8000/api/docs/ |
| API Docs (ReDoc) | http://localhost:8000/api/redoc/ |

### Default Credentials

| Type | Value |
|------|-------|
| Superuser Email | (created in Step 3) |
| Superuser Password | (created in Step 3) |
| Database User | `postgres` |
| Database Password | `postgres` |
| Database Name | `myapp_db` |

---

## Related Documentation

- [Installation Guide](./installation.md) - Complete installation instructions
- [Configuration Guide](./configuration.md) - Environment variables and settings
- [Architecture Overview](../architecture/overview.md) - System architecture
- [Features Documentation](../features/) - Available features
- [Cookbooks](../cookbooks/) - Step-by-step tutorials
