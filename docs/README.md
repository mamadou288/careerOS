# Documentation

Welcome to the Django + Nuxt Monorepo Starter documentation. This comprehensive guide covers all features, configuration options, and usage patterns for the template.

## Quick Navigation

| Section | Description |
|---------|-------------|
| [Getting Started](#getting-started) | Installation, configuration, and first-run guides |
| [Architecture](#architecture) | System design and architectural deep-dives |
| [Features](#features) | Documentation for all backend features |
| [Frontend](#frontend) | Frontend-specific documentation and patterns |
| [Configuration](#configuration) | Environment variables and feature toggles |
| [Cookbooks](#cookbooks) | Step-by-step tutorials for common tasks |
| [Deployment](#deployment) | Production deployment guides |
| [Troubleshooting](#troubleshooting) | Common issues and solutions |
| [Complete Index](#complete-documentation-index) | Full listing of all documentation files |

---

## Getting Started

New to this template? Start here to get up and running quickly.

| Document | Description |
|----------|-------------|
| [Installation Guide](./getting-started/installation.md) | Complete installation guide for Docker and local development |
| [Configuration Guide](./getting-started/configuration.md) | Environment variables and project configuration |
| [First Run Guide](./getting-started/first-run.md) | First-time setup walkthrough and verification steps |

**Quick Start:**

```bash
# Clone and setup
git clone <your-repo-url>
cd monorepo-django-nuxt-starter
make setup

# Start development servers
make dev
```

**Related Documentation:**
- See [Environment Variables](./configuration/environment-variables.md) for all configuration options
- See [Docker Configuration](./configuration/docker.md) for containerized setup

---

## Architecture

Understanding the system design and component interactions.

| Document | Description |
|----------|-------------|
| [System Overview](./architecture/overview.md) | High-level architecture, service diagram, and data flow |
| [Backend Architecture](./architecture/backend.md) | Django backend structure, apps, models, and API patterns |
| [Frontend Architecture](./architecture/frontend.md) | Nuxt frontend structure, layers system, and state management |

**Related Documentation:**
- See [Layers Architecture](./frontend/layers-architecture.md) for frontend module details
- See [API Documentation](./features/api-documentation.md) for API patterns

---

## Features

Comprehensive documentation for all backend features.

### User & Authentication

| Document | Description |
|----------|-------------|
| [User Management](./features/user-management.md) | User registration, profiles, email verification |
| [Authentication](./features/authentication.md) | JWT authentication, token refresh, session handling |
| [Role-Based Access Control](./features/rbac.md) | Permissions, roles, and access control |

**Related:** [Customize Authentication Cookbook](./cookbooks/customize-authentication.md)

### Multi-Tenancy & Organizations

| Document | Description |
|----------|-------------|
| [Multi-Tenancy](./features/multi-tenancy.md) | Organizations and multi-tenant data isolation |

### Data & Files

| Document | Description |
|----------|-------------|
| [File Attachments](./features/file-attachments.md) | File upload, versioning, and S3 storage |
| [Audit Logging](./features/audit-logging.md) | Model change tracking with django-auditlog |

**Related:** [Add a New Model Cookbook](./cookbooks/add-new-model.md)

### Communication

| Document | Description |
|----------|-------------|
| [Email System](./features/email-system.md) | Email configuration, templates, and sending |
| [Notifications](./features/notifications.md) | Real-time notification system |

### Developer Features

| Document | Description |
|----------|-------------|
| [Feature Flags](./features/feature-flags.md) | Feature flags with django-waffle |
| [Background Jobs](./features/background-jobs.md) | Celery tasks and scheduled jobs |
| [API Documentation](./features/api-documentation.md) | OpenAPI schema with drf-spectacular |

**Related:**
- [Enable/Disable Features](./configuration/enable-disable-features.md)
- [Add a New API Endpoint Cookbook](./cookbooks/add-new-api-endpoint.md)

---

## Frontend

Frontend-specific documentation covering Nuxt 4, Vue 3, and the layers architecture.

| Document | Description |
|----------|-------------|
| [Layers Architecture](./frontend/layers-architecture.md) | Nuxt modular layers system and organization |
| [Components](./frontend/components.md) | CD Components, Nuxt UI, and component patterns |
| [State Management](./frontend/state-management.md) | Pinia stores, persistence, and best practices |
| [Internationalization](./frontend/internationalization.md) | i18n setup, translations, and usage |
| [Testing](./frontend/testing.md) | Vitest testing setup, patterns, and utilities |

**Related Documentation:**
- See [Frontend Architecture](./architecture/frontend.md) for high-level architecture
- See [Add a New Frontend Layer Cookbook](./cookbooks/add-new-frontend-layer.md) for creating new layers

---

## Configuration

Complete reference for all configuration options.

| Document | Description |
|----------|-------------|
| [Enable/Disable Features](./configuration/enable-disable-features.md) | Feature toggle reference guide |
| [Environment Variables](./configuration/environment-variables.md) | Complete environment variable reference |
| [Docker Configuration](./configuration/docker.md) | Docker services and container configuration |

**Related Documentation:**
- See [Installation Guide](./getting-started/installation.md) for setup walkthrough
- See [Feature Flags](./features/feature-flags.md) for runtime feature toggles

---

## Cookbooks

Step-by-step tutorials for common development workflows.

| Cookbook | Description |
|----------|-------------|
| [Add a New API Endpoint](./cookbooks/add-new-api-endpoint.md) | Creating Django REST API endpoints |
| [Add a New Frontend Layer](./cookbooks/add-new-frontend-layer.md) | Creating new Nuxt modular layers |
| [Add a New Model](./cookbooks/add-new-model.md) | Adding Django models with migrations |
| [Customize Authentication](./cookbooks/customize-authentication.md) | Modifying authentication flows |
| [Deploy to Production](./cookbooks/deploy-to-production.md) | Production deployment walkthrough |

**Related Documentation:**
- See [API Documentation](./features/api-documentation.md) for API patterns
- See [Layers Architecture](./frontend/layers-architecture.md) for layer concepts
- See [Backend Architecture](./architecture/backend.md) for model patterns

---

## Deployment

Production deployment guides and checklists.

| Document | Description |
|----------|-------------|
| [Production Checklist](./deployment/production-checklist.md) | Pre-deployment checklist for production readiness |
| [Cloud Providers](./deployment/cloud-providers.md) | Deployment guides for AWS, GCP, and DigitalOcean |

**Related Documentation:**
- See [Deploy to Production Cookbook](./cookbooks/deploy-to-production.md) for step-by-step guide
- See [Environment Variables](./configuration/environment-variables.md) for production configuration
- See [Docker Configuration](./configuration/docker.md) for container setup

---

## Troubleshooting

Common issues and their solutions for development and production.

| Document | Description |
|----------|-------------|
| [Troubleshooting Guide](./TROUBLESHOOTING.md) | Comprehensive guide for diagnosing and fixing common issues |

**Quick Troubleshooting Tips:**
- Check Docker container logs: `docker compose logs -f <service>`
- Verify environment variables are correctly set
- Ensure database migrations are up to date
- Check the browser console and network tab for frontend issues

**Related Documentation:**
- See [Installation Guide](./getting-started/installation.md) for setup issues
- See [Docker Configuration](./configuration/docker.md) for container issues

---

## Complete Documentation Index

A complete listing of all documentation files organized by section.

### Getting Started
- [Installation Guide](./getting-started/installation.md) - Docker and local development setup
- [Configuration Guide](./getting-started/configuration.md) - Environment and project configuration
- [First Run Guide](./getting-started/first-run.md) - First-time setup and verification

### Architecture
- [System Overview](./architecture/overview.md) - High-level architecture and diagrams
- [Backend Architecture](./architecture/backend.md) - Django structure and patterns
- [Frontend Architecture](./architecture/frontend.md) - Nuxt structure and layers

### Features
- [User Management](./features/user-management.md) - User registration and profiles
- [Authentication](./features/authentication.md) - JWT and session handling
- [Role-Based Access Control](./features/rbac.md) - Permissions and roles
- [Multi-Tenancy](./features/multi-tenancy.md) - Organization-based isolation
- [File Attachments](./features/file-attachments.md) - File upload and storage
- [Audit Logging](./features/audit-logging.md) - Change tracking
- [Email System](./features/email-system.md) - Email configuration and templates
- [Notifications](./features/notifications.md) - Real-time notifications
- [Feature Flags](./features/feature-flags.md) - Runtime feature toggles
- [Background Jobs](./features/background-jobs.md) - Celery tasks
- [API Documentation](./features/api-documentation.md) - OpenAPI schema

### Frontend
- [Layers Architecture](./frontend/layers-architecture.md) - Modular layers system
- [Components](./frontend/components.md) - Component patterns
- [State Management](./frontend/state-management.md) - Pinia stores
- [Internationalization](./frontend/internationalization.md) - i18n setup
- [Testing](./frontend/testing.md) - Vitest testing

### Configuration
- [Enable/Disable Features](./configuration/enable-disable-features.md) - Feature toggles
- [Environment Variables](./configuration/environment-variables.md) - ENV reference
- [Docker Configuration](./configuration/docker.md) - Container setup

### Cookbooks
- [Add a New API Endpoint](./cookbooks/add-new-api-endpoint.md) - API development guide
- [Add a New Frontend Layer](./cookbooks/add-new-frontend-layer.md) - Layer development guide
- [Add a New Model](./cookbooks/add-new-model.md) - Model development guide
- [Customize Authentication](./cookbooks/customize-authentication.md) - Auth customization
- [Deploy to Production](./cookbooks/deploy-to-production.md) - Deployment guide

### Deployment
- [Production Checklist](./deployment/production-checklist.md) - Deployment checklist
- [Cloud Providers](./deployment/cloud-providers.md) - AWS, GCP, DigitalOcean guides

### Troubleshooting
- [Troubleshooting Guide](./TROUBLESHOOTING.md) - Common issues and solutions

---

## Additional Resources

### App-Specific Documentation

Detailed API documentation is available within each app:

- **Backend API Docs**: [`apps/backend/docs/api/README.md`](../apps/backend/docs/api/README.md)
- **User Management API**: [`apps/backend/app_users/docs/`](../apps/backend/app_users/docs/)
- **Frontend Layers Guide**: [`apps/frontend/LAYERS_GUIDE.md`](../apps/frontend/LAYERS_GUIDE.md)

### External Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Nuxt 4 Documentation](https://nuxt.com/docs)
- [Nuxt UI v4](https://ui.nuxt.com/docs)
- [Tailwind CSS v4](https://tailwindcss.com/docs)
- [Vue 3 Documentation](https://vuejs.org/)

---

## Service URLs

When running locally:

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Nuxt application |
| Backend API | http://localhost:8000/api/ | Django REST API |
| Django Admin | http://localhost:8000/admin/ | Admin interface |
| API Docs | http://localhost:8000/api/docs/ | Swagger/OpenAPI docs |

---

## Contributing to Documentation

Found an issue or want to improve the documentation?

1. Documentation files are in the `docs/` directory
2. Follow the established formatting patterns
3. Use relative links for internal references
4. Include code examples with proper syntax highlighting
5. Submit a pull request with your changes

---

**Need help?** Check the [Troubleshooting Guide](./TROUBLESHOOTING.md) for common issues and solutions, or open an issue.
