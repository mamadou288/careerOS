# Audit Logging

This document covers the audit logging system implemented using django-auditlog, providing automatic tracking of model changes with user attribution for compliance requirements and production debugging.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Registered Models](#registered-models)
- [API Endpoints](#api-endpoints)
- [Admin Interface](#admin-interface)
- [Configuration](#configuration)
- [Retention Policy](#retention-policy)
- [Frontend Integration](#frontend-integration)
- [Best Practices](#best-practices)
- [Limitations](#limitations)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The audit logging system automatically tracks all model changes with comprehensive user attribution (who, what, when). Key features include:

- **Automatic change tracking** - All registered model creates, updates, and deletes are logged
- **User attribution** - Every change is associated with the authenticated user who made it
- **Field-level changes** - Before and after values for each modified field
- **Compliance ready** - Meets SOC2, HIPAA, and PCI-DSS audit requirements
- **REST API access** - Query audit logs programmatically
- **Admin interface** - Browse and search audit logs in Django admin

The system is built on [django-auditlog](https://django-auditlog.readthedocs.io/) with custom extensions for enterprise requirements.

---

## Architecture

### System Components

```
+---------------------------------------------------------------------+
|                        Django Application                           |
+---------------------------------------------------------------------+
|                                                                     |
|  +---------------+    +---------------+    +-----------------+      |
|  |   Registered  |    |   AuditLog    |    |   LogEntry      |      |
|  |     Models    |--->|   Middleware  |--->|     Model       |      |
|  | (AppUser,etc) |    | (User Context)|    | (auditlog_log-  |      |
|  +---------------+    +---------------+    |     entry)      |      |
|                                            +--------+--------+      |
|                                                     |               |
|  +---------------+    +---------------+             |               |
|  |   REST API    |<---|   Admin       |<------------+               |
|  | /api/audit-   |    |   Interface   |                             |
|  |     logs/     |    +---------------+                             |
|  +---------------+                                                  |
|                                                                     |
+---------------------------------------------------------------------+
                                    |
                                    v
                        +---------------------+
                        |     PostgreSQL      |
                        |  auditlog_logentry  |
                        |  (with indexes)     |
                        +---------------------+
```

### Data Flow

1. **Model Changes**: When a registered model is created, updated, or deleted, django-auditlog intercepts the save/delete signal

2. **User Attribution**: The `AuditlogMiddleware` captures the current authenticated user from the request context

3. **LogEntry Creation**: A `LogEntry` record is automatically created with:
   - The changed model instance reference
   - Before/after field values (for updates)
   - The authenticated user (actor)
   - Timestamp and IP address

4. **Storage**: LogEntry records are stored in the `auditlog_logentry` table with optimized indexes for querying

5. **Access**: Audit logs can be accessed via:
   - Django Admin interface (`/admin/auditlog/logentry/`)
   - REST API (`/api/audit-logs/`)
   - Direct database queries

---

## Registered Models

The following models are registered for automatic audit logging:

| Model | Location | Excluded Fields | Notes |
|-------|----------|-----------------|-------|
| `TimeStampedModel` | `core/models.py` | None (uses global settings) | Abstract base class - changes logged in concrete subclasses |
| `AppUser` | `app_users/models/app_user.py` | `password`, `password_reset_token`, `email_verification_token` | Sensitive authentication data excluded |
| `Profile` | `app_users/models/app_user.py` | None | User profile data |

### Registering New Models

To add audit logging to a new model:

```python
from auditlog.registry import auditlog

# Basic registration
@auditlog.register
class YourModel(models.Model):
    name = models.CharField(max_length=100)
    pass

# Registration with excluded fields (recommended for sensitive data)
@auditlog.register(exclude_fields=['secret_field', 'token'])
class SensitiveModel(models.Model):
    secret_field = models.CharField(max_length=255)  # NOT logged
    token = models.CharField(max_length=255)          # NOT logged
    name = models.CharField(max_length=100)           # Logged
```

### Global Field Exclusions

The following fields are globally excluded from audit tracking:

```python
AUDITLOG_EXCLUDE_TRACKING_FIELDS = (
    'created_at',
    'updated_at',
    'modified_at',
    'last_modified',
)
```

---

## API Endpoints

### List Audit Logs

Retrieve paginated list of audit log entries.

**URL**: `/api/audit-logs/`

**Method**: `GET`

**Auth required**: Yes (Admin only)

**Permissions required**: `is_staff=True` or `is_superuser=True`

**Request Headers**:

```
Authorization: Bearer <access_token>
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "count": 150,
  "next": "http://localhost:8000/api/audit-logs/?page=2",
  "previous": null,
  "results": [
    {
      "id": 42,
      "content_type": 8,
      "content_type_name": "appuser",
      "object_pk": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "object_repr": "user@example.com",
      "action": 1,
      "action_display": "Update",
      "timestamp": "2024-01-15T10:30:00Z",
      "actor": "d4c3b2a1-0987-6543-21fe-dcba09876543",
      "actor_email": "admin@example.com"
    }
  ]
}
```

### Get Audit Log Detail

Retrieve a specific audit log entry with full details.

**URL**: `/api/audit-logs/{id}/`

**Method**: `GET`

**Auth required**: Yes (Admin only)

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "id": 42,
  "content_type": 8,
  "content_type_name": "appuser",
  "object_pk": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "object_repr": "user@example.com",
  "action": 1,
  "action_display": "Update",
  "changes": "{\"first_name\": [\"John\", \"Jonathan\"], \"email_verified\": [false, true]}",
  "timestamp": "2024-01-15T10:30:00Z",
  "actor": "d4c3b2a1-0987-6543-21fe-dcba09876543",
  "actor_email": "admin@example.com",
  "remote_addr": "192.168.1.100",
  "additional_data": null,
  "changes_dict": {
    "first_name": ["John", "Jonathan"],
    "email_verified": [false, true]
  }
}
```

### Action Types

| Value | Name | Description |
|-------|------|-------------|
| 0 | Create | New object created |
| 1 | Update | Existing object modified |
| 2 | Delete | Object deleted |
| 3 | Access | Object accessed (if access logging enabled) |

### Filtering Options

```bash
# Filter by content type (model)
GET /api/audit-logs/?content_type=8

# Filter by action type (1 = Update)
GET /api/audit-logs/?action=1

# Filter by actor (user ID)
GET /api/audit-logs/?actor=d4c3b2a1-0987-6543-21fe-dcba09876543

# Filter for system operations (no user)
GET /api/audit-logs/?actor__isnull=true

# Filter by timestamp range
GET /api/audit-logs/?timestamp__gte=2024-01-01T00:00:00Z&timestamp__lte=2024-01-31T23:59:59Z

# Filter by specific date
GET /api/audit-logs/?timestamp__date=2024-01-15

# Search by object representation
GET /api/audit-logs/?search=user@example.com

# Custom ordering (oldest first)
GET /api/audit-logs/?ordering=timestamp

# Combine multiple filters
GET /api/audit-logs/?action=1&content_type=8&ordering=-timestamp
```

---

## Admin Interface

Access audit logs through the Django admin interface:

```
http://localhost:8000/admin/auditlog/logentry/
```

### Features

- **List View**: Displays timestamp, object representation, actor, action type
- **Search**: Search by object representation, changes, actor name/email
- **Filters**: Filter by action type, resource type, CID
- **Date Hierarchy**: Navigate by timestamp
- **Detail View**: Full change history with before/after values

The admin interface uses django-unfold theme for consistent styling.

---

## Configuration

### Environment Variables

The audit logging system uses the default Django and auditlog settings. No specific environment variables are required.

### Django Settings

```python
# apps/backend/app/settings.py

# INSTALLED_APPS
INSTALLED_APPS = [
    # ...
    'auditlog',
    # ...
]

# MIDDLEWARE (order matters - must be after AuthenticationMiddleware)
MIDDLEWARE = [
    # ...
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    # ...
    'auditlog.middleware.AuditlogMiddleware',  # Must be after AuthenticationMiddleware
    # ...
]

# Audit Log Settings
AUDITLOG_EXCLUDE_TRACKING_FIELDS = (
    'created_at',
    'updated_at',
    'modified_at',
    'last_modified',
)
AUDITLOG_INCLUDE_ALL_MODELS = False  # Opt-in only (explicit registration required)
AUDITLOG_DISABLE_ON_RAW_SAVE = True  # Skip during fixtures/migrations
```

### Database Indexes

Custom performance indexes are automatically created:

| Index Name | Columns | Purpose |
|------------|---------|---------|
| `idx_auditlog_timestamp` | `timestamp DESC` | Chronological queries (newest first) |
| `idx_auditlog_content_type_object` | `content_type_id, object_pk` | Model type + object filtering |
| `idx_auditlog_actor` | `actor_id` | User-attributed changes |
| `idx_auditlog_actor_timestamp` | `actor_id, timestamp DESC` | "Show me what user X did" queries |
| `idx_auditlog_action` | `action` | Action type filtering |

---

## Retention Policy

### Cleanup Command

The `cleanup_audit_logs` management command implements configurable log retention:

```bash
# Delete logs older than 365 days (default)
python manage.py cleanup_audit_logs

# Delete logs older than 90 days
python manage.py cleanup_audit_logs --days=90

# Dry run - preview what would be deleted
python manage.py cleanup_audit_logs --days=365 --dry-run

# Docker usage
docker-compose exec backend python manage.py cleanup_audit_logs --days=365
```

### Scheduled Cleanup

For automated cleanup, schedule the command to run periodically:

**Crontab Example** (weekly cleanup):

```cron
0 2 * * 0 cd /path/to/app && python manage.py cleanup_audit_logs --days=365
```

**Celery Beat Example**:

```python
CELERY_BEAT_SCHEDULE = {
    'cleanup-audit-logs-weekly': {
        'task': 'core.tasks.cleanup_audit_logs',
        'schedule': crontab(hour=2, minute=0, day_of_week=0),  # Every Sunday at 2 AM
        'kwargs': {'days': 365},
    },
}
```

### Compliance Recommendations

| Compliance Standard | Minimum Retention | Recommended Setting |
|---------------------|-------------------|---------------------|
| SOC 2 | 1 year | `--days=365` |
| HIPAA | 6 years | `--days=2190` |
| GDPR | Varies (data minimization) | `--days=90` to `--days=365` |
| PCI-DSS | 1 year | `--days=365` |

---

## Frontend Integration

### Viewing Audit Logs (Admin)

Audit logs are accessible to admin users through the API:

```typescript
// Fetch audit logs (admin only)
const fetchAuditLogs = async () => {
  const authStore = useAuthStore();

  const response = await fetch('/api/audit-logs/', {
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
      'Content-Type': 'application/json',
    },
  });

  if (!response.ok) {
    throw new Error('Failed to fetch audit logs');
  }

  return response.json();
};

// Filter by specific user
const fetchUserAuditLogs = async (userId: string) => {
  const authStore = useAuthStore();

  const response = await fetch(`/api/audit-logs/?actor=${userId}`, {
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
    },
  });

  return response.json();
};
```

### Displaying Changes

```typescript
// Parse and display changes from audit log entry
interface AuditLogEntry {
  id: number;
  action_display: string;
  object_repr: string;
  changes_dict: Record<string, [any, any]>;
  timestamp: string;
  actor_email: string;
}

const formatChanges = (entry: AuditLogEntry) => {
  const changes = [];
  for (const [field, [oldValue, newValue]] of Object.entries(entry.changes_dict)) {
    changes.push({
      field,
      from: oldValue,
      to: newValue,
    });
  }
  return changes;
};
```

---

## Best Practices

### Model Registration

1. **Register sensitive models** - Always register models that handle user data, financial information, or compliance-relevant data
2. **Exclude sensitive fields** - Use `exclude_fields` for passwords, tokens, and API keys
3. **Keep registrations consistent** - Document which models are registered and why

### Performance

1. **Use specific queries** - Filter by timestamp, actor, or content type to reduce result sets
2. **Pagination** - Always use pagination for large result sets
3. **Index optimization** - Custom indexes are provided for common query patterns

### Compliance

1. **Retention policies** - Set appropriate retention periods based on compliance requirements
2. **Regular cleanup** - Schedule automated cleanup to manage storage
3. **Access control** - Restrict audit log access to admin users only

### Background Tasks

For operations without HTTP request context (Celery tasks, management commands), manually set the actor:

```python
from auditlog.context import set_actor

@celery_app.task
def process_user_data(user_id, admin_id):
    from app_users.models import AppUser

    admin = AppUser.objects.get(id=admin_id)

    with set_actor(admin):
        # All model changes here will have actor=admin
        user = AppUser.objects.get(id=user_id)
        user.some_field = 'new_value'
        user.save()  # This change will be attributed to admin
```

---

## Limitations

### Bulk Operations NOT Logged

**CRITICAL**: The following operations bypass audit logging entirely:

| Operation | Logged? | Alternative |
|-----------|---------|-------------|
| `Model.objects.create()` | Yes | - |
| `instance.save()` | Yes | - |
| `instance.delete()` | Yes | - |
| `QuerySet.update()` | **NO** | Use loop with individual saves |
| `QuerySet.delete()` | **NO** | Use loop with individual deletes |
| `Model.objects.bulk_create()` | **NO** | Use loop with individual creates |
| `Model.objects.bulk_update()` | **NO** | Use loop with individual saves |
| Raw SQL queries | **NO** | Use ORM methods |

**Example: Handling Bulk Operations**

```python
# BAD - Changes NOT logged
AppUser.objects.filter(is_active=True).update(email_verified=True)

# GOOD - Each change logged individually
for user in AppUser.objects.filter(is_active=True):
    user.email_verified = True
    user.save()

# GOOD - With actor context for user attribution
from auditlog.context import set_actor

with set_actor(admin_user):
    for user in AppUser.objects.filter(is_active=True):
        user.email_verified = True
        user.save()
```

### Other Limitations

1. **Abstract Base Classes** - `TimeStampedModel` is registered but being abstract, logs appear on concrete subclasses
2. **Unauthenticated Operations** - System operations (migrations, management commands) will have `actor=NULL`
3. **Sensitive Data** - Password and token fields are explicitly excluded but ensure all sensitive fields are configured
4. **Large Changes** - Very large text/JSON field changes may impact log size
5. **Real-time Sync** - No real-time streaming - logs are queried on-demand

---

## Troubleshooting

### Common Issues

**LogEntry records not created:**
- Verify model is registered with `@auditlog.register` decorator
- Confirm `'auditlog'` is in `INSTALLED_APPS`
- Ensure migrations have been applied (`python manage.py migrate auditlog`)
- Check if you're using bulk operations (see Limitations section)

**Actor is NULL for all entries:**
- Verify `'auditlog.middleware.AuditlogMiddleware'` is in `MIDDLEWARE`
- Middleware must be placed AFTER `AuthenticationMiddleware`
- For background tasks, use `set_actor()` context manager

**API returns 403 Forbidden:**
- Only admin users (`is_staff=True` or `is_superuser=True`) can access audit logs
- Ensure the user has admin privileges

**Performance degradation:**
- Verify custom indexes have been applied (`python manage.py migrate core`)
- Confirm `AUDITLOG_EXCLUDE_TRACKING_FIELDS` includes timestamp fields
- Consider running retention cleanup if table is large

### Useful Queries

```python
from auditlog.models import LogEntry
from django.utils import timezone
from datetime import timedelta

# Get all changes for a specific object
LogEntry.objects.filter(
    content_type__model='appuser',
    object_pk='user-uuid-here'
).order_by('-timestamp')

# Get all changes by a specific user
LogEntry.objects.filter(
    actor_id='user-uuid-here'
).order_by('-timestamp')

# Get all deletions in the last 24 hours
LogEntry.objects.filter(
    action=LogEntry.Action.DELETE,
    timestamp__gte=timezone.now() - timedelta(hours=24)
)

# Count changes by model type
from django.db.models import Count

LogEntry.objects.values('content_type__model').annotate(
    count=Count('id')
).order_by('-count')
```

### Debug Tips

```python
# Check if model is registered
from auditlog.registry import auditlog
from app_users.models import AppUser

print(f"AppUser registered: {AppUser in auditlog.get_models()}")

# List all registered models
for model in auditlog.get_models():
    print(f"- {model.__name__}")
```

---

## Related Documentation

- [User Management](./user-management.md) - User accounts and profiles
- [Authentication](./authentication.md) - JWT authentication system
- [Role-Based Access Control](./rbac.md) - Permissions and roles
- [Multi-Tenancy](./multi-tenancy.md) - Organization-scoped audit logs
- [Backend Audit Logging Reference](../../apps/backend/docs/AUDIT_LOGGING.md) - Detailed backend implementation
