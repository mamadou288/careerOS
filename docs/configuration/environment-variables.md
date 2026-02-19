# Environment Variables Reference

This document provides a complete reference for all environment variables used in the Django + Nuxt Monorepo Starter. Use this as a comprehensive lookup for configuration options.

## Table of Contents

- [Overview](#overview)
- [Quick Reference Table](#quick-reference-table)
- [Environment Variables by Category](#environment-variables-by-category)
  - [Core Environment](#core-environment)
  - [Database (PostgreSQL)](#database-postgresql)
  - [Redis](#redis)
  - [Frontend (Nuxt)](#frontend-nuxt)
  - [Authentication (JWT)](#authentication-jwt)
  - [Application Settings](#application-settings)
  - [Email Configuration](#email-configuration)
  - [Email Branding](#email-branding)
  - [OAuth Providers (Social Login)](#oauth-providers-social-login)
  - [Firebase (Push Notifications)](#firebase-push-notifications)
  - [AWS S3 / CloudFront](#aws-s3--cloudfront)
  - [Server Configuration](#server-configuration)
  - [Docker Configuration](#docker-configuration)
- [Variable Types and Formats](#variable-types-and-formats)
- [Environment-Specific Defaults](#environment-specific-defaults)
- [Validation Rules](#validation-rules)
- [Related Documentation](#related-documentation)

---

## Overview

The monorepo uses environment variables for all configuration. Variables are loaded from a `.env` file at the repository root.

### Getting Started

```bash
# Copy the example file
cp .env.example .env

# Edit with your settings
nano .env  # or your preferred editor
```

### Key Principles

| Principle | Description |
|-----------|-------------|
| **12-Factor Compliance** | Configuration separated from code |
| **Single Source** | All config in one `.env` file at repo root |
| **Sensible Defaults** | Development-friendly defaults provided |
| **No Secrets in Code** | Sensitive values never committed |

---

## Quick Reference Table

All environment variables at a glance, sorted alphabetically:

| Variable | Category | Default | Required | Description |
|----------|----------|---------|----------|-------------|
| `ALLOWED_HOSTS` | Core | `127.0.0.1,localhost` | Yes | Allowed hosts for Django |
| `API_RATE_LIMIT_PER_MINUTE` | Application | `100` | No | API rate limit per user |
| `APP_ALLOW_OPEN_REGISTRATION` | Application | `False` | No | Allow public registration |
| `APP_LOG_LEVEL` | Server | `info` | No | Application log level |
| `APP_PYTHON_MAX_THREADS` | Application | `1` | No | Threads per Gunicorn worker |
| `APP_REQUIRE_EMAIL_VERIFICATION` | Application | `True` | No | Require email verification |
| `APP_REQUIRE_INVITATION_TO_REGISTER` | Application | `True` | No | Require invitation code |
| `APP_SEND_EMAILS_IN_DEV` | Application | `False` | No | Send real emails in dev |
| `APP_WEB_CONCURRENCY` | Application | `2` | No | Gunicorn worker count |
| `AWS_ACCESS_KEY_ID` | AWS | *(empty)* | S3 only | AWS access key |
| `AWS_CLOUDFRONT_KEY` | AWS | *(empty)* | No | CloudFront private key |
| `AWS_CLOUDFRONT_KEY_ID` | AWS | *(empty)* | No | CloudFront key ID |
| `AWS_S3_CUSTOM_DOMAIN` | AWS | *(empty)* | No | CloudFront/custom domain |
| `AWS_S3_REGION_NAME` | AWS | `us-east-1` | S3 only | AWS region |
| `AWS_SECRET_ACCESS_KEY` | AWS | *(empty)* | S3 only | AWS secret key |
| `AWS_STORAGE_BUCKET_NAME` | AWS | *(empty)* | S3 only | S3 bucket name |
| `BASE_URL` | Frontend | `http://localhost:8000/api` | Yes | Backend API URL |
| `COMPANY_DOMAIN` | Email Branding | `example.com` | No | Company domain |
| `COMPANY_LOGO_URL` | Email Branding | `https://example.com/logo.png` | No | Logo URL for emails |
| `DEBUG` | Core | `True` | Yes | Django debug mode |
| `DEFAULT_FROM_EMAIL` | Email | `noreply@example.com` | No | Default sender email |
| `DEFAULT_ORGANIZATION_LANGUAGE` | Application | `FR` | No | Default org language |
| `EMAIL_BACKEND` | Email | `console.EmailBackend` | No | Django email backend |
| `EMAIL_HOST` | Email | `smtp.example.com` | Prod only | SMTP hostname |
| `EMAIL_HOST_PASSWORD` | Email | *(empty)* | Prod only | SMTP password |
| `EMAIL_HOST_USER` | Email | *(empty)* | Prod only | SMTP username |
| `EMAIL_PORT` | Email | `465` | Prod only | SMTP port |
| `EMAIL_USE_SSL` | Email | `True` | No | Use SSL for SMTP |
| `EMAIL_USE_TLS` | Email | `False` | No | Use TLS for SMTP |
| `ENVIRONMENT` | Core | `local` | Yes | Environment name |
| `FIREBASE_CREDENTIALS_PATH` | Firebase | *(empty)* | No | Path to Firebase service account JSON |
| `FIREBASE_PROJECT_ID` | Firebase | *(empty)* | No | Firebase project ID |
| `FRONTEND_URL` | Frontend | `http://localhost:3000` | Yes | Frontend URL for CORS |
| `GITHUB_OAUTH_CLIENT_ID` | OAuth | *(empty)* | No | GitHub OAuth client ID |
| `GITHUB_OAUTH_CLIENT_SECRET` | OAuth | *(empty)* | No | GitHub OAuth client secret |
| `GOOGLE_OAUTH_CLIENT_ID` | OAuth | *(empty)* | No | Google OAuth client ID |
| `GOOGLE_OAUTH_CLIENT_SECRET` | OAuth | *(empty)* | No | Google OAuth client secret |
| `MICROSOFT_OAUTH_CLIENT_ID` | OAuth | *(empty)* | No | Microsoft OAuth client ID |
| `MICROSOFT_OAUTH_CLIENT_SECRET` | OAuth | *(empty)* | No | Microsoft OAuth client secret |
| `NODE_ENV` | Core | `development` | No | Node.js environment |
| `NUXT_BASE_URL` | Frontend | `http://localhost:8000/api` | Yes | Backend API URL (Nuxt) |
| `PERMISSION_CACHE_TIMEOUT` | Application | `300` | No | Permission cache TTL |
| `PORT` | Server | `8000` | No | HTTP port for backend server |
| `POSTGRESQL_DBNAME` | Database | `myapp_db` | Yes | Database name |
| `POSTGRESQL_HOST` | Database | `localhost` | Yes | Database hostname |
| `POSTGRESQL_PASSWORD` | Database | `postgres` | Yes | Database password |
| `POSTGRESQL_PORT` | Database | `5432` | No | Database port |
| `POSTGRESQL_USER` | Database | `postgres` | Yes | Database username |
| `REDIS_HOST` | Redis | `localhost` | Yes | Redis hostname |
| `REDIS_PASSWORD` | Redis | *(empty)* | No | Redis password |
| `REDIS_PORT` | Redis | `6379` | No | Redis port |
| `SECRET_KEY` | Core | *(auto-gen)* | Prod only | Django secret key |
| `SENDER_COMPANY` | Email Branding | `Your Company` | No | Sender company name |
| `TARGET_COMPANY` | Email Branding | `Your Company` | No | Target company name |
| `TOKEN_ACCESS_LIFETIME_SECONDS` | Authentication | `900` | No | Access token lifetime |
| `TOKEN_REFRESH_LIFETIME_SECONDS` | Authentication | `86400` | No | Refresh token lifetime |
| `WORKER_TMP_DIR` | Server | *(system default)* | No | Gunicorn worker temp directory |

---

## Environment Variables by Category

### Core Environment

These variables control the fundamental behavior of the application.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `ENVIRONMENT` | String | `local` | Yes | Environment name determining behavior |
| `DEBUG` | Boolean | `True` | Yes | Enable Django debug mode |
| `ALLOWED_HOSTS` | List | `127.0.0.1,localhost` | Yes | Allowed hosts for Django |
| `NODE_ENV` | String | `development` | No | Node.js environment |
| `SECRET_KEY` | String | *(auto-gen)* | Prod only | Django secret key for signing |

#### ENVIRONMENT

Controls environment-specific behavior throughout the application.

| Value | Description | Use Case |
|-------|-------------|----------|
| `local` | Local development | Developer machines |
| `development` | Development server | Shared dev environment |
| `staging` | Pre-production | QA and testing |
| `production` | Live environment | Production deployment |

```bash
# Local development
ENVIRONMENT=local

# Production
ENVIRONMENT=production
```

#### DEBUG

Enables Django's debug mode with detailed error pages.

| Value | Effect |
|-------|--------|
| `True` | Detailed error pages, SQL query logging |
| `False` | Generic error pages, optimized performance |

> **Security Warning**: Never enable `DEBUG=True` in production!

```bash
# Development
DEBUG=True

# Production (REQUIRED)
DEBUG=False
```

#### ALLOWED_HOSTS

Comma-separated list of hostnames allowed to serve the application.

```bash
# Development
ALLOWED_HOSTS=127.0.0.1,localhost

# Production
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com,api.yourdomain.com

# Multiple hosts (comma-separated, no spaces)
ALLOWED_HOSTS=example.com,api.example.com,admin.example.com
```

#### SECRET_KEY

Django's secret key used for cryptographic signing.

```bash
# Generate a new key
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Or using openssl
openssl rand -base64 50

# Example (never use this exact key!)
SECRET_KEY=your-50-character-minimum-random-string-here-change-it
```

> **Important**:
> - Required in production
> - Auto-generated in development if not set
> - Must be at least 50 characters
> - Keep secret and rotate periodically

---

### Database (PostgreSQL)

PostgreSQL database connection settings.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `POSTGRESQL_DBNAME` | String | `myapp_db` | Yes | Database name |
| `POSTGRESQL_USER` | String | `postgres` | Yes | Database username |
| `POSTGRESQL_PASSWORD` | String | `postgres` | Yes | Database password |
| `POSTGRESQL_HOST` | String | `localhost` | Yes | Database hostname |
| `POSTGRESQL_PORT` | Integer | `5432` | No | Database port |

#### Connection Examples

**Local Development:**
```bash
POSTGRESQL_DBNAME=myapp_db
POSTGRESQL_USER=postgres
POSTGRESQL_PASSWORD=postgres
POSTGRESQL_HOST=localhost
POSTGRESQL_PORT=5432
```

**Docker Compose:**
```bash
POSTGRESQL_DBNAME=myapp_db
POSTGRESQL_USER=postgres
POSTGRESQL_PASSWORD=postgres
POSTGRESQL_HOST=db          # Docker service name
POSTGRESQL_PORT=5432
```

**Production (Managed Database):**
```bash
POSTGRESQL_DBNAME=production_db
POSTGRESQL_USER=app_user
POSTGRESQL_PASSWORD=SecurePassword123!
POSTGRESQL_HOST=db.example.rds.amazonaws.com
POSTGRESQL_PORT=5432
```

#### Connection String Format

The application constructs the connection URL as:
```
postgresql://USER:PASSWORD@HOST:PORT/DBNAME
```

---

### Redis

Redis cache and Celery message broker settings.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `REDIS_HOST` | String | `localhost` | Yes | Redis server hostname |
| `REDIS_PORT` | Integer | `6379` | No | Redis server port |
| `REDIS_PASSWORD` | String | *(empty)* | No | Redis password |

#### Connection Examples

**Local Development (no password):**
```bash
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
```

**Docker Compose:**
```bash
REDIS_HOST=redis           # Docker service name
REDIS_PORT=6379
REDIS_PASSWORD=
```

**Production (with authentication):**
```bash
REDIS_HOST=redis.example.com
REDIS_PORT=6379
REDIS_PASSWORD=SecureRedisPassword123!
```

#### Connection String Format

The application constructs Redis URLs as:
```
redis://:PASSWORD@HOST:PORT/0  # With password
redis://HOST:PORT/0            # Without password
```

---

### Frontend (Nuxt)

Settings for frontend-backend communication.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `BASE_URL` | URL | `http://localhost:8000/api` | Yes | Backend API URL |
| `NUXT_BASE_URL` | URL | `http://localhost:8000/api` | Yes | Backend API URL (Nuxt alias) |
| `FRONTEND_URL` | URL | `http://localhost:3000` | Yes | Frontend URL for CORS/emails |

#### URL Configuration

**Local Development:**
```bash
BASE_URL=http://localhost:8000/api
NUXT_BASE_URL=http://localhost:8000/api
FRONTEND_URL=http://localhost:3000
```

**Docker Compose:**
```bash
BASE_URL=http://backend:8000/api
NUXT_BASE_URL=http://backend:8000/api
FRONTEND_URL=http://localhost:3000
```

**Production:**
```bash
BASE_URL=https://api.yourdomain.com/api
NUXT_BASE_URL=https://api.yourdomain.com/api
FRONTEND_URL=https://yourdomain.com
```

> **Note**: `BASE_URL` and `NUXT_BASE_URL` should have the same value. Both exist for compatibility with different configuration patterns.

#### FRONTEND_URL Usage

The `FRONTEND_URL` is used by the backend for:
- CORS (Cross-Origin Resource Sharing) configuration
- Email links (password reset, verification)
- OAuth callback URLs

```bash
# Correct format (no trailing slash)
FRONTEND_URL=https://yourdomain.com

# Incorrect formats
FRONTEND_URL=https://yourdomain.com/    # No trailing slash
FRONTEND_URL=yourdomain.com             # Missing protocol
```

---

### Authentication (JWT)

JWT token configuration for authentication.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `TOKEN_ACCESS_LIFETIME_SECONDS` | Integer | `900` | No | Access token lifetime (seconds) |
| `TOKEN_REFRESH_LIFETIME_SECONDS` | Integer | `86400` | No | Refresh token lifetime (seconds) |
| `SECRET_KEY` | String | *(auto-gen)* | Prod only | Key for signing tokens |

#### Token Lifetime Reference

| Setting | Default | Equivalent |
|---------|---------|------------|
| `TOKEN_ACCESS_LIFETIME_SECONDS` | `900` | 15 minutes |
| `TOKEN_REFRESH_LIFETIME_SECONDS` | `86400` | 24 hours (1 day) |

#### Configuration Examples

**Development (longer lifetimes for convenience):**
```bash
TOKEN_ACCESS_LIFETIME_SECONDS=3600      # 1 hour
TOKEN_REFRESH_LIFETIME_SECONDS=604800   # 7 days
```

**Production (stricter security):**
```bash
TOKEN_ACCESS_LIFETIME_SECONDS=900       # 15 minutes
TOKEN_REFRESH_LIFETIME_SECONDS=86400    # 1 day
```

**High Security Environment:**
```bash
TOKEN_ACCESS_LIFETIME_SECONDS=300       # 5 minutes
TOKEN_REFRESH_LIFETIME_SECONDS=3600     # 1 hour
```

#### Common Time Values

| Seconds | Duration |
|---------|----------|
| `300` | 5 minutes |
| `900` | 15 minutes |
| `1800` | 30 minutes |
| `3600` | 1 hour |
| `7200` | 2 hours |
| `14400` | 4 hours |
| `28800` | 8 hours |
| `86400` | 1 day |
| `604800` | 7 days |
| `2592000` | 30 days |

---

### Application Settings

Control application features and behavior.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `APP_ALLOW_OPEN_REGISTRATION` | Boolean | `False` | No | Allow registration without invitation |
| `APP_REQUIRE_INVITATION_TO_REGISTER` | Boolean | `True` | No | Require invitation code |
| `APP_REQUIRE_EMAIL_VERIFICATION` | Boolean | `True` | No | Require email verification |
| `APP_SEND_EMAILS_IN_DEV` | Boolean | `False` | No | Send real emails in development |
| `APP_WEB_CONCURRENCY` | Integer | `2` | No | Gunicorn worker count |
| `APP_PYTHON_MAX_THREADS` | Integer | `1` | No | Threads per Gunicorn worker |
| `DEFAULT_ORGANIZATION_LANGUAGE` | String | `FR` | No | Default language (EN, FR) |
| `PERMISSION_CACHE_TIMEOUT` | Integer | `300` | No | Permission cache TTL (seconds) |
| `API_RATE_LIMIT_PER_MINUTE` | Integer | `100` | No | API rate limit per user |

#### Registration Configuration

Control how users can register for your application.

| Mode | Variables | Use Case |
|------|-----------|----------|
| **Open** | `OPEN_REG=True`, `INVITE_REQ=False` | Public app, anyone can sign up |
| **Invitation-Only** | `OPEN_REG=False`, `INVITE_REQ=True` | Private beta, controlled access |
| **Admin-Only** | `OPEN_REG=False`, `INVITE_REQ=False` | Enterprise, admin creates users |

**Open Registration (Public App):**
```bash
APP_ALLOW_OPEN_REGISTRATION=True
APP_REQUIRE_INVITATION_TO_REGISTER=False
APP_REQUIRE_EMAIL_VERIFICATION=True
```

**Invitation-Only (Private Beta):**
```bash
APP_ALLOW_OPEN_REGISTRATION=False
APP_REQUIRE_INVITATION_TO_REGISTER=True
APP_REQUIRE_EMAIL_VERIFICATION=True
```

**Development Mode (No Restrictions):**
```bash
APP_ALLOW_OPEN_REGISTRATION=True
APP_REQUIRE_INVITATION_TO_REGISTER=False
APP_REQUIRE_EMAIL_VERIFICATION=False
APP_SEND_EMAILS_IN_DEV=False
```

#### Performance Settings

| Variable | Description | Tuning Guide |
|----------|-------------|--------------|
| `APP_WEB_CONCURRENCY` | Number of Gunicorn workers | `(2 x CPU cores) + 1` |
| `APP_PYTHON_MAX_THREADS` | Threads per worker | `1` for CPU-bound, `2-4` for I/O-bound |
| `PERMISSION_CACHE_TIMEOUT` | Permission cache TTL | Higher = better performance, lower = faster updates |
| `API_RATE_LIMIT_PER_MINUTE` | Requests per user per minute | Balance security vs usability |

```bash
# Development
APP_WEB_CONCURRENCY=2
APP_PYTHON_MAX_THREADS=1
API_RATE_LIMIT_PER_MINUTE=1000

# Production (4-core server)
APP_WEB_CONCURRENCY=9
APP_PYTHON_MAX_THREADS=2
API_RATE_LIMIT_PER_MINUTE=60
```

---

### Email Configuration

SMTP and email delivery settings.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `EMAIL_BACKEND` | String | `console.EmailBackend` | No | Django email backend |
| `EMAIL_HOST` | String | `smtp.example.com` | Prod only | SMTP server hostname |
| `EMAIL_PORT` | Integer | `465` | Prod only | SMTP server port |
| `EMAIL_USE_SSL` | Boolean | `True` | No | Use SSL for SMTP |
| `EMAIL_USE_TLS` | Boolean | `False` | No | Use TLS for SMTP |
| `EMAIL_HOST_USER` | String | *(empty)* | Prod only | SMTP username |
| `EMAIL_HOST_PASSWORD` | String | *(empty)* | Prod only | SMTP password |
| `DEFAULT_FROM_EMAIL` | String | `noreply@example.com` | No | Default sender address |

#### Email Backend Options

| Backend | Use Case |
|---------|----------|
| `django.core.mail.backends.console.EmailBackend` | Development - prints to console |
| `django.core.mail.backends.smtp.EmailBackend` | Production - sends via SMTP |
| `django.core.mail.backends.filebased.EmailBackend` | Testing - saves to files |
| `django.core.mail.backends.locmem.EmailBackend` | Unit tests - stores in memory |

#### Configuration Examples

**Development (Console Output):**
```bash
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
APP_SEND_EMAILS_IN_DEV=False
```

**Development (Mailtrap for Testing):**
```bash
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
APP_SEND_EMAILS_IN_DEV=True
EMAIL_HOST=sandbox.smtp.mailtrap.io
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your_mailtrap_user
EMAIL_HOST_PASSWORD=your_mailtrap_password
```

**Production (SendGrid):**
```bash
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_USE_TLS=False
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=SG.your_sendgrid_api_key
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

**Production (AWS SES):**
```bash
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=email-smtp.us-east-1.amazonaws.com
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_USE_TLS=False
EMAIL_HOST_USER=AKIA...
EMAIL_HOST_PASSWORD=your_ses_smtp_password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

#### SSL vs TLS

| Setting | Port | Description |
|---------|------|-------------|
| `EMAIL_USE_SSL=True` | 465 | Implicit SSL (connection encrypted from start) |
| `EMAIL_USE_TLS=True` | 587 | STARTTLS (upgrades to encrypted connection) |

> **Note**: Set only one of `EMAIL_USE_SSL` or `EMAIL_USE_TLS` to `True`, not both.

---

### Email Branding

Customize email template appearance.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `SENDER_COMPANY` | String | `Your Company` | No | Company name in email templates |
| `TARGET_COMPANY` | String | `Your Company` | No | Target company name |
| `COMPANY_DOMAIN` | String | `example.com` | No | Company domain |
| `COMPANY_LOGO_URL` | String | `https://example.com/logo.png` | No | Logo URL for email headers |

#### Branding Example

```bash
SENDER_COMPANY=Acme Corporation
TARGET_COMPANY=Acme Corporation
COMPANY_DOMAIN=acme.com
COMPANY_LOGO_URL=https://acme.com/static/logo-email.png
```

> **Tip**: Use a dedicated email-optimized logo (max 600px wide, transparent PNG or white background).

---

### OAuth Providers (Social Login)

Configure OAuth providers for social authentication.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `GOOGLE_OAUTH_CLIENT_ID` | String | *(empty)* | No | Google OAuth client ID |
| `GOOGLE_OAUTH_CLIENT_SECRET` | String | *(empty)* | No | Google OAuth client secret |
| `GITHUB_OAUTH_CLIENT_ID` | String | *(empty)* | No | GitHub OAuth client ID |
| `GITHUB_OAUTH_CLIENT_SECRET` | String | *(empty)* | No | GitHub OAuth client secret |
| `MICROSOFT_OAUTH_CLIENT_ID` | String | *(empty)* | No | Microsoft OAuth client ID |
| `MICROSOFT_OAUTH_CLIENT_SECRET` | String | *(empty)* | No | Microsoft OAuth client secret |

#### Provider Setup

**Google OAuth:**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Navigate to APIs & Services > Credentials
4. Create OAuth 2.0 Client ID
5. Add authorized redirect URI: `https://yourdomain.com/api/auth/google/callback/`

```bash
GOOGLE_OAUTH_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_OAUTH_CLIENT_SECRET=your-client-secret
```

**GitHub OAuth:**

1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Create a new OAuth App
3. Set Authorization callback URL: `https://yourdomain.com/api/auth/github/callback/`

```bash
GITHUB_OAUTH_CLIENT_ID=your-github-client-id
GITHUB_OAUTH_CLIENT_SECRET=your-github-client-secret
```

**Microsoft OAuth:**

1. Go to [Azure Portal](https://portal.azure.com/)
2. Navigate to Azure Active Directory > App registrations
3. Create a new registration
4. Add redirect URI: `https://yourdomain.com/api/auth/microsoft/callback/`

```bash
MICROSOFT_OAUTH_CLIENT_ID=your-azure-client-id
MICROSOFT_OAUTH_CLIENT_SECRET=your-azure-client-secret
```

> **Note**: OAuth providers are optional. Only configure the providers you want to enable for your application.

---

### Firebase (Push Notifications)

Configure Firebase for push notifications support.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `FIREBASE_CREDENTIALS_PATH` | String | *(empty)* | No | Path to Firebase service account JSON file |
| `FIREBASE_PROJECT_ID` | String | *(empty)* | No | Firebase project ID |

#### Firebase Setup

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select existing one
3. Navigate to Project Settings > Service Accounts
4. Generate a new private key (downloads JSON file)
5. Place the JSON file in a secure location and reference it

```bash
# Path to your Firebase service account credentials
FIREBASE_CREDENTIALS_PATH=/path/to/firebase-credentials.json

# Your Firebase project ID (found in project settings)
FIREBASE_PROJECT_ID=your-project-id
```

#### Docker/Production Setup

For containerized deployments, you can:

1. Mount the credentials file as a volume
2. Or use environment variable with base64-encoded JSON

```bash
# Mount as volume in docker-compose
volumes:
  - ./firebase-credentials.json:/app/firebase-credentials.json:ro

# Reference in environment
FIREBASE_CREDENTIALS_PATH=/app/firebase-credentials.json
```

> **Security Note**: Never commit Firebase credentials to version control. Add the credentials file to `.gitignore`.

---

### AWS S3 / CloudFront

File storage configuration for production environments.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `AWS_ACCESS_KEY_ID` | String | *(empty)* | S3 only | AWS access key ID |
| `AWS_SECRET_ACCESS_KEY` | String | *(empty)* | S3 only | AWS secret access key |
| `AWS_STORAGE_BUCKET_NAME` | String | *(empty)* | S3 only | S3 bucket name |
| `AWS_S3_REGION_NAME` | String | `us-east-1` | S3 only | AWS region |
| `AWS_S3_CUSTOM_DOMAIN` | String | *(empty)* | No | CloudFront or custom domain |
| `AWS_CLOUDFRONT_KEY_ID` | String | *(empty)* | No | CloudFront key ID |
| `AWS_CLOUDFRONT_KEY` | String | *(empty)* | No | CloudFront private key |

#### Storage Mode

| ENVIRONMENT Value | Storage Location |
|-------------------|------------------|
| `local`, `development` | Local filesystem |
| `staging`, `production` | AWS S3 |

#### Configuration Examples

**Local Development (Filesystem):**
```bash
ENVIRONMENT=local
# No AWS variables needed - files stored locally
```

**S3 Basic:**
```bash
ENVIRONMENT=production
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_STORAGE_BUCKET_NAME=my-app-files
AWS_S3_REGION_NAME=us-east-1
```

**S3 + CloudFront CDN:**
```bash
ENVIRONMENT=production
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_STORAGE_BUCKET_NAME=my-app-files
AWS_S3_REGION_NAME=us-east-1
AWS_S3_CUSTOM_DOMAIN=d1234567890.cloudfront.net
```

**CloudFront Signed URLs (Private Content):**
```bash
ENVIRONMENT=production
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_STORAGE_BUCKET_NAME=my-app-files
AWS_S3_REGION_NAME=us-east-1
AWS_S3_CUSTOM_DOMAIN=d1234567890.cloudfront.net
AWS_CLOUDFRONT_KEY_ID=K2JCJMDEHXQW5F
AWS_CLOUDFRONT_KEY="-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n-----END RSA PRIVATE KEY-----"
```

#### AWS Region Reference

| Region Code | Location |
|-------------|----------|
| `us-east-1` | N. Virginia |
| `us-east-2` | Ohio |
| `us-west-1` | N. California |
| `us-west-2` | Oregon |
| `eu-west-1` | Ireland |
| `eu-west-2` | London |
| `eu-central-1` | Frankfurt |
| `ap-southeast-1` | Singapore |
| `ap-northeast-1` | Tokyo |

---

### Server Configuration

Settings for the backend server runtime.

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `PORT` | Integer | `8000` | No | HTTP port for the backend server |
| `APP_LOG_LEVEL` | String | `info` | No | Application log level |
| `WORKER_TMP_DIR` | String | *(system default)* | No | Temporary directory for Gunicorn workers |

#### PORT

The HTTP port on which the backend server listens.

```bash
# Default port
PORT=8000

# Custom port
PORT=9000
```

> **Note**: When using Docker or reverse proxies, the internal port may differ from the externally exposed port.

#### APP_LOG_LEVEL

Controls the verbosity of application logging.

| Level | Description |
|-------|-------------|
| `debug` | Detailed debugging information |
| `info` | General operational information (default) |
| `warning` | Potentially problematic situations |
| `error` | Error events that allow continued operation |
| `critical` | Severe errors causing program termination |

```bash
# Development (verbose)
APP_LOG_LEVEL=debug

# Production (less verbose)
APP_LOG_LEVEL=warning
```

#### WORKER_TMP_DIR

Temporary directory for Gunicorn worker heartbeat files. Useful in containerized environments.

```bash
# Use shared memory for better performance in Docker
WORKER_TMP_DIR=/dev/shm
```

> **Tip**: In Docker containers, setting `WORKER_TMP_DIR=/dev/shm` can improve worker stability and performance.

---

### Docker Configuration

Settings for Docker Compose deployments.

When running with Docker Compose, service names are used instead of `localhost`:

| Service | Hostname | Description |
|---------|----------|-------------|
| PostgreSQL | `db` | Database service |
| Redis | `redis` | Cache/broker service |
| Backend | `backend` or `web` | Django API service |
| Frontend | `frontend` | Nuxt service |

#### Docker Compose Override

```bash
# Database - use Docker service name
POSTGRESQL_HOST=db

# Redis - use Docker service name
REDIS_HOST=redis

# API URL - use Docker service name
BASE_URL=http://backend:8000/api
NUXT_BASE_URL=http://backend:8000/api

# Frontend URL remains localhost (accessed from browser)
FRONTEND_URL=http://localhost:3000
```

---

## Variable Types and Formats

### Type Reference

| Type | Format | Examples |
|------|--------|----------|
| **String** | Plain text | `myapp_db`, `localhost` |
| **Integer** | Whole number | `5432`, `900`, `100` |
| **Boolean** | `True` or `False` | `True`, `False` |
| **URL** | Full URL with protocol | `http://localhost:8000/api` |
| **List** | Comma-separated | `127.0.0.1,localhost` |
| **Secret** | Sensitive string | `your-secret-key-here` |

### Format Rules

```bash
# Correct formats
VARIABLE=value
VARIABLE=True
VARIABLE=123
VARIABLE=http://localhost:8000

# Incorrect formats
VARIABLE = value        # No spaces around =
VARIABLE="value"        # Quotes usually not needed
VARIABLE=value          # No trailing whitespace
```

### Boolean Values

| True Values | False Values |
|-------------|--------------|
| `True`, `true`, `1`, `yes` | `False`, `false`, `0`, `no` |

```bash
# These are equivalent
DEBUG=True
DEBUG=true
DEBUG=1
```

---

## Environment-Specific Defaults

Different defaults apply based on the `ENVIRONMENT` value:

| Variable | Local | Development | Staging | Production |
|----------|-------|-------------|---------|------------|
| `DEBUG` | `True` | `True` | `False` | `False` |
| `ALLOWED_HOSTS` | `localhost` | Varies | Varies | Domain only |
| File Storage | Filesystem | Filesystem | S3 | S3 |
| Email Backend | Console | Console/SMTP | SMTP | SMTP |
| `SECRET_KEY` | Auto-gen | Auto-gen | Required | Required |

---

## Validation Rules

The application validates environment variables at startup. Common validation errors:

| Variable | Rule | Error |
|----------|------|-------|
| `SECRET_KEY` | Required in production | `ImproperlyConfigured: SECRET_KEY must be set` |
| `ALLOWED_HOSTS` | Required when `DEBUG=False` | `DisallowedHost` |
| `POSTGRESQL_*` | Valid connection | `OperationalError: could not connect` |
| `REDIS_HOST` | Valid connection | `ConnectionError` |
| `EMAIL_*` | Valid SMTP (if using SMTP backend) | `SMTPAuthenticationError` |

### Startup Validation

```bash
# Test configuration without starting server
cd apps/backend
python manage.py check

# Check database connection
python manage.py dbshell

# Verify settings loaded correctly
python manage.py shell
>>> from django.conf import settings
>>> print(settings.DEBUG)
>>> print(settings.DATABASES)
```

---

## Related Documentation

- [Configuration Guide](../getting-started/configuration.md) - Configuration profiles and examples
- [Enable/Disable Features](./enable-disable-features.md) - Feature toggle reference
- [Installation Guide](../getting-started/installation.md) - Initial setup instructions
- [First Run Guide](../getting-started/first-run.md) - First-time setup walkthrough
- [Backend Architecture](../architecture/backend.md) - Backend system overview
- [Production Deployment](../deployment/production-checklist.md) - Production readiness checklist
