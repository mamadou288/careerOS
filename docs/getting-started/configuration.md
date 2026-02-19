# Configuration Guide

This guide covers all configuration options for the Django + Nuxt Monorepo Starter, including environment variables, application settings, and deployment configurations.

## Table of Contents

- [Overview](#overview)
- [Quick Configuration](#quick-configuration)
- [Environment Variables Reference](#environment-variables-reference)
  - [Core Environment](#core-environment)
  - [Database Configuration](#database-configuration)
  - [Redis Configuration](#redis-configuration)
  - [Frontend Configuration](#frontend-configuration)
  - [Authentication Configuration](#authentication-configuration)
  - [Application Settings](#application-settings)
  - [Email Configuration](#email-configuration)
  - [AWS S3 / CloudFront](#aws-s3--cloudfront)
- [Configuration Profiles](#configuration-profiles)
- [Security Best Practices](#security-best-practices)
- [Troubleshooting](#troubleshooting)

---

## Overview

The monorepo uses environment variables for all configuration, following the [12-factor app methodology](https://12factor.net/config). This approach ensures:

- **Separation of config from code**: No hardcoded values
- **Environment parity**: Same codebase works in development, staging, and production
- **Secret management**: Sensitive values are never committed to version control

Configuration is loaded from a `.env` file at the repository root. The provided `.env.example` contains all available options with sensible defaults for development.

---

## Quick Configuration

### Step 1: Create Your Environment File

```bash
# Copy the template
cp .env.example .env
```

### Step 2: Review and Edit Settings

At minimum, review these settings for your environment:

```bash
# Set your environment
ENVIRONMENT=local  # Options: local, development, staging, production

# Database credentials
POSTGRESQL_DBNAME=myapp_db
POSTGRESQL_USER=postgres
POSTGRESQL_PASSWORD=your_secure_password

# Generate a secure secret key for production
SECRET_KEY=your-secret-key-here
```

### Step 3: Generate a Secret Key

For production environments, generate a secure secret key:

```bash
# Using Python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Or using openssl
openssl rand -base64 50
```

---

## Environment Variables Reference

### Core Environment

These variables control the fundamental behavior of the application.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `ENVIRONMENT` | Environment name: `local`, `development`, `staging`, `production` | `local` | Yes |
| `DEBUG` | Enable Django debug mode (disable in production!) | `True` | Yes |
| `ALLOWED_HOSTS` | Comma-separated list of allowed hosts for Django | `127.0.0.1,localhost` | Yes |
| `NODE_ENV` | Node.js environment for Nuxt | `development` | No |
| `SECRET_KEY` | Django secret key (required in production) | Auto-generated in dev | Prod only |

#### Environment Examples

**Local Development:**
```bash
ENVIRONMENT=local
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

**Production:**
```bash
ENVIRONMENT=production
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
SECRET_KEY=your-secure-50-character-secret-key
```

---

### Database Configuration

PostgreSQL database connection settings.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `POSTGRESQL_DBNAME` | Database name | `myapp_db` | Yes |
| `POSTGRESQL_USER` | Database user | `postgres` | Yes |
| `POSTGRESQL_PASSWORD` | Database password | `postgres` | Yes |
| `POSTGRESQL_HOST` | Database host | `localhost` | Yes |
| `POSTGRESQL_PORT` | Database port | `5432` | No |

#### Database Configuration Examples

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
POSTGRESQL_HOST=db  # Docker service name
POSTGRESQL_PORT=5432
```

**Production (Cloud Database):**
```bash
POSTGRESQL_DBNAME=production_db
POSTGRESQL_USER=app_user
POSTGRESQL_PASSWORD=secure_password_from_secrets_manager
POSTGRESQL_HOST=db.example.com
POSTGRESQL_PORT=5432
```

---

### Redis Configuration

Redis cache and message broker settings.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `REDIS_HOST` | Redis server hostname | `localhost` | Yes |
| `REDIS_PORT` | Redis server port | `6379` | No |
| `REDIS_PASSWORD` | Redis password (empty for no auth) | *(empty)* | No |

#### Redis Configuration Examples

**Local Development (no password):**
```bash
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
```

**Docker Compose:**
```bash
REDIS_HOST=redis  # Docker service name
REDIS_PORT=6379
REDIS_PASSWORD=monorepo_password
```

**Production:**
```bash
REDIS_HOST=redis.example.com
REDIS_PORT=6379
REDIS_PASSWORD=secure_redis_password
```

---

### Frontend Configuration

Settings for the Nuxt frontend application.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `BASE_URL` | Backend API URL (used by frontend) | `http://localhost:8000/api` | Yes |
| `NUXT_BASE_URL` | Backend API URL (Nuxt alias) | `http://localhost:8000/api` | Yes |
| `FRONTEND_URL` | Frontend URL (used by backend for CORS, emails) | `http://localhost:3000` | Yes |

#### Frontend Configuration Examples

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

---

### Authentication Configuration

JWT authentication and token settings.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `TOKEN_ACCESS_LIFETIME_SECONDS` | Access token lifetime in seconds | `900` (15 min) | No |
| `TOKEN_REFRESH_LIFETIME_SECONDS` | Refresh token lifetime in seconds | `86400` (1 day) | No |
| `SECRET_KEY` | Django secret key for signing tokens | Auto-gen in dev | Prod only |

Additional authentication settings (not in `.env.example` but configurable in Django settings):

| Setting | Description | Default |
|---------|-------------|---------|
| `PASSWORD_EXPIRY_DAYS` | Days before passwords expire | `90` |
| `MAX_LOGIN_ATTEMPTS` | Failed login attempts before lockout | `5` |
| `ACCOUNT_LOCKOUT_MINUTES` | Lockout duration after failed attempts | `30` |
| `PASSWORD_MIN_LENGTH` | Minimum password length | `8` |

#### Authentication Examples

**Development (longer token lifetime for convenience):**
```bash
TOKEN_ACCESS_LIFETIME_SECONDS=3600      # 1 hour
TOKEN_REFRESH_LIFETIME_SECONDS=604800   # 7 days
```

**Production (stricter security):**
```bash
TOKEN_ACCESS_LIFETIME_SECONDS=900       # 15 minutes
TOKEN_REFRESH_LIFETIME_SECONDS=86400    # 1 day
SECRET_KEY=your-very-secure-secret-key
```

---

### Application Settings

Control application features and behavior.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `APP_ALLOW_OPEN_REGISTRATION` | Allow registration without invitation | `False` | No |
| `APP_REQUIRE_INVITATION_TO_REGISTER` | Require invitation code to register | `True` | No |
| `APP_REQUIRE_EMAIL_VERIFICATION` | Require email verification for new accounts | `True` | No |
| `APP_SEND_EMAILS_IN_DEV` | Send actual emails in development mode | `False` | No |
| `APP_WEB_CONCURRENCY` | Number of Gunicorn workers | `2` | No |
| `APP_PYTHON_MAX_THREADS` | Threads per Gunicorn worker | `1` | No |
| `DEFAULT_ORGANIZATION_LANGUAGE` | Default language for organizations (EN, FR) | `FR` | No |
| `PERMISSION_CACHE_TIMEOUT` | Permission cache timeout in seconds | `300` | No |
| `API_RATE_LIMIT_PER_MINUTE` | API rate limit per user per minute | `100` | No |

#### Registration Modes

**Open Registration (anyone can sign up):**
```bash
APP_ALLOW_OPEN_REGISTRATION=True
APP_REQUIRE_INVITATION_TO_REGISTER=False
APP_REQUIRE_EMAIL_VERIFICATION=True
```

**Invitation-Only (requires invitation code):**
```bash
APP_ALLOW_OPEN_REGISTRATION=False
APP_REQUIRE_INVITATION_TO_REGISTER=True
APP_REQUIRE_EMAIL_VERIFICATION=True
```

**Development Mode (no email verification):**
```bash
APP_ALLOW_OPEN_REGISTRATION=True
APP_REQUIRE_INVITATION_TO_REGISTER=False
APP_REQUIRE_EMAIL_VERIFICATION=False
APP_SEND_EMAILS_IN_DEV=False
```

---

### Email Configuration

SMTP and email settings for transactional emails.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `EMAIL_BACKEND` | Django email backend class | `console.EmailBackend` | No |
| `EMAIL_HOST` | SMTP server hostname | `smtp.example.com` | Prod only |
| `EMAIL_PORT` | SMTP server port | `465` | Prod only |
| `EMAIL_USE_SSL` | Use SSL for SMTP | `True` | No |
| `EMAIL_USE_TLS` | Use TLS for SMTP | `False` | No |
| `EMAIL_HOST_USER` | SMTP username | *(empty)* | Prod only |
| `EMAIL_HOST_PASSWORD` | SMTP password | *(empty)* | Prod only |
| `DEFAULT_FROM_EMAIL` | Default sender email address | `noreply@example.com` | No |

#### Email Branding Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SENDER_COMPANY` | Company name in email templates | `Your Company` |
| `TARGET_COMPANY` | Target company name | `Your Company` |
| `COMPANY_DOMAIN` | Company domain | `example.com` |
| `COMPANY_LOGO_URL` | URL to company logo for emails | `https://example.com/logo.png` |

#### Email Configuration Examples

**Development (console output):**
```bash
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
APP_SEND_EMAILS_IN_DEV=False
```

**Development (actually send emails):**
```bash
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
APP_SEND_EMAILS_IN_DEV=True
EMAIL_HOST=smtp.mailtrap.io
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_mailtrap_user
EMAIL_HOST_PASSWORD=your_mailtrap_password
```

**Production (SMTP):**
```bash
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_USE_TLS=False
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your_sendgrid_api_key
DEFAULT_FROM_EMAIL=noreply@yourdomain.com

# Branding
SENDER_COMPANY=Your Company Name
COMPANY_DOMAIN=yourdomain.com
COMPANY_LOGO_URL=https://yourdomain.com/logo.png
```

---

### AWS S3 / CloudFront

File storage configuration for production environments.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `AWS_ACCESS_KEY_ID` | AWS access key | *(empty)* | For S3 only |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | *(empty)* | For S3 only |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket name | *(empty)* | For S3 only |
| `AWS_S3_REGION_NAME` | AWS region | `us-east-1` | For S3 only |
| `AWS_S3_CUSTOM_DOMAIN` | CloudFront or custom domain | *(empty)* | No |
| `AWS_CLOUDFRONT_KEY_ID` | CloudFront key ID for signed URLs | *(empty)* | No |
| `AWS_CLOUDFRONT_KEY` | CloudFront private key | *(empty)* | No |

#### AWS Configuration Examples

**S3 Only:**
```bash
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1
```

**S3 + CloudFront:**
```bash
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1
AWS_S3_CUSTOM_DOMAIN=d123456789.cloudfront.net
```

**CloudFront with Signed URLs:**
```bash
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1
AWS_S3_CUSTOM_DOMAIN=d123456789.cloudfront.net
AWS_CLOUDFRONT_KEY_ID=K1234567890
AWS_CLOUDFRONT_KEY="-----BEGIN RSA PRIVATE KEY-----\n..."
```

---

## Configuration Profiles

Pre-configured profiles for common deployment scenarios.

### Local Development Profile

```bash
# Core
ENVIRONMENT=local
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
NODE_ENV=development

# Database
POSTGRESQL_DBNAME=myapp_db
POSTGRESQL_USER=postgres
POSTGRESQL_PASSWORD=postgres
POSTGRESQL_HOST=localhost
POSTGRESQL_PORT=5432

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# URLs
BASE_URL=http://localhost:8000/api
NUXT_BASE_URL=http://localhost:8000/api
FRONTEND_URL=http://localhost:3000

# Authentication
TOKEN_ACCESS_LIFETIME_SECONDS=3600
TOKEN_REFRESH_LIFETIME_SECONDS=604800

# App Settings
APP_ALLOW_OPEN_REGISTRATION=True
APP_REQUIRE_INVITATION_TO_REGISTER=False
APP_REQUIRE_EMAIL_VERIFICATION=False
APP_SEND_EMAILS_IN_DEV=False

# Email
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

### Docker Development Profile

```bash
# Core
ENVIRONMENT=local
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
NODE_ENV=development

# Database (Docker service names)
POSTGRESQL_DBNAME=myapp_db
POSTGRESQL_USER=postgres
POSTGRESQL_PASSWORD=postgres
POSTGRESQL_HOST=db
POSTGRESQL_PORT=5432

# Redis (Docker service name)
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=monorepo_password

# URLs
BASE_URL=http://backend:8000/api
NUXT_BASE_URL=http://backend:8000/api
FRONTEND_URL=http://localhost:3000

# Same app settings as local...
```

### Production Profile

```bash
# Core
ENVIRONMENT=production
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com,api.yourdomain.com
NODE_ENV=production
SECRET_KEY=your-very-secure-50-character-secret-key

# Database (production)
POSTGRESQL_DBNAME=production_db
POSTGRESQL_USER=app_user
POSTGRESQL_PASSWORD=secure_database_password
POSTGRESQL_HOST=db.yourdomain.com
POSTGRESQL_PORT=5432

# Redis (production)
REDIS_HOST=redis.yourdomain.com
REDIS_PORT=6379
REDIS_PASSWORD=secure_redis_password

# URLs
BASE_URL=https://api.yourdomain.com/api
NUXT_BASE_URL=https://api.yourdomain.com/api
FRONTEND_URL=https://yourdomain.com

# Authentication (stricter settings)
TOKEN_ACCESS_LIFETIME_SECONDS=900
TOKEN_REFRESH_LIFETIME_SECONDS=86400

# App Settings
APP_ALLOW_OPEN_REGISTRATION=False
APP_REQUIRE_INVITATION_TO_REGISTER=True
APP_REQUIRE_EMAIL_VERIFICATION=True
APP_WEB_CONCURRENCY=4
APP_PYTHON_MAX_THREADS=2
API_RATE_LIMIT_PER_MINUTE=60

# Email (production)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your_sendgrid_api_key
DEFAULT_FROM_EMAIL=noreply@yourdomain.com

# AWS S3 (file storage)
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1
```

---

## Security Best Practices

### Secrets Management

1. **Never commit `.env` to version control**
   ```bash
   # .gitignore should include:
   .env
   .env.local
   .env.*.local
   ```

2. **Use secrets managers in production**
   - AWS Secrets Manager
   - HashiCorp Vault
   - Azure Key Vault
   - Google Secret Manager

3. **Rotate secrets regularly**
   - SECRET_KEY: Every 90 days
   - Database passwords: Every 30-90 days
   - API keys: Every 30 days or on personnel changes

### Production Checklist

| Setting | Recommendation |
|---------|----------------|
| `DEBUG` | Must be `False` |
| `SECRET_KEY` | Generate unique 50+ character key |
| `ALLOWED_HOSTS` | Only your domain(s), no wildcards |
| `POSTGRESQL_PASSWORD` | Strong, unique password |
| `REDIS_PASSWORD` | Set a password, don't leave empty |
| `EMAIL_BACKEND` | Use SMTP, not console |
| `APP_REQUIRE_EMAIL_VERIFICATION` | Should be `True` |

### Environment-Specific Settings

```bash
# NEVER use in production
DEBUG=True                         # Exposes sensitive info
EMAIL_BACKEND=console.EmailBackend # Doesn't send real emails
POSTGRESQL_PASSWORD=postgres       # Weak password

# ALWAYS set in production
DEBUG=False
SECRET_KEY=<strong-random-key>
ALLOWED_HOSTS=<your-domains-only>
```

---

## Troubleshooting

### Environment Not Loading

If environment variables aren't being read:

```bash
# Check file exists
ls -la .env

# Check file permissions
chmod 644 .env

# Verify syntax (no spaces around =)
cat .env | grep -v "^#" | grep "="
```

### Database Connection Issues

```bash
# Test PostgreSQL connection
psql -h $POSTGRESQL_HOST -U $POSTGRESQL_USER -d $POSTGRESQL_DBNAME -c "SELECT 1;"

# Check Django can connect
cd apps/backend
python manage.py dbshell
```

### Redis Connection Issues

```bash
# Test Redis connection
redis-cli -h $REDIS_HOST -p $REDIS_PORT -a $REDIS_PASSWORD ping

# Expected output: PONG
```

### CORS Errors

If you're getting CORS errors, check:

1. `FRONTEND_URL` matches your frontend's actual URL
2. The frontend URL uses the correct protocol (http vs https)
3. No trailing slash in the URL

```bash
# Correct
FRONTEND_URL=http://localhost:3000

# Incorrect
FRONTEND_URL=http://localhost:3000/
FRONTEND_URL=localhost:3000
```

### Email Not Sending

```bash
# Check email backend setting
echo $EMAIL_BACKEND

# For development, use console backend
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Test email configuration
cd apps/backend
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])
```

---

## Related Documentation

- [Installation Guide](./installation.md) - Setting up the development environment
- [First Run Guide](./first-run.md) - First-time setup walkthrough
- [Environment Variables Reference](../configuration/environment-variables.md) - Complete variable listing
- [Docker Configuration](../configuration/docker.md) - Docker-specific settings
- [Enable/Disable Features](../configuration/enable-disable-features.md) - Feature toggle guide
- [Production Deployment](../deployment/production-checklist.md) - Production readiness checklist
