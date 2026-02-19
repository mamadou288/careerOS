# Troubleshooting Guide

This comprehensive guide helps you diagnose and resolve common issues with the Django + Nuxt Monorepo Starter. Issues are organized by category for easy navigation.

## Table of Contents

- [Setup Issues](#setup-issues)
- [Docker Issues](#docker-issues)
- [Database Issues](#database-issues)
- [Redis Issues](#redis-issues)
- [Backend Issues (Django)](#backend-issues-django)
- [Frontend Issues (Nuxt)](#frontend-issues-nuxt)
- [Authentication Issues](#authentication-issues)
- [Celery & Task Queue Issues](#celery--task-queue-issues)
- [Environment & Configuration Issues](#environment--configuration-issues)
- [CORS & API Issues](#cors--api-issues)
- [Performance Issues](#performance-issues)
- [Production Deployment Issues](#production-deployment-issues)
- [Getting Help](#getting-help)

---

## Setup Issues

### Make Command Not Found

**Problem:** Running `make setup` returns "make: command not found"

**Cause:** Make is not installed on your system.

**Solution:**

```bash
# macOS (Xcode Command Line Tools)
xcode-select --install

# Ubuntu/Debian
sudo apt-get update && sudo apt-get install build-essential

# Windows (use WSL or install via Chocolatey)
choco install make
```

### Setup Fails to Copy .env File

**Problem:** `make setup` completes but `.env` file doesn't exist.

**Cause:** `.env.example` may be missing or permissions issue.

**Solution:**

```bash
# Check if .env.example exists
ls -la .env.example

# Manually copy if needed
cp .env.example .env

# Check permissions
chmod 644 .env
```

### Python Version Too Old

**Problem:** Error mentioning Python version incompatibility.

**Cause:** Python version is below 3.11.

**Solution:**

```bash
# Check current version
python --version

# Install Python 3.11+ via pyenv (recommended)
curl https://pyenv.run | bash
pyenv install 3.11.6
pyenv local 3.11.6

# Or via package manager
# macOS: brew install python@3.11
# Ubuntu: sudo apt install python3.11
```

### Node.js Version Too Old

**Problem:** npm install fails with engine compatibility errors.

**Cause:** Node.js version is below 18.

**Solution:**

```bash
# Check current version
node --version

# Install via nvm (recommended)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 18
nvm use 18

# Verify
node --version  # Should show v18.x.x or higher
```

### Virtual Environment Activation Issues

**Problem:** Python packages not found after installation.

**Cause:** Virtual environment not activated.

**Solution:**

```bash
# Navigate to backend directory
cd apps/backend

# Activate virtual environment
# macOS/Linux:
source .venv/bin/activate

# Windows:
.venv\Scripts\activate

# Verify activation (should show path to .venv)
which python

# If .venv doesn't exist, create it
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Docker Issues

### Docker Compose Not Found

**Problem:** `docker-compose` command not found.

**Cause:** Docker Compose not installed or using newer Docker version.

**Solution:**

```bash
# For Docker Desktop (newer versions), use:
docker compose up --build

# Or install docker-compose standalone
# See: https://docs.docker.com/compose/install/

# Check both commands
docker-compose version
docker compose version
```

### Containers Won't Start

**Problem:** `docker-compose up` fails or containers exit immediately.

**Cause:** Various issues - port conflicts, missing images, or configuration errors.

**Solution:**

```bash
# Check container status
docker-compose ps -a

# View detailed logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs db
docker-compose logs frontend

# Check for port conflicts
lsof -i :8000
lsof -i :3000
lsof -i :5432
lsof -i :6379

# Rebuild from scratch
docker-compose down -v
docker-compose up --build
```

### Port Already in Use

**Problem:** Error "port is already allocated" or "address already in use".

**Cause:** Another process or previous container is using the port.

**Solution:**

```bash
# Find process using the port
lsof -i :8000  # Backend
lsof -i :3000  # Frontend
lsof -i :5432  # PostgreSQL
lsof -i :6379  # Redis

# Kill the process
kill -9 <PID>

# Or stop all Docker containers
docker stop $(docker ps -q)

# If it's a dangling Docker container
docker-compose down
docker system prune -f
```

### Container Keeps Restarting

**Problem:** Container starts and immediately restarts in a loop.

**Cause:** Application crash, missing dependencies, or configuration error.

**Solution:**

```bash
# Check the restart count
docker-compose ps

# View crash logs
docker-compose logs --tail=100 backend

# Run container interactively to see error
docker-compose run --rm backend bash

# Inside container, try running the app manually
python manage.py check
python manage.py runserver 0.0.0.0:8000
```

### Docker Build Fails

**Problem:** `docker-compose build` fails with errors.

**Cause:** Dockerfile issues, network problems, or dependency conflicts.

**Solution:**

```bash
# Build with no cache
docker-compose build --no-cache

# Build specific service
docker-compose build --no-cache backend

# Check Dockerfile syntax
# Ensure all files referenced in COPY exist

# Clear Docker cache
docker system prune -a

# Check disk space
docker system df
```

### Permission Denied on Volume Mounts (Linux)

**Problem:** "Permission denied" errors when containers try to write to mounted volumes.

**Cause:** User ID mismatch between container and host.

**Solution:**

```bash
# Fix ownership
sudo chown -R $USER:$USER apps/

# Or run container with current user
docker-compose run --user $(id -u):$(id -g) backend python manage.py migrate

# For persistent fix, update Dockerfile to use non-root user
# Or use FIXUID: https://github.com/boxboat/fixuid
```

### Docker Network Issues

**Problem:** Containers can't communicate with each other.

**Cause:** Network configuration or DNS resolution issues.

**Solution:**

```bash
# Verify network exists
docker network ls | grep monorepo

# Recreate network
docker-compose down
docker network prune -f
docker-compose up

# Test connectivity from backend to db
docker-compose exec backend ping db

# Verify DNS resolution
docker-compose exec backend nslookup db
```

---

## Database Issues

### Database Connection Refused

**Problem:** Django can't connect to PostgreSQL - "connection refused" error.

**Cause:** Database not running, wrong host/port, or network issues.

**Solution:**

```bash
# Check if database is running
# Docker:
docker-compose ps db
docker-compose logs db

# Local:
sudo systemctl status postgresql  # Linux
brew services list | grep postgresql  # macOS

# Verify connection settings in .env
cat .env | grep POSTGRESQL

# Test connection manually
# Docker:
docker-compose exec db psql -U postgres -d myapp_db

# Local:
psql -h localhost -U postgres -d myapp_db
```

**For Docker:** Ensure `POSTGRESQL_HOST=db` (not `localhost`)

**For Local:** Ensure `POSTGRESQL_HOST=localhost`

### Authentication Failed

**Problem:** "password authentication failed for user" error.

**Cause:** Wrong credentials in environment variables.

**Solution:**

```bash
# Check current credentials in .env
grep POSTGRESQL .env

# For Docker, verify database was created with correct creds
docker-compose exec db psql -U postgres -c "\du"

# Reset database (WARNING: destroys data)
docker-compose down -v
docker-compose up -d db
docker-compose exec db psql -U postgres -c "CREATE DATABASE myapp_db;"
```

### Database Does Not Exist

**Problem:** "database 'myapp_db' does not exist" error.

**Cause:** Database was never created.

**Solution:**

```bash
# Create database
# Docker:
docker-compose exec db psql -U postgres -c "CREATE DATABASE myapp_db;"

# Local:
createdb -U postgres myapp_db

# Or with psql:
psql -U postgres -c "CREATE DATABASE myapp_db;"
```

### Migrations Not Applied

**Problem:** "relation does not exist" or "table not found" errors.

**Cause:** Database migrations haven't been run.

**Solution:**

```bash
# Run migrations
# Docker:
docker-compose exec backend python manage.py migrate

# Local:
cd apps/backend
source .venv/bin/activate
python manage.py migrate

# If migrations are corrupted
python manage.py showmigrations  # See current state
python manage.py migrate --fake-initial  # Mark initial as done
```

### Migration Conflicts

**Problem:** "Conflicting migrations detected" error.

**Cause:** Multiple migrations created from different branches.

**Solution:**

```bash
# Show migration status
python manage.py showmigrations

# Merge migrations (if on same app)
python manage.py makemigrations --merge

# If merge fails, you may need to manually resolve:
# 1. Delete conflicting migrations
# 2. Run makemigrations again
# 3. Apply migrations
```

### Cannot Drop Database (Active Connections)

**Problem:** Can't drop database due to active connections.

**Cause:** Active Django connections or other processes.

**Solution:**

```bash
# Docker - stop all containers first
docker-compose down

# Then recreate
docker-compose up -d db
docker-compose exec db psql -U postgres -c "DROP DATABASE IF EXISTS myapp_db;"
docker-compose exec db psql -U postgres -c "CREATE DATABASE myapp_db;"

# Local - terminate connections first
psql -U postgres -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'myapp_db' AND pid <> pg_backend_pid();"
psql -U postgres -c "DROP DATABASE myapp_db;"
```

---

## Redis Issues

### Redis Connection Refused

**Problem:** "Connection refused" when connecting to Redis.

**Cause:** Redis not running or wrong host/port.

**Solution:**

```bash
# Check if Redis is running
# Docker:
docker-compose ps redis
docker-compose logs redis

# Local:
redis-cli ping  # Should return PONG

# Start Redis if needed
# Docker:
docker-compose up -d redis

# Local (macOS):
brew services start redis

# Local (Linux):
sudo systemctl start redis
```

### Redis Authentication Error

**Problem:** "NOAUTH Authentication required" or "invalid password".

**Cause:** Redis password mismatch.

**Solution:**

```bash
# Check password in .env
grep REDIS_PASSWORD .env

# Test with password
redis-cli -a your_password ping

# For Docker, check docker-compose.yml matches .env
# The default password is set in docker-compose.yml

# Connect with password
docker-compose exec redis redis-cli -a monorepo_password
```

### Redis Memory Full

**Problem:** "OOM command not allowed when used memory > 'maxmemory'".

**Cause:** Redis has hit its memory limit.

**Solution:**

```bash
# Check memory usage
docker-compose exec redis redis-cli INFO memory

# Clear cache
docker-compose exec redis redis-cli FLUSHALL

# Increase memory limit in docker-compose.yml
# Add under redis service:
#   command: redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru
```

---

## Backend Issues (Django)

### ModuleNotFoundError

**Problem:** "ModuleNotFoundError: No module named 'xxx'".

**Cause:** Python package not installed or virtual environment not activated.

**Solution:**

```bash
# Ensure virtual environment is activated
source apps/backend/.venv/bin/activate

# Install dependencies
pip install -r apps/backend/requirements.txt

# If specific package missing
pip install package_name

# For Docker
docker-compose exec backend pip install -r requirements.txt
docker-compose restart backend
```

### ImproperlyConfigured Error

**Problem:** Django raises ImproperlyConfigured exception.

**Cause:** Missing or invalid configuration in settings.

**Solution:**

```bash
# Check environment variables
python -c "import os; print(os.environ.get('DJANGO_SETTINGS_MODULE'))"

# Verify settings
cd apps/backend
python manage.py check

# Check for missing .env values
cat .env | grep -E "^(SECRET_KEY|DEBUG|POSTGRESQL)"
```

### Static Files Not Found (404)

**Problem:** CSS, JS, or images return 404 in production mode.

**Cause:** Static files not collected or not served correctly.

**Solution:**

```bash
# Collect static files
# Docker:
docker-compose exec backend python manage.py collectstatic --noinput

# Local:
cd apps/backend
python manage.py collectstatic --noinput

# Verify static files exist
ls apps/backend/staticfiles/

# In development, ensure DEBUG=True
grep DEBUG .env
```

### Django Admin Not Loading Styles

**Problem:** Django admin page loads but looks unstyled.

**Cause:** Static files not collected or STATIC_URL misconfigured.

**Solution:**

```bash
# Collect static files
python manage.py collectstatic --noinput

# Check STATIC_URL in settings
python -c "from django.conf import settings; print(settings.STATIC_URL)"

# Verify admin static files exist
ls apps/backend/staticfiles/admin/
```

### Celery Tasks Not Running

See [Celery & Task Queue Issues](#celery--task-queue-issues) section.

---

## Frontend Issues (Nuxt)

### npm Install Fails

**Problem:** `npm install` fails with errors.

**Cause:** Package conflicts, cache issues, or version incompatibility.

**Solution:**

```bash
# Clear npm cache
npm cache clean --force

# Remove node_modules and lock file
rm -rf apps/frontend/node_modules
rm apps/frontend/package-lock.json

# Reinstall
cd apps/frontend
npm install

# If still failing, try with legacy peer deps
npm install --legacy-peer-deps
```

### Nuxt Build Fails

**Problem:** `npm run build` or `npm run dev` fails.

**Cause:** TypeScript errors, missing dependencies, or configuration issues.

**Solution:**

```bash
# Check for TypeScript errors
cd apps/frontend
npm run typecheck

# Check nuxt.config.ts syntax
# Look for any import errors

# Clear Nuxt cache
rm -rf .nuxt .output

# Rebuild
npm run dev
```

### ENOENT: No Such File or Directory

**Problem:** Build fails with "ENOENT" errors for missing files.

**Cause:** File referenced in configuration doesn't exist.

**Solution:**

```bash
# Check if file exists
ls -la apps/frontend/layers/

# Verify layer paths in nuxt.config.ts
# All extends paths must exist

# Common missing files:
# - tailwind.config.ts
# - Layer nuxt.config.ts files
```

### Hydration Mismatch

**Problem:** Console warning about hydration mismatch.

**Cause:** Server-rendered HTML doesn't match client-side rendering.

**Solution:**

```javascript
// Wrap client-only content in <ClientOnly>
<template>
  <ClientOnly>
    <DateTimeComponent />
  </ClientOnly>
</template>

// Or use .client.vue for client-only components
// components/MyComponent.client.vue
```

### Port 3000 EADDRINUSE

**Problem:** "EADDRINUSE: address already in use :::3000".

**Cause:** Another process is using port 3000.

**Solution:**

```bash
# Find process using port 3000
lsof -i :3000

# Kill it
kill -9 <PID>

# Or change the port
# In nuxt.config.ts:
export default defineNuxtConfig({
  devServer: {
    port: 3001
  }
})
```

### Frontend Can't Reach Backend API

**Problem:** API calls fail with network errors or CORS errors.

**Cause:** Wrong API URL or CORS not configured.

**Solution:**

```bash
# Check BASE_URL in .env
grep BASE_URL .env

# For Docker, should be:
BASE_URL=http://backend:8000/api

# For local development, should be:
BASE_URL=http://localhost:8000/api

# Also verify backend CORS settings
grep FRONTEND_URL .env
```

See also [CORS & API Issues](#cors--api-issues).

---

## Authentication Issues

### JWT Token Invalid or Expired

**Problem:** "Token is invalid or expired" error.

**Cause:** Access token expired or malformed.

**Solution:**

```javascript
// Ensure your frontend refreshes tokens automatically
// Check token lifetimes in .env:
TOKEN_ACCESS_LIFETIME_SECONDS=900      // 15 minutes
TOKEN_REFRESH_LIFETIME_SECONDS=86400   // 24 hours

// Clear stored tokens and re-login
localStorage.removeItem('access_token');
localStorage.removeItem('refresh_token');
```

### Login Returns 401 Unauthorized

**Problem:** Valid credentials return 401 error.

**Cause:** Account locked, credentials wrong, or email not verified.

**Solution:**

```bash
# Check if user exists and is active
docker-compose exec backend python manage.py shell

# In shell:
from app_users.models import AppUser
user = AppUser.objects.filter(email='test@example.com').first()
print(f"Active: {user.is_active}")
print(f"Verified: {user.email_verified}")
print(f"Locked: {user.is_account_locked()}")

# Unlock account if locked
user.failed_login_attempts = 0
user.lockout_until = None
user.save()
```

### OAuth/Social Login Not Working

**Problem:** Google, GitHub, or Microsoft OAuth returns errors.

**Cause:** Missing or invalid OAuth credentials.

**Solution:**

1. Verify OAuth credentials in `.env`:
```bash
grep -E "(GOOGLE|GITHUB|MICROSOFT)" .env
```

2. Check callback URLs are registered in provider console
3. See [OAuth Setup Guide](./OAUTH_SETUP.md) for detailed configuration

### Password Reset Email Not Received

**Problem:** Password reset request doesn't send email.

**Cause:** Email backend not configured or email sending disabled.

**Solution:**

```bash
# Check email configuration
grep EMAIL .env

# For development, use console backend to see emails in logs
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Check if emails are in Django logs
docker-compose logs backend | grep -i email
```

---

## Celery & Task Queue Issues

### Celery Worker Not Starting

**Problem:** Celery container exits or worker doesn't start.

**Cause:** Configuration error or cannot connect to broker.

**Solution:**

```bash
# Check Celery logs
docker-compose logs celery

# Verify Redis connection
docker-compose exec celery python -c "from app.celery import app; print(app.control.inspect().ping())"

# Start worker manually to see errors
docker-compose run --rm celery celery -A app worker -l debug
```

### Tasks Not Executing

**Problem:** Tasks are queued but never run.

**Cause:** No worker consuming tasks or wrong queue.

**Solution:**

```bash
# Check if worker is running
docker-compose ps celery

# Check queue for pending tasks
docker-compose exec backend python manage.py shell
>>> from django_celery_results.models import TaskResult
>>> TaskResult.objects.filter(status='PENDING').count()

# Verify worker is consuming from correct queue
docker-compose logs celery | grep -i "ready"
```

### Celery Beat Not Scheduling

**Problem:** Periodic tasks not being scheduled.

**Cause:** Celery Beat not running or schedule not configured.

**Solution:**

```bash
# Check if beat is running
docker-compose ps celery-beat

# View beat logs
docker-compose logs celery-beat

# Verify schedule in Django admin
# Navigate to: /admin/django_celery_beat/periodictask/

# Restart beat
docker-compose restart celery-beat
```

---

## Environment & Configuration Issues

### .env File Not Loading

**Problem:** Environment variables not being read.

**Cause:** File not found or wrong format.

**Solution:**

```bash
# Verify .env exists
ls -la .env

# Check file format (no spaces around =)
cat .env | head -10

# Correct format:
DEBUG=True

# Incorrect format:
DEBUG = True

# For Docker, verify env_file in docker-compose.yml
docker-compose config | grep env_file
```

### Wrong Environment Being Used

**Problem:** Production settings used in development or vice versa.

**Cause:** ENVIRONMENT variable set incorrectly.

**Solution:**

```bash
# Check current environment
grep ENVIRONMENT .env

# Should be:
# local/development: ENVIRONMENT=local
# production: ENVIRONMENT=production

# Verify DEBUG setting matches
grep DEBUG .env
# local: DEBUG=True
# production: DEBUG=False
```

### Secret Key Not Set

**Problem:** "The SECRET_KEY setting must not be empty" error.

**Cause:** SECRET_KEY not set in production.

**Solution:**

```bash
# Generate a new secret key
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Add to .env
SECRET_KEY=your-generated-key-here

# For production, use a strong, unique key
```

---

## CORS & API Issues

### CORS Error: No 'Access-Control-Allow-Origin'

**Problem:** Browser blocks API requests due to CORS policy.

**Cause:** Frontend URL not in allowed origins.

**Solution:**

```bash
# Verify FRONTEND_URL in .env
grep FRONTEND_URL .env

# Should match your frontend URL exactly
FRONTEND_URL=http://localhost:3000

# For multiple origins, check Django settings
# apps/backend/app/settings.py should have:
CORS_ALLOWED_ORIGINS = [os.environ.get('FRONTEND_URL')]
```

### API Returns HTML Instead of JSON

**Problem:** API endpoints return HTML error page instead of JSON.

**Cause:** Wrong content type or unhandled exception.

**Solution:**

```bash
# Ensure Accept header is set
curl -H "Accept: application/json" http://localhost:8000/api/endpoint/

# Check DEBUG setting
grep DEBUG .env

# With DEBUG=True, you'll see detailed error pages
# With DEBUG=False, check logs for errors
docker-compose logs backend
```

### 403 Forbidden on POST/PUT/DELETE

**Problem:** Safe methods (GET) work but mutation methods fail with 403.

**Cause:** CSRF token missing or invalid.

**Solution:**

```javascript
// Ensure CSRF token is included in requests
// For API calls, use Token or JWT authentication instead of session

// If using session auth, include CSRF token:
const csrfToken = document.cookie
  .split('; ')
  .find(row => row.startsWith('csrftoken='))
  ?.split('=')[1];

fetch('/api/endpoint/', {
  method: 'POST',
  headers: {
    'X-CSRFToken': csrfToken,
    'Content-Type': 'application/json'
  }
});
```

---

## Performance Issues

### Slow Page Loads

**Problem:** Pages take too long to load.

**Cause:** Various - N+1 queries, large payloads, or missing caching.

**Solution:**

```bash
# Check for N+1 queries
# Install django-debug-toolbar for local development
pip install django-debug-toolbar

# Enable in settings (already included if DEBUG=True)
# Check query count in toolbar

# Use select_related and prefetch_related
# In your views/serializers:
queryset = Model.objects.select_related('foreign_key').prefetch_related('many_to_many')
```

### High Memory Usage

**Problem:** Docker containers using too much memory.

**Cause:** Memory leaks or insufficient limits.

**Solution:**

```bash
# Check container memory usage
docker stats

# Add memory limits in docker-compose.yml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 512M

# For Celery workers, limit concurrency
celery -A app worker -l info --concurrency=2
```

### Database Connection Pool Exhausted

**Problem:** "too many connections" error from PostgreSQL.

**Cause:** Connection pool limit exceeded.

**Solution:**

```bash
# Check current connections
docker-compose exec db psql -U postgres -c "SELECT count(*) FROM pg_stat_activity;"

# Increase pool size in Django settings
# apps/backend/app/settings.py:
DATABASES = {
    'default': {
        ...
        'CONN_MAX_AGE': 600,
        'OPTIONS': {
            'MAX_CONNS': 20
        }
    }
}

# Or increase PostgreSQL max_connections
docker-compose exec db psql -U postgres -c "SHOW max_connections;"
```

---

## Production Deployment Issues

### Application Won't Start in Production

**Problem:** Works locally but fails in production.

**Cause:** Missing environment variables or configuration.

**Solution:**

```bash
# Verify all required environment variables are set
# Required for production:
DEBUG=False
SECRET_KEY=your-secure-key
ALLOWED_HOSTS=yourdomain.com
POSTGRESQL_HOST=your-db-host

# Check Django configuration
python manage.py check --deploy

# Common issues:
# - Missing SECRET_KEY
# - ALLOWED_HOSTS not set
# - Database credentials wrong
```

### Static Files 404 in Production

**Problem:** All static files return 404.

**Cause:** Static files not collected or not served.

**Solution:**

```bash
# Collect static files
python manage.py collectstatic --noinput

# Verify STATIC_ROOT
python -c "from django.conf import settings; print(settings.STATIC_ROOT)"

# Ensure web server (nginx) is configured to serve static files
# Or use whitenoise for Django to serve static files:
pip install whitenoise
# Add to MIDDLEWARE in settings.py:
'whitenoise.middleware.WhiteNoiseMiddleware',
```

### SSL/HTTPS Issues

**Problem:** Site not loading over HTTPS or mixed content warnings.

**Cause:** SSL not configured or hardcoded HTTP URLs.

**Solution:**

```bash
# Ensure Django knows it's behind a proxy
# Add to settings.py:
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True

# Update .env URLs to use HTTPS
FRONTEND_URL=https://yourdomain.com
BASE_URL=https://api.yourdomain.com

# Check for hardcoded http:// in code
grep -r "http://" apps/ --include="*.py" --include="*.ts" --include="*.vue"
```

### Health Check Endpoint Failing

**Problem:** Load balancer health checks fail.

**Cause:** Health check endpoint not configured or returning errors.

**Solution:**

```python
# Ensure health check endpoint exists
# apps/backend/app/urls.py:
urlpatterns = [
    path('health/', lambda r: JsonResponse({'status': 'ok'})),
    # ... other urls
]

# Or use django-health-check package
pip install django-health-check
```

---

## Getting Help

### Collect Diagnostic Information

Before asking for help, gather this information:

```bash
# System info
uname -a
docker --version
python --version
node --version

# Container status
docker-compose ps

# Recent logs
docker-compose logs --tail=50 backend
docker-compose logs --tail=50 frontend
docker-compose logs --tail=50 db

# Environment (redact sensitive values)
cat .env | grep -v PASSWORD | grep -v SECRET | grep -v KEY
```

### Useful Debug Commands

```bash
# Django shell for debugging
docker-compose exec backend python manage.py shell

# Database shell
docker-compose exec db psql -U postgres -d myapp_db

# Redis CLI
docker-compose exec redis redis-cli

# Check Django configuration
docker-compose exec backend python manage.py check

# Test email configuration
docker-compose exec backend python manage.py sendtestemail your@email.com
```

### Where to Get Help

1. **Check existing documentation:**
   - [Installation Guide](./getting-started/installation.md)
   - [Configuration Guide](./getting-started/configuration.md)
   - [OAuth Setup Guide](./OAUTH_SETUP.md)

2. **Search for similar issues:**
   - Check the repository's issue tracker
   - Search Stack Overflow for error messages

3. **Open a new issue** with:
   - Clear description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - Diagnostic information (see above)
   - Error messages and logs

---

## Quick Reference

### Common Commands

| Issue | Command |
|-------|---------|
| Reset everything | `make docker-clean && make setup` |
| Rebuild containers | `docker-compose down && docker-compose up --build` |
| Run migrations | `docker-compose exec backend python manage.py migrate` |
| Check logs | `docker-compose logs -f [service]` |
| Access Django shell | `docker-compose exec backend python manage.py shell` |
| Access database | `docker-compose exec db psql -U postgres` |
| Clear cache | `docker-compose exec redis redis-cli FLUSHALL` |
| Run tests | `make test` |

### Environment Checklist

| Setting | Local | Production |
|---------|-------|------------|
| DEBUG | True | False |
| SECRET_KEY | Optional | Required (unique) |
| POSTGRESQL_HOST | localhost / db | Production host |
| ALLOWED_HOSTS | localhost,127.0.0.1 | Your domains |
| EMAIL_BACKEND | console | smtp |

---

## Related Documentation

- [Installation Guide](./getting-started/installation.md) - Initial setup
- [Configuration Guide](./getting-started/configuration.md) - Environment configuration
- [Docker Configuration](./configuration/docker.md) - Docker-specific settings
- [Environment Variables](./configuration/environment-variables.md) - Complete configuration reference
- [Authentication](./features/authentication.md) - JWT token troubleshooting
- [Background Jobs](./features/background-jobs.md) - Celery troubleshooting
- [Production Checklist](./deployment/production-checklist.md) - Production readiness
