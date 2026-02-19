# Django + Nuxt Monorepo Starter

A production-ready monorepo template combining Django 5.1 backend with Nuxt 4 frontend. Features unified Docker orchestration, development tooling, and best practices for full-stack application development.

## Overview

This monorepo provides a complete full-stack starter template with:

- **Backend**: Django 5.1.6 with Django REST Framework, JWT authentication, Celery async tasks, and multi-tenant support
- **Frontend**: Nuxt 4 with TypeScript, Tailwind CSS v4, Nuxt UI v4, and modular layers architecture
- **Infrastructure**: Docker Compose orchestration, PostgreSQL, Redis, unified development commands

## Features

### Backend (Django)

- **User Management** - Email-based authentication, profile management, password policies
- **Social Authentication** - OAuth login with Google, GitHub, and Microsoft via django-allauth
- **Role-Based Access Control** - Granular permissions, role management, time-based assignments
- **Security** - JWT authentication, account lockout, password expiration, audit logging
- **Multi-Tenant Support** - Organization-based tenant isolation
- **Async Tasks** - Celery with Redis for background job processing
- **API-First Design** - RESTful API with Django REST Framework

### Frontend (Nuxt)

- **Modern Stack** - Nuxt 4, Vue 3 Composition API, TypeScript
- **UI Framework** - Nuxt UI v4 with Tailwind CSS v4
- **Modular Architecture** - Layers for base components, authentication, site layout, and demo
- **State Management** - Pinia with persistence
- **Internationalization** - Built-in i18n support (EN/FR)

### Monorepo Tooling

- **Unified Commands** - Makefile with consistent developer experience
- **Docker Orchestration** - Single docker-compose for all services
- **Environment Management** - Centralized .env configuration
- **Code Quality** - Pre-commit hooks, linting, formatting
- **E2E Testing** - Playwright with isolated Docker environment and MailHog email testing

## Prerequisites

- **Node.js** >= 18.0.0
- **Python** >= 3.11
- **Docker** and **Docker Compose** (for containerized development)
- **PostgreSQL** 14+ (if running locally without Docker)
- **Redis** 7+ (if running locally without Docker)

## Quick Start (5 Minutes)

Get the project running in under 5 minutes with these steps.

### Step 1: Clone and Setup (~2 minutes)

```bash
# Clone the repository
git clone <your-repo-url>
cd monorepo-django-nuxt-starter

# Run setup (copies .env, installs dependencies)
make setup
```

**Verification:** You should see "Setup complete!" at the end.

### Step 2: Start Development (~1 minute)

Choose one of these options:

**Option A: Local Development** (requires Python 3.11+ and Node.js 18+)
```bash
# Start both frontend and backend servers
make dev
```

**Option B: Docker** (recommended for first-time setup)
```bash
# Start all services with Docker
make docker-up
```

