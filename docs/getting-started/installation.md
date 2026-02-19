# Installation Guide

This guide covers the complete installation process for the Django + Nuxt Monorepo Starter, including both Docker-based and local development setups.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Docker Installation (Recommended)](#docker-installation-recommended)
- [Local Development Setup](#local-development-setup)
- [Verify Installation](#verify-installation)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before installing, ensure you have the following tools installed on your system:

### Required for All Setups

| Tool | Minimum Version | Check Command | Installation |
|------|-----------------|---------------|--------------|
| Git | 2.0+ | `git --version` | [git-scm.com](https://git-scm.com/) |

### For Docker Setup (Recommended)

| Tool | Minimum Version | Check Command | Installation |
|------|-----------------|---------------|--------------|
| Docker | 20.10+ | `docker --version` | [docker.com](https://docs.docker.com/get-docker/) |
| Docker Compose | 2.0+ | `docker compose version` | Included with Docker Desktop |

### For Local Development

| Tool | Minimum Version | Check Command | Installation |
|------|-----------------|---------------|--------------|
| Python | 3.11+ | `python --version` | [python.org](https://www.python.org/downloads/) |
| Node.js | 18.0+ | `node --version` | [nodejs.org](https://nodejs.org/) |
| npm | 9.0+ | `npm --version` | Included with Node.js |
| PostgreSQL | 14+ | `psql --version` | [postgresql.org](https://www.postgresql.org/download/) |
| Redis | 7+ | `redis-server --version` | [redis.io](https://redis.io/download/) |

---

## Quick Start

The fastest way to get started is using the one-command setup:

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd monorepo-django-nuxt-starter

# 2. Run automated setup
make setup

# 3. Start development servers
make dev
```

This will:
- Copy `.env.example` to `.env`
- Install Python dependencies in a virtual environment
- Install Node.js dependencies
- Prepare the development environment

---

## Docker Installation (Recommended)

Docker provides the most consistent development experience across all platforms and handles all dependencies automatically.

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd monorepo-django-nuxt-starter
```

### Step 2: Configure Environment

```bash
# Copy the environment template
cp .env.example .env
```

Edit `.env` to configure your settings. The defaults work for Docker development, but you may want to review:

```bash
# Key settings for Docker
ENVIRONMENT=local
DEBUG=True

# These are automatically set by docker-compose
# POSTGRESQL_HOST=db
# REDIS_HOST=redis
```

### Step 3: Start Docker Services

```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode (background)
docker-compose up --build -d
```

This starts the following services:

| Service | Container Name | Port | Description |
|---------|---------------|------|-------------|
| db | monorepo_db | 5432 | PostgreSQL 14 database |
| redis | monorepo_redis | 6379 | Redis 7 cache/broker |
| backend | monorepo_backend | 8000 | Django application |
| frontend | monorepo_frontend | 3000 | Nuxt application |
| celery | monorepo_celery | - | Celery background worker |
| celery-beat | monorepo_celery_beat | - | Celery task scheduler |

### Step 4: Run Initial Migrations

In a new terminal (or after services are running):

```bash
# Run database migrations
docker-compose exec backend python manage.py migrate

# Create an admin user
docker-compose exec backend python manage.py createsuperuser
```

### Step 5: Verify Installation

Open your browser and check:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/api/
- **Django Admin**: http://localhost:8000/admin/
- **API Documentation**: http://localhost:8000/api/docs/

### Docker Commands Reference

```bash
# Start containers
docker-compose up -d

# Stop containers
docker-compose down

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend

# Restart all services
docker-compose restart

# Rebuild after dependency changes
docker-compose up --build

# Access Django shell
docker-compose exec backend python manage.py shell

# Access PostgreSQL shell
docker-compose exec db psql -U postgres -d myapp_db

# Run tests in container
docker-compose exec backend python manage.py test
```

---

## Local Development Setup

For developers who prefer running services directly on their machine.

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd monorepo-django-nuxt-starter
```

### Step 2: Configure Environment

```bash
# Copy the environment template
cp .env.example .env
```

Edit `.env` for local development:

```bash
# Environment
ENVIRONMENT=local
DEBUG=True

# Database (local PostgreSQL)
POSTGRESQL_DBNAME=myapp_db
POSTGRESQL_USER=postgres
POSTGRESQL_PASSWORD=postgres
POSTGRESQL_HOST=localhost
POSTGRESQL_PORT=5432

# Redis (local)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# URLs
BASE_URL=http://localhost:8000/api
NUXT_BASE_URL=http://localhost:8000/api
FRONTEND_URL=http://localhost:3000
```

### Step 3: Set Up PostgreSQL

Create a database for the application:

```bash
# Connect to PostgreSQL
psql -U postgres

# Create the database
CREATE DATABASE myapp_db;

# Exit
\q
```

Or using the command line:

```bash
createdb -U postgres myapp_db
```

### Step 4: Set Up Redis

Ensure Redis is running:

```bash
# macOS (Homebrew)
brew services start redis

# Linux (systemd)
sudo systemctl start redis

# Verify Redis is running
redis-cli ping
# Expected output: PONG
```

### Step 5: Backend Setup (Django)

```bash
# Navigate to backend directory
cd apps/backend

# Create Python virtual environment
python -m venv .venv

# Activate virtual environment
# macOS/Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Run database migrations
python manage.py migrate

# Create superuser for admin access
python manage.py createsuperuser

# Start the development server
python manage.py runserver
```

The Django server will be available at http://localhost:8000

### Step 6: Frontend Setup (Nuxt)

In a new terminal:

```bash
# Navigate to frontend directory
cd apps/frontend

# Install Node.js dependencies
npm install

# Start the development server
npm run dev
```

The Nuxt server will be available at http://localhost:3000

### Step 7: Start Celery (Optional)

For background task processing, start Celery workers:

```bash
# In the backend directory with activated virtualenv
cd apps/backend
source .venv/bin/activate

# Start the worker
celery -A app worker -l info

# In another terminal, start the beat scheduler (for periodic tasks)
celery -A app beat -l info
```

---

## Verify Installation

After completing the installation, verify everything is working:

### Health Checks

| Check | Command/URL | Expected Result |
|-------|-------------|-----------------|
| Frontend | http://localhost:3000 | Nuxt welcome page or app |
| Backend API | http://localhost:8000/api/ | API response |
| Django Admin | http://localhost:8000/admin/ | Login page |
| API Docs | http://localhost:8000/api/docs/ | Swagger UI |

### Run Tests

```bash
# Using Make (recommended)
make test

# Or run individually
make test-backend    # Django tests
make test-frontend   # Frontend build check
```

### Check Database Connection

```bash
# Django management command
cd apps/backend
python manage.py check

# Or with Docker
docker-compose exec backend python manage.py check
```

---

## Troubleshooting

### Common Issues

#### Port Already in Use

If you see "port already in use" errors:

```bash
# Find what's using the port
lsof -i :8000  # Backend
lsof -i :3000  # Frontend
lsof -i :5432  # PostgreSQL
lsof -i :6379  # Redis

# Kill the process
kill -9 <PID>
```

#### Docker: Database Connection Refused

If the backend can't connect to the database:

```bash
# Check if database is healthy
docker-compose ps

# View database logs
docker-compose logs db

# Restart the database
docker-compose restart db

# Wait and restart backend
docker-compose restart backend
```

#### Docker: Permission Denied on Volume Mounts

On Linux, you may need to set permissions:

```bash
# Fix permissions
sudo chown -R $USER:$USER apps/

# Or run with user flag
docker-compose run --user $(id -u):$(id -g) backend python manage.py migrate
```

#### Python: Module Not Found

If Python packages aren't found:

```bash
# Ensure virtual environment is activated
source apps/backend/.venv/bin/activate

# Reinstall dependencies
pip install -r apps/backend/requirements.txt
```

#### Node.js: EACCES Permission Errors

Fix npm permissions:

```bash
# Option 1: Use a Node version manager (recommended)
# Install nvm: https://github.com/nvm-sh/nvm

# Option 2: Change npm's default directory
mkdir ~/.npm-global
npm config set prefix '~/.npm-global'
# Add to ~/.bashrc or ~/.zshrc:
export PATH=~/.npm-global/bin:$PATH
```

#### Migrations: Database Tables Missing

If you see errors about missing tables:

```bash
# Run migrations
make migrate

# Or with Docker
docker-compose exec backend python manage.py migrate

# If migrations are corrupted, reset (WARNING: deletes data)
docker-compose down -v
docker-compose up -d
docker-compose exec backend python manage.py migrate
```

#### Redis: Connection Refused

Ensure Redis is running:

```bash
# Check Redis status
redis-cli ping

# Start Redis (varies by OS)
# macOS: brew services start redis
# Linux: sudo systemctl start redis
# Docker: docker-compose up -d redis
```

### Getting Help

If you're still having issues:

1. Check the [Configuration Guide](./configuration.md) for environment setup
2. Review the [First Run Guide](./first-run.md) for initial setup steps
3. Check the main [README](../../README.md) for additional troubleshooting
4. Open an issue on the repository with:
   - Your operating system and version
   - Output of `docker --version` or `python --version`
   - The full error message

---

## Next Steps

After successful installation:

1. **Configure your environment**: Review [Configuration Guide](./configuration.md)
2. **Complete first-time setup**: Follow [First Run Guide](./first-run.md)
3. **Explore the architecture**: Read [Architecture Overview](../architecture/overview.md)
4. **Learn available features**: Browse [Features Documentation](../features/)

---

## Related Documentation

- [Configuration Guide](./configuration.md) - Environment variables and settings
- [First Run Guide](./first-run.md) - First-time setup walkthrough
- [Docker Configuration](../configuration/docker.md) - Detailed Docker setup
- [Environment Variables](../configuration/environment-variables.md) - Complete variable reference
