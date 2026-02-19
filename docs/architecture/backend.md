# Backend Architecture

This document provides a deep-dive into the Django backend architecture, covering the apps structure, models, API patterns, and key design decisions.

## Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Django Apps](#django-apps)
- [Base Models](#base-models)
- [API Patterns](#api-patterns)
- [Authentication Architecture](#authentication-architecture)
- [RBAC Architecture](#rbac-architecture)
- [Multi-Tenancy Architecture](#multi-tenancy-architecture)
- [Middleware Stack](#middleware-stack)
- [Background Tasks](#background-tasks)
- [API Documentation](#api-documentation)
- [Configuration](#configuration)
- [Related Documentation](#related-documentation)

---

## Overview

The backend is built with Django 5.1.6 and Django REST Framework, following a modular app-based architecture. Key features include:

- **Multi-tenant organization model** with tenant isolation
- **Role-Based Access Control (RBAC)** with hierarchical permissions
- **JWT Authentication** via djangorestframework-simplejwt
- **Audit logging** with django-auditlog
- **Background task processing** with Celery
- **API documentation** with drf-spectacular (OpenAPI 3.0)
- **Modern admin interface** with Django Unfold

---

## Project Structure

```
apps/backend/
├── app/                          # Main Django project
│   ├── settings.py               # Project settings
│   ├── urls.py                   # Root URL configuration
│   ├── celery.py                 # Celery configuration
│   ├── wsgi.py                   # WSGI entry point
│   └── admin_dashboard.py        # Unfold dashboard config
│
├── core/                         # Core utilities and base classes
│   ├── models.py                 # Base model classes
│   ├── middleware/               # Custom middleware
│   │   ├── organization.py       # Tenant resolution
│   │   └── security_logging.py   # Security audit logging
│   └── urls.py                   # Health check endpoints
│
├── app_users/                    # User management
│   ├── models/                   # User, Profile, Role, Permission
│   ├── views/                    # API views
│   ├── serializers/              # DRF serializers
│   ├── urls/                     # URL routing by domain
│   ├── permissions.py            # DRF permission classes
│   ├── decorators.py             # Permission decorators
│   └── utils/                    # Permission utilities
│
├── organizations/                # Multi-tenant organizations
│   ├── models/                   # Organization model
│   ├── views/                    # Organization CRUD
│   └── serializers/              # Organization serializers
│
├── files/                        # File attachments
│   ├── models/                   # FileAttachment model
│   ├── views/                    # File upload/download
│   └── serializers/              # File serializers
│
├── mails/                        # Email system
│   ├── services.py               # Email service classes
│   └── templates/                # Email templates
│
├── notifications/                # In-app notifications
│   ├── models/                   # Notification model
│   ├── views/                    # Notification API
│   └── serializers/              # Notification serializers
│
├── feature_flags/                # Feature flag management
│   └── (django-waffle integration)
│
└── manage.py                     # Django management script
```

---

## Django Apps

### app (Project Configuration)

The main Django project containing settings and root URL configuration.

| File | Purpose |
|------|---------|
| `settings.py` | All Django and third-party app configuration |
| `urls.py` | Root URL routing to all apps |
| `celery.py` | Celery application setup |
| `admin_dashboard.py` | Django Unfold dashboard callbacks |

### core (Shared Infrastructure)

Provides base models, middleware, and utilities used across all apps.

```python
# Base models available in core/models.py
from core.models import (
    TimeStampedModel,         # Auto timestamps (created_at, updated_at)
    AuditedModel,             # Timestamps + created_by/updated_by
    OrganizationScopedMixin,  # Required organization FK
    GlobalWithOrganizationMixin,  # Optional organization FK
    FriendlyIdMixin,          # Human-readable identifiers
)
```

### app_users (User Management)

Comprehensive user management with RBAC. Organized by domain:

| Directory | Contents |
|-----------|----------|
| `models/` | AppUser, Profile, Role, Permission, RoleAssignment, Invitation |
| `views/` | auth_views, user_views, role_views, invitation_views |
| `serializers/` | user_serializers, role_serializers, invitation_serializers |
| `urls/` | auth, users, roles, invitations (domain-separated routing) |

### organizations (Multi-Tenancy)

Handles tenant management and isolation.

```python
class Organization(TimeStampedModel):
    name = models.CharField(max_length=255, unique=True)
    code = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    language = models.CharField(max_length=2, choices=LANGUAGE_CHOICES)
```

### files (File Attachments)

Generic file attachment system using Django's ContentTypes framework.

```python
class FileAttachment(OrganizationScopedMixin, AuditedModel):
    content_type = models.ForeignKey(ContentType, ...)  # Attached model type
    object_id = models.UUIDField()                       # Attached model ID
    content_object = GenericForeignKey()                 # Dynamic relation
    file_path = models.FileField(upload_to=...)          # Stored file
```

### mails (Email System)

Transactional email service with template support.

### notifications (In-App Notifications)

Organization-scoped notification system for user alerts.

---

## Base Models

The core app provides abstract base models that enforce consistency across the application.

### TimeStampedModel

```python
class TimeStampedModel(models.Model):
    """Base model with auto-updating timestamps."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        abstract = True
        ordering = ['-created_at']
```

**Features:**
- UUID primary keys for security and distribution
- Automatic timestamp management
- Default ordering by creation date
- Database indexes for performance

### AuditedModel

```python
class AuditedModel(TimeStampedModel):
    """Extends TimeStampedModel with user tracking."""

    created_by = models.ForeignKey(AUTH_USER_MODEL, related_name='%(class)s_created', ...)
    updated_by = models.ForeignKey(AUTH_USER_MODEL, related_name='%(class)s_updated', ...)
```

**Usage:**
```python
# Pass request to automatically track user
model_instance.save(request=request)
```

### OrganizationScopedMixin

```python
class OrganizationScopedMixin(models.Model):
    """Mixin for organization-specific (tenant-scoped) models."""

    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='%(class)s_set'
    )

    class Meta:
        abstract = True
```

**Usage Pattern:**
```python
class Project(OrganizationScopedMixin, AuditedModel):
    name = models.CharField(max_length=255)
    # Automatically has organization field
```

### GlobalWithOrganizationMixin

```python
class GlobalWithOrganizationMixin(models.Model):
    """Mixin for models that can be global or organization-specific."""

    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        null=True,  # None = global record
        blank=True
    )

    def is_global(self):
        return self.organization is None

    def is_available_to_organization(self, organization):
        return self.organization is None or self.organization == organization
```

---

## API Patterns

### ViewSet Pattern

The backend uses Django REST Framework ViewSets for CRUD operations:

```python
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for user management operations.

    Endpoints:
    - GET /api/users/ - List users
    - POST /api/users/ - Create user
    - GET /api/users/{id}/ - Retrieve user
    - PUT /api/users/{id}/ - Update user
    - DELETE /api/users/{id}/ - Delete user
    - POST /api/users/{id}/deactivate/ - Custom action
    """
    queryset = AppUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, DynamicResourcePermission]
    resource_type = AppUser  # For dynamic permission checking

    def get_queryset(self):
        # Filter by organization from middleware
        return self.queryset.filter(
            role_assignments__organization=self.request.organization
        ).distinct()

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Custom action for user deactivation."""
        user = self.get_object()
        user.deactivate(deactivated_by=request.user)
        return Response({'status': 'deactivated'})
```

### Serializer Pattern

Serializers handle data validation and transformation:

```python
from rest_framework import serializers

class UserSerializer(serializers.ModelSerializer):
    """Serializer for AppUser model."""

    profile = ProfileSerializer(read_only=True)
    roles = serializers.SerializerMethodField()

    class Meta:
        model = AppUser
        fields = ['id', 'email', 'is_active', 'email_verified',
                  'profile', 'roles', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_roles(self, obj):
        """Get user's active roles for the current organization."""
        request = self.context.get('request')
        if request and hasattr(request, 'organization'):
            return RoleSerializer(
                obj.get_active_roles(organization=request.organization),
                many=True
            ).data
        return []

    def validate_email(self, value):
        """Custom email validation."""
        return AppUser.normalize_email_address(value)
```

### URL Routing Pattern

URLs are organized by domain for clarity:

```python
# app_users/urls/__init__.py
from django.urls import path, include

urlpatterns = [
    path('auth/', include('app_users.urls.auth')),
    path('users/', include('app_users.urls.users')),
    path('roles/', include('app_users.urls.roles')),
    path('invitations/', include('app_users.urls.invitations')),
]

# app_users/urls/users.py
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'', UserViewSet, basename='user')

urlpatterns = router.urls
```

### API Response Pattern

Consistent response format across endpoints:

```python
# Success responses
return Response(
    {"detail": "Operation completed successfully."},
    status=status.HTTP_200_OK
)

# Error responses
return Response(
    {"detail": "Validation error.", "errors": serializer.errors},
    status=status.HTTP_400_BAD_REQUEST
)

# Paginated list responses (automatic via DRF)
{
    "count": 100,
    "next": "http://api.example.com/users/?page=2",
    "previous": null,
    "results": [...]
}
```

---

## Authentication Architecture

### JWT Token Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        JWT Authentication                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. Login: POST /api/login/                                     │
│     Request:  { "email": "...", "password": "..." }             │
│     Response: { "access": "...", "refresh": "..." }             │
│                                                                  │
│  2. API Request with Token:                                     │
│     Authorization: Bearer <access_token>                        │
│                                                                  │
│  3. Token Refresh: POST /api/token/refresh/                     │
│     Request:  { "refresh": "<refresh_token>" }                  │
│     Response: { "access": "...", "refresh": "..." }             │
│                                                                  │
│  4. Token Verify: POST /api/token/verify/                       │
│     Request:  { "token": "<access_token>" }                     │
│     Response: {} (200 OK if valid)                              │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Token Configuration

```python
# app/settings.py
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(seconds=900),   # 15 minutes
    'REFRESH_TOKEN_LIFETIME': timedelta(seconds=86400), # 24 hours
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
}
```

### Security Features

| Feature | Implementation |
|---------|----------------|
| **Password Complexity** | Min 8 chars, uppercase, lowercase, digit, special char |
| **Account Lockout** | 5 failed attempts = 30 min lockout |
| **Password Expiry** | Configurable (default 90 days) |
| **Email Verification** | Required before full access |
| **Token Blacklisting** | Refresh tokens blacklisted after rotation |

---

## RBAC Architecture

### Permission Model

```
┌─────────────────────────────────────────────────────────────────┐
│                        RBAC Model                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  User ──┬── UserRoleAssignment ──┬── Role ──── Permissions      │
│         │                        │                               │
│         │                        └── Organization                │
│         │                                                        │
│         └── (Multiple assignments per user, per org)             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Role Model

```python
class Role(TimeStampedModel):
    """Role with hierarchical support."""

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    parent_role = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        related_name='child_roles',
        help_text='Child roles inherit parent permissions'
    )
    is_active = models.BooleanField(default=True)
    is_system_role = models.BooleanField(
        default=False,
        help_text="System roles cannot be modified"
    )
```

### UserRoleAssignment Model

```python
class UserRoleAssignment(TimeStampedModel):
    """Links users to roles within organizations."""

    user = models.ForeignKey(AppUser, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)

    # Time-based constraints
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    assigned_by = models.ForeignKey(AppUser, related_name='role_assignments_made', ...)
```

### Permission Checking

```python
# Check if user has a specific role
if user.has_role('ADMIN', organization=org):
    # User has admin role in this org

# Check if user has a specific permission
if user.has_permission('view_files', organization=org):
    # User can view files in this org

# Get all active roles for user in org
roles = user.get_active_roles(organization=org)

# Assign a role to user
user.assign_role(
    role='MANAGER',
    organization=org,
    assigned_by=admin_user,
    end_date=datetime(2025, 12, 31)  # Optional expiration
)
```

### DRF Permission Classes

```python
from app_users.permissions import (
    DynamicResourcePermission,  # Maps HTTP methods to permissions
    HasPermission,              # Check specific permission
    HasRole,                    # Check specific role
    IsSuperUser,               # Superuser only
)

class FileViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, DynamicResourcePermission]
    resource_type = FileAttachment

    # DynamicResourcePermission automatically maps:
    # GET -> 'view' permission
    # POST -> 'create' permission
    # PUT/PATCH -> 'edit' permission
    # DELETE -> 'delete' permission
```

### Permission Caching

Permissions are cached in Redis for performance:

```python
# app/settings.py
PERMISSION_CACHE_TIMEOUT = 300  # 5 minutes

# Cache is automatically invalidated when:
# - Role assignments change
# - User is deactivated
# - Permissions are updated
```

---

## Multi-Tenancy Architecture

### Tenant Resolution

Tenants (Organizations) are resolved via the `Organization-ID` header:

```
┌─────────────────────────────────────────────────────────────────┐
│                    Tenant Resolution Flow                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. Request arrives with Organization-ID header                 │
│                                                                  │
│  2. OrganizationMiddleware:                                     │
│     a. Authenticate user via JWT                                │
│     b. Validate Organization-ID exists and is active            │
│     c. Verify user has access to organization                   │
│     d. Attach organization to request.organization              │
│                                                                  │
│  3. Views access: request.organization                          │
│                                                                  │
│  4. QuerySets filter: .filter(organization=request.organization)│
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### OrganizationMiddleware

```python
class OrganizationMiddleware:
    """Tenant resolution middleware."""

    def __call__(self, request):
        # Skip for routes that don't require org
        if not self._requires_organization(request.path):
            return self.get_response(request)

        # Authenticate user
        user = self._authenticate_jwt(request)

        # Get organization from header or default
        org_id = request.headers.get('Organization-ID')
        if not org_id:
            # Auto-select if user has exactly one org
            user_orgs = user.get_organizations()
            if user_orgs.count() == 1:
                org_id = str(user_orgs.first().id)
            else:
                return error_response("Organization-ID required", 400)

        # Validate access
        organization = self._get_cached_organization(org_id)
        if not self._check_user_access(user, organization):
            return error_response("Access denied", 403)

        # Attach to request
        request.organization = organization
        return self.get_response(request)
```

### Routes Requiring Organization

```python
ROUTES_REQUIRING_ORGANIZATION_ID = [
    '/api/files/',
    '/api/invitations/',
    '/api/users/',
    '/api/roles/',
    '/api/notifications/',
]
```

### Data Isolation Pattern

```python
class OrganizationScopedViewSet(viewsets.ModelViewSet):
    """Base ViewSet ensuring tenant isolation."""

    def get_queryset(self):
        """Filter by request organization."""
        return super().get_queryset().filter(
            organization=self.request.organization
        )

    def perform_create(self, serializer):
        """Auto-assign organization on creation."""
        serializer.save(
            organization=self.request.organization,
            created_by=self.request.user
        )
```

---

## Middleware Stack

The middleware stack is processed in order for each request:

```python
MIDDLEWARE = [
    # Security
    'django.middleware.security.SecurityMiddleware',

    # Session handling
    'django.contrib.sessions.middleware.SessionMiddleware',

    # Request/Response processing
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',

    # Authentication
    'django.contrib.auth.middleware.AuthenticationMiddleware',

    # Messages
    'django.contrib.messages.middleware.MessageMiddleware',

    # Security headers
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

    # Audit logging (django-auditlog)
    'auditlog.middleware.AuditlogMiddleware',

    # Custom: Security event logging
    'core.middleware.security_logging.SecurityLoggingMiddleware',

    # Custom: Tenant resolution
    'core.middleware.organization.OrganizationMiddleware',
]
```

### SecurityLoggingMiddleware

Logs security-relevant events:

```python
# Configurable in settings
SECURITY_LOG_EXCLUDED_PATHS = ['/api/health/', '/api/metrics/']
SECURITY_LOG_SENSITIVE_PATHS = ['/api/auth/login/', '/api/auth/password/']
SECURITY_LOG_STATUS_CODES = True
SECURITY_LOG_RESPONSE_TIME = True
```

---

## Background Tasks

### Celery Configuration

```python
# app/celery.py
from celery import Celery

app = Celery('starter-backend-django')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()  # Auto-discover tasks in all apps

# app/settings.py
CELERY_BROKER_URL = f"redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/0"
CELERY_RESULT_BACKEND = 'django-db'
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 minutes max
CELERY_WORKER_CONCURRENCY = 4
```

### Task Definition Pattern

```python
# mails/tasks.py
from celery import shared_task
from mails.services import SimpleEmailService

@shared_task(bind=True, max_retries=3)
def send_email_async(self, recipient_email, template_name, context):
    """Send email asynchronously with retry logic."""
    try:
        service = SimpleEmailService()
        service.send_email(recipient_email, template_name, context)
    except Exception as exc:
        self.retry(exc=exc, countdown=60)  # Retry after 1 minute

# Usage
send_email_async.delay(
    recipient_email='user@example.com',
    template_name='welcome',
    context={'name': 'John'}
)
```

### Scheduled Tasks (Celery Beat)

```python
# app/settings.py
CELERY_BEAT_SCHEDULE = {
    'cleanup-expired-tokens': {
        'task': 'app_users.tasks.cleanup_expired_tokens',
        'schedule': crontab(hour=0, minute=0),  # Daily at midnight
    },
}
```

---

## API Documentation

### OpenAPI Schema Generation

The API is documented using drf-spectacular:

```python
# app/settings.py
SPECTACULAR_SETTINGS = {
    'TITLE': 'Monorepo Django Nuxt API',
    'DESCRIPTION': 'API documentation for the Django backend service',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
}
```

### Documentation Endpoints

| Endpoint | Description |
|----------|-------------|
| `/api/schema/` | Raw OpenAPI schema (JSON/YAML) |
| `/api/docs/` | Swagger UI interactive documentation |
| `/api/redoc/` | ReDoc documentation |

### Documenting Views

```python
from drf_spectacular.utils import extend_schema, OpenApiParameter

class UserViewSet(viewsets.ModelViewSet):

    @extend_schema(
        summary="List all users",
        description="Returns paginated list of users in the organization",
        parameters=[
            OpenApiParameter(
                name='is_active',
                type=bool,
                description='Filter by active status'
            ),
        ],
        responses={
            200: UserSerializer(many=True),
            401: 'Unauthorized',
        }
    )
    def list(self, request):
        ...
```

---

## Configuration

### Key Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DEBUG` | Enable debug mode | `True` |
| `ENVIRONMENT` | Environment name | `local` |
| `ALLOWED_HOSTS` | Allowed host names | `127.0.0.1,localhost` |
| `POSTGRESQL_*` | Database connection | - |
| `REDIS_*` | Redis connection | - |
| `TOKEN_ACCESS_LIFETIME_SECONDS` | JWT access token TTL | `900` (15 min) |
| `TOKEN_REFRESH_LIFETIME_SECONDS` | JWT refresh token TTL | `86400` (24 hr) |
| `PASSWORD_EXPIRY_DAYS` | Password expiration | `90` |
| `MAX_LOGIN_ATTEMPTS` | Before lockout | `5` |
| `ACCOUNT_LOCKOUT_MINUTES` | Lockout duration | `30` |
| `PERMISSION_CACHE_TIMEOUT` | Permission cache TTL | `300` (5 min) |

### Production Security

```python
# Automatically enabled when ENVIRONMENT == 'production'
DEBUG = False
SECRET_KEY = config('SECRET_KEY')  # Must be set
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
```

---

## Related Documentation

### Architecture
- [System Architecture Overview](./overview.md) - High-level system design
- [Frontend Architecture](./frontend.md) - Nuxt layers and state management

### Features
- [Authentication](../features/authentication.md) - JWT auth system details
- [Role-Based Access Control](../features/rbac.md) - Permission system
- [Multi-Tenancy](../features/multi-tenancy.md) - Organization isolation
- [File Attachments](../features/file-attachments.md) - File upload system
- [Email System](../features/email-system.md) - Transactional emails
- [Notifications](../features/notifications.md) - In-app notifications
- [Audit Logging](../features/audit-logging.md) - Change tracking
- [Background Jobs](../features/background-jobs.md) - Celery tasks

### Cookbooks
- [Add New API Endpoint](../cookbooks/add-new-api-endpoint.md) - Tutorial
- [Add New Model](../cookbooks/add-new-model.md) - Tutorial

### Backend-Specific Documentation
- [Backend README](../../apps/backend/README.md) - Quick start
- [API Documentation](../../apps/backend/docs/api/README.md) - API overview