**Verification:** Wait for both services to start (you'll see server output in terminal).

### Step 3: Verify Everything Works (~1 minute)

Open these URLs in your browser:

| Service | URL | What You Should See |
|---------|-----|---------------------|
| Frontend | http://localhost:3000 | Nuxt application with login page |
| Backend API | http://localhost:8000/api/ | JSON response with API endpoints |
| Django Admin | http://localhost:8000/admin/ | Django admin login page |
| API Docs (Swagger) | http://localhost:8000/api/docs/ | Interactive API documentation |
| API Docs (ReDoc) | http://localhost:8000/api/redoc/ | API reference documentation |

**Troubleshooting:** If something doesn't work, see [Troubleshooting](#troubleshooting) or the [Troubleshooting Guide](./docs/TROUBLESHOOTING.md).

## Setup

### Option 1: Docker (Recommended)

The easiest way to get started is with Docker:

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Start all services
docker-compose up --build

# 3. Run migrations (in a new terminal)
docker-compose exec backend python manage.py migrate

# 4. Create superuser
docker-compose exec backend python manage.py createsuperuser
```

### Option 2: Local Development

#### Backend Setup

```bash
# Navigate to backend
cd apps/backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start server
python manage.py runserver
```

#### Frontend Setup

```bash
# Navigate to frontend
cd apps/frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

## Development

### Available Commands

Run `make help` to see all available commands:

```bash
# Setup
make setup              # One-command project setup
make install            # Install all dependencies
make install-backend    # Install Python dependencies
make install-frontend   # Install Node.js dependencies

# Development
make dev                # Start all development servers
make dev-backend        # Start Django server only
make dev-frontend       # Start Nuxt server only
make dev-docker         # Start with Docker Compose

# Testing
make test               # Run all tests
make test-backend       # Run Django tests
make test-frontend      # Run frontend build check

# E2E Testing (from apps/frontend)
npm run test:e2e        # Run E2E tests (headless)
npm run test:e2e:headed # Run with visible browser
npm run test:e2e:ui     # Interactive UI mode
npm run test:e2e:debug  # Debug mode

# Linting
make lint               # Run all linters
make lint-backend       # Run Python linters (ruff)
make lint-frontend      # Run ESLint

# Build
make build              # Build all applications
make build-backend      # Collect Django static files
make build-frontend     # Build Nuxt for production

# Docker
make docker-up          # Start containers
make docker-down        # Stop containers
make docker-build       # Build images
make docker-logs        # View logs
make docker-clean       # Remove volumes (WARNING: deletes data)

# Django Management
make migrate            # Run migrations
make makemigrations     # Create migrations
make shell              # Open Django shell
make createsuperuser    # Create admin user
```

### Project Structure

```
monorepo-django-nuxt-starter/
├── apps/
│   ├── backend/                 # Django application
│   │   ├── app/                 # Django project settings
│   │   ├── app_users/           # User management app
│   │   ├── core/                # Base utilities, middleware
│   │   ├── files/               # File management
│   │   ├── mails/               # Email templates
│   │   ├── notifications/       # Real-time notifications
│   │   ├── organizations/       # Multi-tenancy
│   │   ├── manage.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   │
│   └── frontend/                # Nuxt application
│       ├── layers/
│       │   ├── base/            # Shared components, composables
│       │   ├── auth/            # Authentication layer
│       │   ├── site/            # Layout, navbar, sidebar
│       │   └── demo/            # Demo components (optional)
│       ├── e2e/                 # Playwright E2E tests
│       │   ├── fixtures/        # Test data factories
│       │   ├── helpers/         # Auth and MailHog utilities
│       │   └── *.spec.ts        # Test files
│       ├── assets/
│       ├── pages/
│       ├── nuxt.config.ts
│       ├── playwright.config.ts # E2E test configuration
│       ├── package.json
│       └── Dockerfile
│
├── docker-compose.yml           # Unified Docker orchestration
├── docker-compose.e2e.yml       # E2E testing environment
├── Makefile                     # Development commands
├── package.json                 # npm workspaces configuration
├── .env.example                 # Environment template
├── .pre-commit-config.yaml      # Pre-commit hooks
└── README.md                    # This file
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

**Key Variables:**

| Variable | Description | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Environment name (local, development, production) | `local` |
| `DEBUG` | Django debug mode | `True` |
| `POSTGRESQL_*` | Database connection settings | See .env.example |
| `REDIS_*` | Redis connection settings | See .env.example |
| `BASE_URL` | Backend API URL for frontend | `http://localhost:8000/api` |
| `FRONTEND_URL` | Frontend URL for CORS | `http://localhost:3000` |
| `SECRET_KEY` | Django secret key (required in production) | - |

See `.env.example` for the complete list with descriptions.

### Docker Services

The `docker-compose.yml` orchestrates these services:

| Service | Description | Port | URL |
|---------|-------------|------|-----|
| `db` | PostgreSQL 14 database | 5432 | - |
| `redis` | Redis 7 cache/broker | 6379 | - |
| `backend` | Django application | 8000 | http://localhost:8000 |
| `frontend` | Nuxt application | 3000 | http://localhost:3000 |
| `celery` | Celery worker | - | - |
| `celery-beat` | Celery scheduler | - | - |

**API Documentation** (when backend is running):
- Swagger UI: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/

### Running Individual Services

```bash
# Backend only (local)
make dev-backend

# Frontend only (local)
make dev-frontend

# Specific Docker service
docker-compose up backend
docker-compose up frontend
```

## Deployment

### Production Build

```bash
# Build frontend for production
make build-frontend

# Collect Django static files
make build-backend
```

### Docker Production

For production deployment:

1. Update `.env` with production values:
   - Set `DEBUG=False`
   - Set `ENVIRONMENT=production`
   - Configure secure `SECRET_KEY`
   - Update `ALLOWED_HOSTS`
   - Configure production database credentials

2. Build and run:
   ```bash
   docker-compose -f docker-compose.yml up --build -d
   ```

### Environment-Specific Configuration

**Development:**
```env
DEBUG=True
ENVIRONMENT=local
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

**Production:**
```env
DEBUG=False
ENVIRONMENT=production
SECRET_KEY=<secure-random-key>
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
```

### Cloud Deployment

This template supports deployment to:

- **AWS** - ECS, Elastic Beanstalk, or EC2 with the included Dockerfiles
- **Google Cloud** - Cloud Run or GKE
- **Heroku** - With appropriate buildpacks
- **DigitalOcean** - App Platform or Droplets

## Testing

### Backend Tests

```bash
# Run Django tests
make test-backend

# Or directly
cd apps/backend && python manage.py test
```

### Frontend Tests

```bash
# Build check (verifies compilation)
make test-frontend

# Or directly
cd apps/frontend && npm run build
```

### Full Test Suite

```bash
make test
```

## End-to-End Testing

This project includes comprehensive E2E testing infrastructure using Playwright with a dedicated Docker environment for isolated testing.

### E2E Testing Stack

- **Playwright** - Modern E2E testing framework with TypeScript support
- **Docker E2E Environment** - Isolated testing environment with dedicated database
- **MailHog** - Email testing with SMTP capture for verification flows
- **Chromium** - Default browser for test execution

### Quick Start

```bash
# Navigate to frontend
cd apps/frontend

# Install Playwright browsers (first time only)
npx playwright install

# Run E2E tests
npm run test:e2e
```

### Docker E2E Environment

For full-stack E2E testing, use the dedicated Docker environment:

```bash
# Start the E2E environment
docker compose -f docker-compose.e2e.yml up --build

# Services available:
# - Frontend: http://localhost:3000
# - Backend: http://localhost:8001
# - MailHog UI: http://localhost:8025
# - PostgreSQL: localhost:5433
# - Redis: localhost:6380
```

The E2E environment includes:
- Isolated PostgreSQL database (`e2e_test_db`)
- MailHog for email verification testing
- Auto-migrations on startup
- Healthcheck-based service dependencies

### Available E2E Commands

```bash
# From apps/frontend directory:

# Run all E2E tests (headless)
npm run test:e2e

# Run with visible browser
npm run test:e2e:headed

# Interactive UI mode
npm run test:e2e:ui

# Debug mode (step-by-step)
npm run test:e2e:debug

# View HTML test report
npm run test:e2e:report

# Run specific test file
npx playwright test auth-login.spec.ts

# Run tests matching pattern
npx playwright test -g "should login"
```

### Test Structure

```
apps/frontend/e2e/
├── fixtures/
│   ├── test-users.ts           # User data factories
│   ├── test-organizations.ts   # Organization test data
│   └── test-files.ts           # File upload test data
├── helpers/
│   ├── auth-helpers.ts         # Authentication utilities
│   └── mailhog.ts              # Email testing helpers
├── auth-registration.spec.ts   # Registration flow tests
├── auth-login.spec.ts          # Login/logout tests
├── profile.spec.ts             # Profile management tests
├── organizations.spec.ts       # Organization tests
└── files.spec.ts               # File upload tests
```

### Test Coverage

| Test Suite | Description |
|------------|-------------|
| `auth-registration.spec.ts` | User registration with email verification |
| `auth-login.spec.ts` | Login, logout, session management |
| `profile.spec.ts` | Profile viewing and updates |
| `organizations.spec.ts` | Organization CRUD operations |
| `files.spec.ts` | File upload and management |

### Writing E2E Tests

```typescript
import { test, expect } from '@playwright/test'
import { generateTestUser } from './fixtures/test-users'
import { loginUser, clearAuthState } from './helpers/auth-helpers'

test.describe('Feature Name', () => {
  test.beforeEach(async ({ page }) => {
    await clearAuthState(page)
  })

  test('should perform expected action', async ({ page }) => {
    const user = generateTestUser()
    await loginUser(page, user)
    await expect(page).toHaveURL('/')
  })
})
```

### E2E Troubleshooting

**Tests timing out:**
```bash
# Increase timeout in playwright.config.ts
timeout: 60000  # 60 seconds

# Or per-test
test('slow test', async ({ page }) => {
  test.setTimeout(60000)
  // ...
})
```

**Element not found:**
```bash
# Debug mode to inspect page
npm run test:e2e:debug

# Check selector exists
await page.locator('[data-testid="element"]').waitFor({ state: 'visible' })
```

**Backend not available:**
```bash
# Ensure E2E environment is running
docker compose -f docker-compose.e2e.yml up

# Check service health
docker compose -f docker-compose.e2e.yml ps
```

**Email verification tests failing:**
```bash
# Verify MailHog is running
curl http://localhost:8025/api/v2/messages

# Clear MailHog inbox
curl -X DELETE http://localhost:8025/api/v1/messages
```

**Viewing test artifacts:**
```bash
# Screenshots and videos saved to
apps/frontend/test-results/

# View trace file
npx playwright show-trace test-results/path-to-trace.zip
```

For detailed E2E testing documentation, see [`apps/frontend/e2e/README.md`](./apps/frontend/e2e/README.md).

## Code Quality

### Pre-commit Hooks

Install pre-commit hooks to ensure code quality:

```bash
# Install hooks
make pre-commit-install

# Run on all files
make pre-commit-run
```

### Linting

```bash
# All linters
make lint

# Backend only (ruff)
make lint-backend

# Frontend only (ESLint)
make lint-frontend
```

## Troubleshooting

For comprehensive troubleshooting help, see the [Troubleshooting Guide](./docs/TROUBLESHOOTING.md).

### Common Issues

**Port already in use:**
```bash
# Check what's using ports
make status

# Or manually
lsof -i :3000
lsof -i :8000
```

**Docker containers not starting:**
```bash
# Check container status
docker-compose ps

# View logs
make docker-logs
```

**Database connection issues:**
- Ensure PostgreSQL is running
- Check `POSTGRESQL_*` environment variables
- For Docker, database host should be `db`, not `localhost`

**Frontend can't connect to backend:**
- Check `BASE_URL` in `.env`
- Ensure CORS is configured with correct `FRONTEND_URL`
- For Docker, use service names (`backend`) not `localhost`

### Reset Everything

```bash
# Stop containers and remove volumes (WARNING: deletes all data)
make docker-clean

# Clean cache files
make clean

# Fresh setup
make setup
```

## Documentation

This project includes comprehensive documentation in the [`docs/`](./docs/) folder.

### Quick Reference

| Topic | Description |
|-------|-------------|
| [Full Documentation Index](./docs/README.md) | Complete documentation hub with all guides |
| [Installation Guide](./docs/getting-started/installation.md) | Detailed installation for Docker and local dev |
| [Architecture Overview](./docs/architecture/overview.md) | System design and service interactions |
| [Environment Variables](./docs/configuration/environment-variables.md) | Complete ENV reference |
| [Troubleshooting Guide](./docs/TROUBLESHOOTING.md) | Common issues and solutions |

### Cookbooks (Step-by-Step Guides)

| Cookbook | Description |
|----------|-------------|
| [Add a New API Endpoint](./docs/cookbooks/add-new-api-endpoint.md) | Creating Django REST API endpoints |
| [Add a New Model](./docs/cookbooks/add-new-model.md) | Adding Django models with migrations |
| [Add a New Frontend Layer](./docs/cookbooks/add-new-frontend-layer.md) | Creating Nuxt modular layers |
| [Customize Authentication](./docs/cookbooks/customize-authentication.md) | Modifying authentication flows |
| [Deploy to Production](./docs/cookbooks/deploy-to-production.md) | Production deployment walkthrough |

### Backend Documentation

- [Backend README](./apps/backend/README.md) - Django setup and features
- [API Documentation](./apps/backend/docs/api/README.md) - API endpoints reference
- [OAuth Setup Guide](./docs/OAUTH_SETUP.md) - Social authentication setup for Google, GitHub, and Microsoft

### Frontend Documentation

- [Frontend README](./apps/frontend/README.md) - Nuxt setup and features
- [Layers Guide](./apps/frontend/LAYERS_GUIDE.md) - Modular architecture guide
- [Base Layer](./apps/frontend/layers/base/README.md) - Shared components

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`make test`)
5. Run linters (`make lint`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

See [CONTRIBUTING.md](./CONTRIBUTING.md) for detailed guidelines.

## License

This template is licensed under the [MIT License](LICENSE).

---

**Need help?**
- Check the [Troubleshooting](#troubleshooting) section for common issues
- See the comprehensive [Troubleshooting Guide](./docs/TROUBLESHOOTING.md) for detailed solutions
- Browse the [Full Documentation](./docs/README.md) for in-depth guides
- Open an issue on GitHub for support
