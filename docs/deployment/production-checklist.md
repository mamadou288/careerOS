# Production Readiness Checklist

A comprehensive checklist to ensure your Django + Nuxt monorepo application is ready for production deployment. Complete all items before going live.

## Table of Contents

- [Overview](#overview)
- [Quick Checklist Summary](#quick-checklist-summary)
- [Security Checklist](#security-checklist)
- [Environment Configuration](#environment-configuration)
- [Database Checklist](#database-checklist)
- [Backend Checklist](#backend-checklist)
- [Frontend Checklist](#frontend-checklist)
- [Infrastructure Checklist](#infrastructure-checklist)
- [Performance Checklist](#performance-checklist)
- [Monitoring and Logging](#monitoring-and-logging)
- [Backup and Recovery](#backup-and-recovery)
- [Pre-Launch Final Checks](#pre-launch-final-checks)
- [Post-Launch Verification](#post-launch-verification)
- [Related Documentation](#related-documentation)

---

## Overview

This checklist covers all aspects of production readiness for the Django + Nuxt monorepo. Use it to ensure nothing is missed before deploying to production.

### How to Use This Checklist

1. **Go through each section systematically**
2. **Mark items as complete** using the checkboxes
3. **Document any exceptions** and their justification
4. **Keep a copy** with your deployment documentation
5. **Review periodically** after major updates

### Risk Levels

| Symbol | Meaning |
|--------|---------|
| **CRITICAL** | Must be completed - security or stability risk |
| **HIGH** | Strongly recommended - significant impact |
| **MEDIUM** | Recommended - improves production quality |
| **LOW** | Nice to have - optional enhancement |

---

## Quick Checklist Summary

Use this quick reference before every deployment:

```
Pre-Deployment Quick Check:
[ ] DEBUG=False
[ ] SECRET_KEY is unique and secure
[ ] ALLOWED_HOSTS configured
[ ] Database credentials secured
[ ] SSL/HTTPS enabled
[ ] Static files collected
[ ] Migrations applied
[ ] Tests passing
[ ] Backups configured
[ ] Monitoring enabled
```

---

## Security Checklist

### Django Security Settings

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 1.1 | `DEBUG=False` in production environment | **CRITICAL** | [ ] |
| 1.2 | Strong `SECRET_KEY` generated (50+ characters) | **CRITICAL** | [ ] |
| 1.3 | `SECRET_KEY` not committed to version control | **CRITICAL** | [ ] |
| 1.4 | `ALLOWED_HOSTS` configured with valid domains only | **CRITICAL** | [ ] |
| 1.5 | `SECURE_SSL_REDIRECT=True` enforces HTTPS | **HIGH** | [ ] |
| 1.6 | `SESSION_COOKIE_SECURE=True` | **HIGH** | [ ] |
| 1.7 | `CSRF_COOKIE_SECURE=True` | **HIGH** | [ ] |
| 1.8 | `SECURE_HSTS_SECONDS` set (31536000 recommended) | **HIGH** | [ ] |
| 1.9 | `SECURE_HSTS_INCLUDE_SUBDOMAINS=True` | **MEDIUM** | [ ] |
| 1.10 | `SECURE_CONTENT_TYPE_NOSNIFF=True` | **MEDIUM** | [ ] |
| 1.11 | `X_FRAME_OPTIONS='DENY'` or `'SAMEORIGIN'` | **MEDIUM** | [ ] |
| 1.12 | `SECURE_BROWSER_XSS_FILTER=True` | **MEDIUM** | [ ] |

#### Generate Secure Secret Key

```bash
# Method 1: Using Django
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Method 2: Using OpenSSL
openssl rand -base64 50

# Method 3: Using Python
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

### Authentication Security

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 2.1 | JWT token lifetimes configured appropriately | **HIGH** | [ ] |
| 2.2 | Access token lifetime ≤ 15 minutes | **HIGH** | [ ] |
| 2.3 | Refresh token lifetime ≤ 7 days | **MEDIUM** | [ ] |
| 2.4 | Password validation rules enabled | **HIGH** | [ ] |
| 2.5 | Account lockout after failed attempts configured | **HIGH** | [ ] |
| 2.6 | Email verification required for new accounts | **MEDIUM** | [ ] |
| 2.7 | Invitation-only registration enabled (if applicable) | **LOW** | [ ] |

#### Recommended JWT Configuration

```bash
# .env.production
TOKEN_ACCESS_LIFETIME_SECONDS=900      # 15 minutes
TOKEN_REFRESH_LIFETIME_SECONDS=604800  # 7 days
```

### CORS and API Security

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 3.1 | CORS origins restricted to known domains | **CRITICAL** | [ ] |
| 3.2 | No wildcard (`*`) in CORS allowed origins | **CRITICAL** | [ ] |
| 3.3 | API rate limiting configured | **HIGH** | [ ] |
| 3.4 | API authentication required for sensitive endpoints | **HIGH** | [ ] |
| 3.5 | RBAC permissions properly configured | **HIGH** | [ ] |

### Secrets Management

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 4.1 | All secrets stored in environment variables | **CRITICAL** | [ ] |
| 4.2 | No secrets in version control | **CRITICAL** | [ ] |
| 4.3 | `.env.production` in `.gitignore` | **CRITICAL** | [ ] |
| 4.4 | Consider secrets manager (AWS Secrets Manager, Vault) | **MEDIUM** | [ ] |
| 4.5 | Rotate credentials after any security incident | **HIGH** | [ ] |

---

## Environment Configuration

### Required Environment Variables

| # | Variable | Priority | Status |
|---|----------|----------|--------|
| 5.1 | `ENVIRONMENT=production` | **CRITICAL** | [ ] |
| 5.2 | `DEBUG=False` | **CRITICAL** | [ ] |
| 5.3 | `SECRET_KEY` is set and secure | **CRITICAL** | [ ] |
| 5.4 | `ALLOWED_HOSTS` configured | **CRITICAL** | [ ] |
| 5.5 | All `POSTGRESQL_*` variables set correctly | **CRITICAL** | [ ] |
| 5.6 | All `REDIS_*` variables set correctly | **HIGH** | [ ] |
| 5.7 | `BASE_URL` and `NUXT_BASE_URL` point to production API | **CRITICAL** | [ ] |
| 5.8 | `FRONTEND_URL` set for CORS and emails | **HIGH** | [ ] |

### Production Environment Template

```bash
# .env.production - Template

# ===========================================
# CORE SETTINGS
# ===========================================
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=<generate-unique-key>
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com

# ===========================================
# DATABASE
# ===========================================
POSTGRESQL_DBNAME=production_db
POSTGRESQL_USER=db_user
POSTGRESQL_PASSWORD=<secure-password>
POSTGRESQL_HOST=<database-host>
POSTGRESQL_PORT=5432

# ===========================================
# REDIS
# ===========================================
REDIS_HOST=<redis-host>
REDIS_PORT=6379
REDIS_PASSWORD=<secure-password>

# ===========================================
# URLS
# ===========================================
BASE_URL=https://api.yourdomain.com/api
NUXT_BASE_URL=https://api.yourdomain.com/api
FRONTEND_URL=https://yourdomain.com

# ===========================================
# AUTHENTICATION
# ===========================================
TOKEN_ACCESS_LIFETIME_SECONDS=900
TOKEN_REFRESH_LIFETIME_SECONDS=604800

# ===========================================
# APPLICATION
# ===========================================
APP_ALLOW_OPEN_REGISTRATION=False
APP_REQUIRE_INVITATION_TO_REGISTER=True
APP_REQUIRE_EMAIL_VERIFICATION=True
APP_WEB_CONCURRENCY=4
APP_PYTHON_MAX_THREADS=2

# ===========================================
# EMAIL (SMTP)
# ===========================================
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.provider.com
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_HOST_USER=<smtp-user>
EMAIL_HOST_PASSWORD=<smtp-password>
DEFAULT_FROM_EMAIL=noreply@yourdomain.com

# ===========================================
# AWS S3 (if using)
# ===========================================
AWS_ACCESS_KEY_ID=<access-key>
AWS_SECRET_ACCESS_KEY=<secret-key>
AWS_STORAGE_BUCKET_NAME=<bucket-name>
AWS_S3_REGION_NAME=us-east-1
```

---

## Database Checklist

### Database Configuration

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 6.1 | Using managed database service (RDS, Cloud SQL) | **HIGH** | [ ] |
| 6.2 | Database is not publicly accessible | **CRITICAL** | [ ] |
| 6.3 | Strong password for database user | **CRITICAL** | [ ] |
| 6.4 | Database user has minimal required permissions | **HIGH** | [ ] |
| 6.5 | SSL/TLS enabled for database connections | **HIGH** | [ ] |
| 6.6 | Connection pooling configured (CONN_MAX_AGE) | **MEDIUM** | [ ] |

### Database Migrations

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 7.1 | All migrations applied (`python manage.py migrate`) | **CRITICAL** | [ ] |
| 7.2 | Migration history is clean (no conflicts) | **HIGH** | [ ] |
| 7.3 | Migrations tested on staging before production | **HIGH** | [ ] |
| 7.4 | Rollback plan documented for migrations | **MEDIUM** | [ ] |

### Database Backups

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 8.1 | Automated daily backups configured | **CRITICAL** | [ ] |
| 8.2 | Backup retention policy defined (30+ days) | **HIGH** | [ ] |
| 8.3 | Backup restoration tested successfully | **HIGH** | [ ] |
| 8.4 | Point-in-time recovery enabled (if available) | **MEDIUM** | [ ] |
| 8.5 | Backups stored in separate region/location | **MEDIUM** | [ ] |

---

## Backend Checklist

### Django Application

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 9.1 | All unit tests passing | **CRITICAL** | [ ] |
| 9.2 | Static files collected (`collectstatic`) | **CRITICAL** | [ ] |
| 9.3 | Gunicorn or uWSGI configured (not runserver) | **CRITICAL** | [ ] |
| 9.4 | Proper number of workers configured | **HIGH** | [ ] |
| 9.5 | Health check endpoint implemented | **HIGH** | [ ] |
| 9.6 | Admin panel secured and accessible | **HIGH** | [ ] |
| 9.7 | Superuser account created | **HIGH** | [ ] |
| 9.8 | Django admin password is strong | **CRITICAL** | [ ] |

#### Gunicorn Worker Calculation

```python
# Rule of thumb: (2 × CPU cores) + 1
# For 2 CPU cores: 5 workers
# For 4 CPU cores: 9 workers

# .env.production
APP_WEB_CONCURRENCY=5
APP_PYTHON_MAX_THREADS=2
```

### Celery Workers

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 10.1 | Celery worker running and connected to Redis | **HIGH** | [ ] |
| 10.2 | Celery Beat scheduler running (if using scheduled tasks) | **HIGH** | [ ] |
| 10.3 | Task acknowledgment configured (`task_acks_late=True`) | **MEDIUM** | [ ] |
| 10.4 | Task retry policies configured | **MEDIUM** | [ ] |
| 10.5 | Dead letter queue for failed tasks | **LOW** | [ ] |

### Email Configuration

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 11.1 | SMTP credentials configured | **HIGH** | [ ] |
| 11.2 | Email sending tested successfully | **HIGH** | [ ] |
| 11.3 | `DEFAULT_FROM_EMAIL` set to valid address | **HIGH** | [ ] |
| 11.4 | Email templates reviewed for branding | **MEDIUM** | [ ] |
| 11.5 | SPF/DKIM/DMARC records configured for domain | **MEDIUM** | [ ] |

---

## Frontend Checklist

### Nuxt Application

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 12.1 | Production build successful (`npm run build`) | **CRITICAL** | [ ] |
| 12.2 | No TypeScript errors | **HIGH** | [ ] |
| 12.3 | No ESLint warnings/errors | **MEDIUM** | [ ] |
| 12.4 | Environment variables configured for production | **CRITICAL** | [ ] |
| 12.5 | API base URL points to production backend | **CRITICAL** | [ ] |
| 12.6 | SSR working correctly | **HIGH** | [ ] |

### Frontend Performance

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 13.1 | Bundle size optimized (code splitting enabled) | **HIGH** | [ ] |
| 13.2 | Images optimized and properly sized | **MEDIUM** | [ ] |
| 13.3 | Lazy loading implemented for heavy components | **MEDIUM** | [ ] |
| 13.4 | CDN configured for static assets | **HIGH** | [ ] |
| 13.5 | Gzip/Brotli compression enabled | **HIGH** | [ ] |

### SEO and Accessibility

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 14.1 | Meta tags configured for all pages | **MEDIUM** | [ ] |
| 14.2 | Open Graph tags for social sharing | **LOW** | [ ] |
| 14.3 | Sitemap generated | **LOW** | [ ] |
| 14.4 | robots.txt configured | **MEDIUM** | [ ] |
| 14.5 | Favicon and app icons configured | **LOW** | [ ] |

---

## Infrastructure Checklist

### Server Configuration

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 15.1 | Server meets minimum requirements (2 CPU, 4GB RAM) | **CRITICAL** | [ ] |
| 15.2 | Operating system security updates applied | **CRITICAL** | [ ] |
| 15.3 | Firewall configured (only necessary ports open) | **CRITICAL** | [ ] |
| 15.4 | SSH key authentication (no password auth) | **HIGH** | [ ] |
| 15.5 | Fail2ban or similar intrusion prevention installed | **MEDIUM** | [ ] |

### Docker Configuration

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 16.1 | Production Docker Compose file created | **HIGH** | [ ] |
| 16.2 | Containers restart automatically (`restart: always`) | **HIGH** | [ ] |
| 16.3 | Health checks configured for all services | **HIGH** | [ ] |
| 16.4 | Non-root users in containers | **MEDIUM** | [ ] |
| 16.5 | Resource limits set for containers | **MEDIUM** | [ ] |
| 16.6 | Volumes configured for persistent data | **CRITICAL** | [ ] |

### SSL/TLS Configuration

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 17.1 | SSL certificate installed and valid | **CRITICAL** | [ ] |
| 17.2 | Certificate auto-renewal configured | **HIGH** | [ ] |
| 17.3 | HTTP to HTTPS redirect enabled | **HIGH** | [ ] |
| 17.4 | TLS 1.2+ only (no TLS 1.0/1.1) | **HIGH** | [ ] |
| 17.5 | Strong cipher suites configured | **MEDIUM** | [ ] |
| 17.6 | HSTS header enabled | **HIGH** | [ ] |

#### SSL Certificate Verification

```bash
# Check certificate expiry
openssl s_client -connect yourdomain.com:443 -servername yourdomain.com 2>/dev/null | openssl x509 -noout -dates

# Test SSL configuration
curl -I https://yourdomain.com
```

### Reverse Proxy (Nginx)

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 18.1 | Nginx configuration tested (`nginx -t`) | **CRITICAL** | [ ] |
| 18.2 | Gzip compression enabled | **HIGH** | [ ] |
| 18.3 | Proper proxy headers set (X-Real-IP, X-Forwarded-For) | **HIGH** | [ ] |
| 18.4 | Static file caching headers configured | **HIGH** | [ ] |
| 18.5 | Client max body size set for uploads | **MEDIUM** | [ ] |
| 18.6 | Security headers configured | **HIGH** | [ ] |

---

## Performance Checklist

### Backend Performance

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 19.1 | Database queries optimized (no N+1 queries) | **HIGH** | [ ] |
| 19.2 | Database indexes created for common queries | **HIGH** | [ ] |
| 19.3 | Redis caching implemented for frequent data | **MEDIUM** | [ ] |
| 19.4 | Pagination implemented for list endpoints | **HIGH** | [ ] |
| 19.5 | Async tasks for heavy operations | **MEDIUM** | [ ] |

### Frontend Performance

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 20.1 | Lighthouse performance score > 80 | **HIGH** | [ ] |
| 20.2 | First Contentful Paint < 2 seconds | **HIGH** | [ ] |
| 20.3 | Time to Interactive < 5 seconds | **HIGH** | [ ] |
| 20.4 | No render-blocking resources | **MEDIUM** | [ ] |
| 20.5 | Service worker configured (if PWA) | **LOW** | [ ] |

### Load Testing

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 21.1 | Load testing performed with expected traffic | **HIGH** | [ ] |
| 21.2 | Application handles 2x expected peak traffic | **MEDIUM** | [ ] |
| 21.3 | Response times acceptable under load | **HIGH** | [ ] |
| 21.4 | No memory leaks identified | **HIGH** | [ ] |

---

## Monitoring and Logging

### Application Monitoring

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 22.1 | Error tracking service configured (Sentry, etc.) | **HIGH** | [ ] |
| 22.2 | APM tool configured (Datadog, New Relic, etc.) | **MEDIUM** | [ ] |
| 22.3 | Uptime monitoring configured | **HIGH** | [ ] |
| 22.4 | Alert thresholds defined | **HIGH** | [ ] |
| 22.5 | On-call rotation established | **MEDIUM** | [ ] |

### Logging

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 23.1 | Structured logging implemented (JSON format) | **HIGH** | [ ] |
| 23.2 | Log aggregation service configured | **MEDIUM** | [ ] |
| 23.3 | Log retention policy defined | **MEDIUM** | [ ] |
| 23.4 | Sensitive data not logged | **CRITICAL** | [ ] |
| 23.5 | Log levels appropriate for production | **MEDIUM** | [ ] |

### Health Checks

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 24.1 | Health check endpoint returns proper status | **HIGH** | [ ] |
| 24.2 | Health checks verify database connectivity | **HIGH** | [ ] |
| 24.3 | Health checks verify Redis connectivity | **HIGH** | [ ] |
| 24.4 | Load balancer health checks configured | **HIGH** | [ ] |

#### Health Check Endpoint Example

```bash
# Test health check
curl -i https://api.yourdomain.com/api/health/

# Expected response
HTTP/2 200
Content-Type: application/json

{
  "status": "healthy",
  "database": true,
  "cache": true
}
```

---

## Backup and Recovery

### Backup Strategy

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 25.1 | Database backup schedule configured | **CRITICAL** | [ ] |
| 25.2 | Media/uploads backup configured | **HIGH** | [ ] |
| 25.3 | Configuration backup (env files, nginx, etc.) | **HIGH** | [ ] |
| 25.4 | Backup encryption enabled | **MEDIUM** | [ ] |
| 25.5 | Backups stored off-site | **HIGH** | [ ] |

### Recovery Procedures

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 26.1 | Database restore procedure documented | **CRITICAL** | [ ] |
| 26.2 | Database restore tested successfully | **CRITICAL** | [ ] |
| 26.3 | Recovery time objective (RTO) defined | **MEDIUM** | [ ] |
| 26.4 | Recovery point objective (RPO) defined | **MEDIUM** | [ ] |
| 26.5 | Disaster recovery plan documented | **HIGH** | [ ] |

### Rollback Procedures

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 27.1 | Application rollback procedure documented | **HIGH** | [ ] |
| 27.2 | Previous version images available | **HIGH** | [ ] |
| 27.3 | Database rollback plan (if needed) | **MEDIUM** | [ ] |
| 27.4 | Rollback tested in staging | **MEDIUM** | [ ] |

---

## Pre-Launch Final Checks

### Final Security Review

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 28.1 | Security audit completed | **HIGH** | [ ] |
| 28.2 | Penetration testing performed (if required) | **MEDIUM** | [ ] |
| 28.3 | Dependency vulnerabilities checked | **HIGH** | [ ] |
| 28.4 | No debug endpoints exposed | **CRITICAL** | [ ] |
| 28.5 | Error pages don't leak sensitive info | **HIGH** | [ ] |

### Documentation

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 29.1 | Deployment runbook documented | **HIGH** | [ ] |
| 29.2 | Incident response procedures documented | **HIGH** | [ ] |
| 29.3 | Contact information for team members | **HIGH** | [ ] |
| 29.4 | Third-party service contacts documented | **MEDIUM** | [ ] |
| 29.5 | Architecture diagram up to date | **MEDIUM** | [ ] |

### Team Readiness

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 30.1 | Team members have production access | **HIGH** | [ ] |
| 30.2 | Monitoring dashboards accessible | **HIGH** | [ ] |
| 30.3 | Communication channels established | **HIGH** | [ ] |
| 30.4 | Launch schedule communicated | **MEDIUM** | [ ] |

---

## Post-Launch Verification

### Immediate Checks (First 5 Minutes)

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 31.1 | Application accessible via production URL | **CRITICAL** | [ ] |
| 31.2 | SSL certificate working | **CRITICAL** | [ ] |
| 31.3 | Login functionality working | **CRITICAL** | [ ] |
| 31.4 | No errors in application logs | **CRITICAL** | [ ] |
| 31.5 | Database connections stable | **CRITICAL** | [ ] |

### Extended Checks (First Hour)

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 32.1 | All critical user flows working | **CRITICAL** | [ ] |
| 32.2 | Email sending working | **HIGH** | [ ] |
| 32.3 | Background tasks processing | **HIGH** | [ ] |
| 32.4 | Performance metrics within acceptable range | **HIGH** | [ ] |
| 32.5 | No unusual error rates | **HIGH** | [ ] |

### Extended Monitoring (First 24 Hours)

| # | Check | Priority | Status |
|---|-------|----------|--------|
| 33.1 | Memory usage stable (no leaks) | **HIGH** | [ ] |
| 33.2 | CPU usage within expected range | **HIGH** | [ ] |
| 33.3 | Database performance acceptable | **HIGH** | [ ] |
| 33.4 | Response times consistent | **HIGH** | [ ] |
| 33.5 | No unexpected errors in logs | **HIGH** | [ ] |

---

## Printable Checklist

Use this condensed version for quick reference:

```
=================================================
PRODUCTION DEPLOYMENT CHECKLIST
=================================================

PRE-DEPLOYMENT
--------------
Security:
[ ] DEBUG=False
[ ] SECRET_KEY unique and secure
[ ] ALLOWED_HOSTS configured
[ ] CORS restricted
[ ] No secrets in version control

Database:
[ ] Connection string correct
[ ] Migrations applied
[ ] Backups configured
[ ] Restore tested

Backend:
[ ] Tests passing
[ ] Static files collected
[ ] Gunicorn configured
[ ] Health check endpoint working

Frontend:
[ ] Production build successful
[ ] API URL configured
[ ] SSR working

Infrastructure:
[ ] SSL certificate installed
[ ] Firewall configured
[ ] Reverse proxy configured
[ ] Docker health checks enabled

Monitoring:
[ ] Error tracking enabled
[ ] Logging configured
[ ] Alerts set up

DEPLOYMENT
----------
[ ] Pull latest images
[ ] Run migrations
[ ] Restart services
[ ] Verify health checks

POST-DEPLOYMENT
---------------
[ ] Site accessible
[ ] Login working
[ ] No errors in logs
[ ] Email working
[ ] Background tasks running

=================================================
Deployed by: ________________ Date: ____________
=================================================
```

---

## Related Documentation

- [Deploy to Production Cookbook](../cookbooks/deploy-to-production.md) - Step-by-step deployment guide
- [Cloud Providers](./cloud-providers.md) - Platform-specific deployment guides
- [Environment Variables](../configuration/environment-variables.md) - Complete variable reference
- [Docker Configuration](../configuration/docker.md) - Docker setup guide
- [Backend Architecture](../architecture/backend.md) - Backend overview
- [Frontend Architecture](../architecture/frontend.md) - Frontend overview
- [Security Best Practices](../getting-started/configuration.md#security-best-practices) - Security configuration
