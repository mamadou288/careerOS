# System Architecture Overview

This document provides a high-level overview of the Django + Nuxt monorepo architecture, including service interactions, data flow, and key architectural decisions.

## Table of Contents

- [Architecture Diagram](#architecture-diagram)
- [Services Overview](#services-overview)
- [Data Flow](#data-flow)
- [Technology Stack](#technology-stack)
- [Communication Patterns](#communication-patterns)
- [Deployment Architecture](#deployment-architecture)
- [Security Architecture](#security-architecture)
- [Related Documentation](#related-documentation)

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐       │
│    │   Web Browser   │    │   Mobile App    │    │   API Client    │       │
│    └────────┬────────┘    └────────┬────────┘    └────────┬────────┘       │
│             │                      │                      │                 │
└─────────────┼──────────────────────┼──────────────────────┼─────────────────┘
              │                      │                      │
              ▼                      ▼                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           PRESENTATION LAYER                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌─────────────────────────────────────────────────────────────────┐      │
│    │                    NUXT 4 FRONTEND (Port 3000)                   │      │
│    ├─────────────────────────────────────────────────────────────────┤      │
│    │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐        │      │
│    │  │  Base    │  │   Auth   │  │   Site   │  │   Demo   │        │      │
│    │  │  Layer   │  │  Layer   │  │  Layer   │  │  Layer   │        │      │
│    │  └──────────┘  └──────────┘  └──────────┘  └──────────┘        │      │
│    │                                                                 │      │
│    │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │      │
│    │  │   Pinia     │  │   Nuxt UI   │  │    i18n     │             │      │
│    │  │   Stores    │  │   v4        │  │   (EN/FR)   │             │      │
│    │  └─────────────┘  └─────────────┘  └─────────────┘             │      │
│    └─────────────────────────────────────────────────────────────────┘      │
│                                      │                                       │
│                                      │ HTTP/REST                             │
│                                      ▼                                       │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            APPLICATION LAYER                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌─────────────────────────────────────────────────────────────────┐      │
│    │                 DJANGO BACKEND (Port 8000)                       │      │
│    ├─────────────────────────────────────────────────────────────────┤      │
│    │                                                                  │      │
│    │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │      │
│    │  │   app_users  │  │organizations │  │    files     │           │      │
│    │  │  (Users,     │  │ (Tenants,    │  │ (Attachments │           │      │
│    │  │   Auth,      │  │  Members)    │  │  Versioning) │           │      │
│    │  │   RBAC)      │  │              │  │              │           │      │
│    │  └──────────────┘  └──────────────┘  └──────────────┘           │      │
│    │                                                                  │      │
│    │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │      │
│    │  │    mails     │  │notifications │  │feature_flags │           │      │
│    │  │   (Email     │  │  (Real-time  │  │   (Waffle)   │           │      │
│    │  │  Templates)  │  │   Alerts)    │  │              │           │      │
│    │  └──────────────┘  └──────────────┘  └──────────────┘           │      │
│    │                                                                  │      │
│    │  ┌──────────────────────────────────────────────────────┐       │      │
│    │  │                   CORE MODULE                         │       │      │
│    │  │  (Base Models, Middleware, Utilities, Audit Logging) │       │      │
│    │  └──────────────────────────────────────────────────────┘       │      │
│    │                                                                  │      │
│    │  ┌──────────────────────────────────────────────────────┐       │      │
│    │  │              DJANGO REST FRAMEWORK                    │       │      │
│    │  │  (Serializers, ViewSets, JWT Auth, drf-spectacular)  │       │      │
│    │  └──────────────────────────────────────────────────────┘       │      │
│    └─────────────────────────────────────────────────────────────────┘      │
│                           │                    │                             │
│                           │                    │                             │
└───────────────────────────┼────────────────────┼─────────────────────────────┘
                            │                    │
              ┌─────────────┘                    └─────────────┐
              │                                                │
              ▼                                                ▼
┌─────────────────────────────────────┐    ┌─────────────────────────────────┐
│         BACKGROUND WORKERS          │    │           DATA LAYER            │
├─────────────────────────────────────┤    ├─────────────────────────────────┤
│                                     │    │                                 │
│  ┌─────────────────────────────┐   │    │  ┌──────────────────────────┐  │
│  │      CELERY WORKER          │   │    │  │     PostgreSQL 14        │  │
│  │  (Async Task Execution)     │   │    │  │  (Primary Database)      │  │
│  └─────────────────────────────┘   │    │  └──────────────────────────┘  │
│                                     │    │                                 │
│  ┌─────────────────────────────┐   │    │  ┌──────────────────────────┐  │
│  │      CELERY BEAT            │   │    │  │      Redis 7             │  │
│  │  (Scheduled Tasks)          │   │    │  │  (Cache + Broker)        │  │
│  └─────────────────────────────┘   │    │  └──────────────────────────┘  │
│                                     │    │                                 │
└─────────────────────────────────────┘    │  ┌──────────────────────────┐  │
                                           │  │    AWS S3 (Optional)     │  │
                                           │  │  (File Storage)          │  │
                                           │  └──────────────────────────┘  │
                                           └─────────────────────────────────┘
```

---

## Services Overview

The monorepo consists of six interconnected services orchestrated via Docker Compose:

### Frontend Service (Nuxt)

| Property | Value |
|----------|-------|
| **Container** | `monorepo_frontend` |
| **Port** | 3000 |
| **Framework** | Nuxt 4, Vue 3, TypeScript |
| **UI Library** | Nuxt UI v4, Tailwind CSS v4 |
| **State** | Pinia with persistence |

The frontend uses a **modular layers architecture** that organizes code by business domain:

- **Base Layer**: Shared infrastructure (CD components, utilities, types)
- **Auth Layer**: Authentication flows and user management UI
- **Site Layer**: Core site layout and navigation
- **Demo Layer**: Example components and demonstration pages

### Backend Service (Django)

| Property | Value |
|----------|-------|
| **Container** | `monorepo_backend` |
| **Port** | 8000 |
| **Framework** | Django 5.1.6, Django REST Framework |
| **API Docs** | drf-spectacular (OpenAPI 3.0) |
| **Admin** | Django Unfold |

The backend follows a Django apps architecture with clear separation of concerns:

| App | Responsibility |
|-----|----------------|
| `app` | Project settings and configuration |
| `app_users` | User management, authentication, RBAC |
| `core` | Base models, middleware, utilities |
| `organizations` | Multi-tenant organization management |
| `files` | File attachments and versioning |
| `mails` | Email templates and sending |
| `notifications` | Real-time notification system |
| `feature_flags` | Feature flag management with django-waffle |

### Database Service (PostgreSQL)

| Property | Value |
|----------|-------|
| **Container** | `monorepo_db` |
| **Port** | 5432 |
| **Version** | PostgreSQL 14 |
| **Volume** | `postgres_data` |

PostgreSQL serves as the primary data store with:
- Full ACID compliance for data integrity
- JSON field support for flexible data structures
- Multi-tenant data isolation at the application level

### Cache/Message Broker (Redis)

| Property | Value |
|----------|-------|
| **Container** | `monorepo_redis` |
| **Port** | 6379 |
| **Version** | Redis 7 Alpine |
| **Volume** | `redis_data` |

Redis provides:
- **Session caching**: Fast session storage and retrieval
- **Permission caching**: Cached RBAC permission lookups
- **Message broker**: Task queue for Celery workers
- **Result backend**: Storage for Celery task results

### Celery Worker

| Property | Value |
|----------|-------|
| **Container** | `monorepo_celery` |
| **Broker** | Redis |
| **Purpose** | Async task execution |

Handles background tasks including:
- Email sending
- File processing
- Data imports/exports
- Scheduled cleanup jobs

### Celery Beat

| Property | Value |
|----------|-------|
| **Container** | `monorepo_celery_beat` |
| **Purpose** | Task scheduling |

Manages periodic tasks:
- Scheduled reports
- Cache cleanup
- Data synchronization
- Health checks

---

## Data Flow

### Authentication Flow

```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│  Client  │      │ Frontend │      │ Backend  │      │   DB     │
└────┬─────┘      └────┬─────┘      └────┬─────┘      └────┬─────┘
     │                 │                 │                 │
     │ 1. Login Form   │                 │                 │
     │────────────────>│                 │                 │
     │                 │                 │                 │
     │                 │ 2. POST /api/auth/login           │
     │                 │────────────────>│                 │
     │                 │                 │                 │
     │                 │                 │ 3. Verify User  │
     │                 │                 │────────────────>│
     │                 │                 │                 │
     │                 │                 │ 4. User Data    │
     │                 │                 │<────────────────│
     │                 │                 │                 │
     │                 │ 5. JWT Tokens (Access + Refresh)  │
     │                 │<────────────────│                 │
     │                 │                 │                 │
     │ 6. Store tokens │                 │                 │
     │<────────────────│                 │                 │
     │                 │                 │                 │
```

### API Request Flow

```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│  Client  │      │ Frontend │      │ Backend  │      │  Redis   │      │   DB     │
└────┬─────┘      └────┬─────┘      └────┬─────┘      └────┬─────┘      └────┬─────┘
     │                 │                 │                 │                 │
     │ 1. User Action  │                 │                 │                 │
     │────────────────>│                 │                 │                 │
     │                 │                 │                 │                 │
     │                 │ 2. API Request + JWT Token        │                 │
     │                 │────────────────>│                 │                 │
     │                 │                 │                 │                 │
     │                 │                 │ 3. Check Permission Cache        │
     │                 │                 │────────────────>│                 │
     │                 │                 │                 │                 │
     │                 │                 │ 4. Cache Hit/Miss                │
     │                 │                 │<────────────────│                 │
     │                 │                 │                 │                 │
     │                 │                 │ 5. Query Data (if needed)        │
     │                 │                 │────────────────────────────────>│
     │                 │                 │                 │                 │
     │                 │                 │ 6. Data Response                 │
     │                 │                 │<────────────────────────────────│
     │                 │                 │                 │                 │
     │                 │ 7. JSON Response│                 │                 │
     │                 │<────────────────│                 │                 │
     │                 │                 │                 │                 │
     │ 8. Update UI    │                 │                 │                 │
     │<────────────────│                 │                 │                 │
```

### Background Task Flow

```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│ Backend  │      │  Redis   │      │  Celery  │      │   DB     │      │  Email   │
│          │      │ (Broker) │      │ Worker   │      │          │      │  Server  │
└────┬─────┘      └────┬─────┘      └────┬─────┘      └────┬─────┘      └────┬─────┘
     │                 │                 │                 │                 │
     │ 1. Queue Task   │                 │                 │                 │
     │────────────────>│                 │                 │                 │
     │                 │                 │                 │                 │
     │                 │ 2. Task Ready   │                 │                 │
     │                 │────────────────>│                 │                 │
     │                 │                 │                 │                 │
     │                 │                 │ 3. Load Data    │                 │
     │                 │                 │────────────────>│                 │
     │                 │                 │                 │                 │
     │                 │                 │ 4. Data         │                 │
     │                 │                 │<────────────────│                 │
     │                 │                 │                 │                 │
     │                 │                 │ 5. Send Email   │                 │
     │                 │                 │────────────────────────────────>│
     │                 │                 │                 │                 │
     │                 │ 6. Task Complete│                 │                 │
     │                 │<────────────────│                 │                 │
     │                 │                 │                 │                 │
```

---

## Technology Stack

### Backend Technologies

| Category | Technology | Version | Purpose |
|----------|------------|---------|---------|
| **Language** | Python | 3.11+ | Core language |
| **Framework** | Django | 5.1.6 | Web framework |
| **API** | Django REST Framework | Latest | REST API |
| **Auth** | djangorestframework-simplejwt | Latest | JWT authentication |
| **Database** | PostgreSQL | 14+ | Primary data store |
| **Cache** | Redis | 7+ | Caching and broker |
| **Task Queue** | Celery | Latest | Background tasks |
| **Feature Flags** | django-waffle | Latest | Feature toggles |
| **Audit** | django-auditlog | Latest | Change tracking |
| **API Docs** | drf-spectacular | Latest | OpenAPI schema |
| **Admin** | Django Unfold | Latest | Admin interface |

### Frontend Technologies

| Category | Technology | Version | Purpose |
|----------|------------|---------|---------|
| **Framework** | Nuxt | 4.0.0 | Vue meta-framework |
| **UI Framework** | Vue | 3.x | Reactive UI |
| **Language** | TypeScript | Latest | Type safety |
| **Components** | Nuxt UI | v4.1.0 | UI component library |
| **Styling** | Tailwind CSS | v4.0.0 | Utility-first CSS |
| **State** | Pinia | Latest | State management |
| **i18n** | @nuxtjs/i18n | Latest | Internationalization |
| **Testing** | Vitest | Latest | Unit testing |

### Infrastructure Technologies

| Category | Technology | Purpose |
|----------|------------|---------|
| **Containerization** | Docker | Service isolation |
| **Orchestration** | Docker Compose | Multi-service management |
| **CI/CD** | GitHub Actions | Automated testing and deployment |
| **Storage** | AWS S3 (optional) | File storage |
| **CDN** | CloudFront (optional) | Static asset delivery |

---

## Communication Patterns

### Frontend ↔ Backend

- **Protocol**: HTTP/HTTPS (REST API)
- **Format**: JSON
- **Authentication**: JWT tokens in Authorization header
- **Endpoints**: `/api/*` namespace

### Backend ↔ Database

- **Protocol**: PostgreSQL wire protocol
- **ORM**: Django ORM
- **Connection Pooling**: Managed by Django

### Backend ↔ Redis

- **Protocol**: Redis protocol
- **Use Cases**:
  - Session storage
  - Permission cache (TTL: 300s configurable)
  - Celery message broker
  - Celery result backend

### Backend ↔ Celery

- **Broker**: Redis
- **Result Backend**: Redis
- **Serialization**: JSON

---

## Deployment Architecture

### Development Environment

```
┌─────────────────────────────────────────────────────────────┐
│                    Docker Compose Network                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  frontend   │  │   backend   │  │    db       │         │
│  │   :3000     │  │   :8000     │  │   :5432     │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   redis     │  │   celery    │  │ celery-beat │         │
│  │   :6379     │  │             │  │             │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Production Considerations

For production deployment:

1. **Load Balancer**: Place Nginx/Traefik in front of services
2. **SSL Termination**: Handle HTTPS at load balancer level
3. **Database**: Use managed PostgreSQL (RDS, Cloud SQL)
4. **Redis**: Use managed Redis (ElastiCache, Memorystore)
5. **Storage**: Configure S3/GCS for file uploads
6. **Secrets**: Use secret management (Vault, AWS Secrets Manager)

---

## Security Architecture

### Authentication Layers

1. **JWT Access Tokens**: Short-lived (15 min default)
2. **JWT Refresh Tokens**: Longer-lived (24 hours default)
3. **Password Policies**: Configurable complexity, expiration
4. **Account Lockout**: Protection against brute force

### Authorization Layers

1. **Role-Based Access Control (RBAC)**: Granular permission system
2. **Time-Based Roles**: Role assignments with expiration
3. **Multi-Tenant Isolation**: Organization-level data separation
4. **Permission Caching**: Fast permission checks via Redis

### Security Features

| Feature | Implementation |
|---------|----------------|
| **CORS** | Configured via Django settings |
| **CSRF** | Django CSRF middleware |
| **XSS** | Template auto-escaping |
| **SQL Injection** | Django ORM parameterization |
| **Audit Logging** | django-auditlog for change tracking |

---

## Related Documentation

### Architecture Deep-Dives

- [Backend Architecture](./backend.md) - Django apps structure and patterns
- [Frontend Architecture](./frontend.md) - Nuxt layers and state management

### Feature Documentation

- [Authentication](../features/authentication.md) - JWT auth system
- [Role-Based Access Control](../features/rbac.md) - Permission system
- [Multi-Tenancy](../features/multi-tenancy.md) - Organization isolation
- [Background Jobs](../features/background-jobs.md) - Celery task queue
- [Audit Logging](../features/audit-logging.md) - Change tracking
- [Email System](../features/email-system.md) - Transactional emails

### Configuration

- [Docker Configuration](../configuration/docker.md) - Container setup
- [Environment Variables](../configuration/environment-variables.md) - All config options

### Getting Started

- [Installation Guide](../getting-started/installation.md) - Setup instructions
- [First Run Guide](../getting-started/first-run.md) - Initial configuration
