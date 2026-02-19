# Multi-Tenancy

This document covers the multi-tenant architecture, including organizations, tenant isolation, data separation, and security considerations.

## Table of Contents

- [Overview](#overview)
- [Core Concepts](#core-concepts)
- [Architecture](#architecture)
- [Organization Model](#organization-model)
- [Tenant Resolution](#tenant-resolution)
- [User-Organization Access](#user-organization-access)
- [Data Isolation](#data-isolation)
- [API Integration](#api-integration)
- [Configuration](#configuration)
- [Frontend Integration](#frontend-integration)
- [Security Considerations](#security-considerations)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The multi-tenancy system provides complete data isolation between organizations (tenants). Key features include:

- **Organization-based tenancy** - Each organization is a separate tenant with isolated data
- **Middleware-based resolution** - Automatic tenant context from request headers
- **Role-based access** - Users access organizations through role assignments
- **Query-level isolation** - All data queries are scoped to the current organization
- **Caching for performance** - Organization and access checks are cached

The system is designed for SaaS applications where multiple organizations share the same application instance while maintaining complete data separation.

---

## Core Concepts

### Organizations (Tenants)

Organizations are the primary tenant boundary in the system. Each organization:

- Has unique name and code identifiers
- Contains its own set of data (files, users' role assignments, etc.)
- Can have multiple users with different roles
- Has its own language preferences for communications

### Tenant Isolation

Tenant isolation ensures that:

- Users can only access data within their assigned organizations
- API requests require explicit organization context
- Database queries are automatically filtered by organization
- Cross-tenant data access is prevented at the application level

### Role Assignments

Users access organizations through role assignments:

- A user can belong to multiple organizations
- Each organization has its own set of role assignments for the user
- Role assignments determine both access and permissions within an organization
- Assignments can be time-bound with start and end dates

---

## Architecture

### Multi-Tenant Data Model

```
┌─────────────────────────────────────────────────────────────────┐
│                         Application                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐        │
│  │Organization A│   │Organization B│   │Organization C│        │
│  │              │   │              │   │              │        │
│  │ ┌──────────┐ │   │ ┌──────────┐ │   │ ┌──────────┐ │        │
│  │ │  Users   │ │   │ │  Users   │ │   │ │  Users   │ │        │
│  │ │(via roles│ │   │ │(via roles│ │   │ │(via roles│ │        │
│  │ └──────────┘ │   │ └──────────┘ │   │ └──────────┘ │        │
│  │              │   │              │   │              │        │
│  │ ┌──────────┐ │   │ ┌──────────┐ │   │ ┌──────────┐ │        │
│  │ │  Files   │ │   │ │  Files   │ │   │ │  Files   │ │        │
│  │ └──────────┘ │   │ └──────────┘ │   │ └──────────┘ │        │
│  │              │   │              │   │              │        │
│  │ ┌──────────┐ │   │ ┌──────────┐ │   │ ┌──────────┐ │        │
│  │ │Invitations│   │ │Invitations│   │ │Invitations│ │        │
│  │ └──────────┘ │   │ └──────────┘ │   │ └──────────┘ │        │
│  └──────────────┘   └──────────────┘   └──────────────┘        │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │               Shared Resources (Roles, Permissions)         │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Request Flow

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│   Frontend   │       │   Backend    │       │   Database   │
└──────┬───────┘       └──────┬───────┘       └──────┬───────┘
       │                      │                      │
       │  API Request with    │                      │
       │  Organization-ID     │                      │
       │  header              │                      │
       │─────────────────────>│                      │
       │                      │                      │
       │                      │ OrganizationMiddleware
       │                      │ - Validate JWT       │
       │                      │ - Extract Org ID     │
       │                      │ - Check user access  │
       │                      │─────────────────────>│
       │                      │                      │
       │                      │ Query with org filter│
       │                      │─────────────────────>│
       │                      │                      │
       │                      │ Org-scoped results   │
       │                      │<─────────────────────│
       │                      │                      │
       │  Response (org data) │                      │
       │<─────────────────────│                      │
       │                      │                      │
```

---

## Organization Model

The `Organization` model (`apps/backend/organizations/models/organization.py`) serves as the tenant entity.

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key (auto-generated) |
| `name` | CharField | Unique organization name |
| `code` | CharField | Unique short code (e.g., "ACME", "HOSP1") |
| `is_active` | Boolean | Whether the organization is active |
| `language` | CharField | Preferred language for communications |
| `created_at` | DateTime | Creation timestamp |
| `updated_at` | DateTime | Last modification timestamp |

### Example Organization Object

```json
{
  "id": "990e8400-e29b-41d4-a716-446655440004",
  "name": "Acme Corporation",
  "code": "ACME",
  "is_active": true,
  "language": "EN",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-06-15T12:30:00Z"
}
```

### Organization Codes

Organization codes are uppercase identifiers used for:

- Quick reference in logs and reports
- URL-friendly identifiers
- Integration with external systems

```python
# Codes are automatically normalized
org = Organization(name="Test Org", code="test-org")
org.save()
print(org.code)  # "TEST-ORG" (uppercase, stripped)
```

### Language Support

Organizations can specify their preferred language for email communications:

| Code | Language |
|------|----------|
| `EN` | English |
| `FR` | French |

Additional languages can be configured in settings via `SUPPORTED_LANGUAGES`.

---

## Tenant Resolution

The `OrganizationMiddleware` (`apps/backend/core/middleware/organization.py`) handles tenant resolution for each request.

### How It Works

1. **Request Interception** - Middleware intercepts requests to protected routes
2. **JWT Validation** - Validates the authentication token
3. **Organization Extraction** - Gets Organization-ID from request header
4. **Access Verification** - Checks if user has access to the organization
5. **Context Setting** - Attaches organization to request object

### Protected Routes

Routes requiring organization context:

```python
ROUTES_REQUIRING_ORGANIZATION_ID = [
    '/api/files/',
    '/api/invitations/',
    '/api/users/',
    '/api/roles/',
    '/api/notifications/',
]
```

### Middleware Features

| Feature | Description |
|---------|-------------|
| **JWT Authentication** | Validates access tokens automatically |
| **Organization Caching** | Organizations are cached for 5 minutes |
| **Access Caching** | User access checks are cached for 5 minutes |
| **Rate Limiting** | Configurable request rate limits |
| **Account Lockout** | Blocks requests from locked accounts |
| **Smart Defaults** | Auto-selects organization if user has only one |
| **Last Active Tracking** | Updates user's last active timestamp |

### Request Object

After middleware processing, the request object includes:

```python
# In your view
def my_view(request):
    organization = request.organization  # Current organization context
    user = request.user  # Authenticated user
```

---

## User-Organization Access

Users access organizations through role assignments.

### UserRoleAssignment Model

The `UserRoleAssignment` model links users to roles within organizations:

| Field | Type | Description |
|-------|------|-------------|
| `user` | ForeignKey | The user receiving the role |
| `role` | ForeignKey | The assigned role |
| `organization` | ForeignKey | The organization context |
| `is_active` | Boolean | Whether the assignment is active |
| `start_date` | DateTime | When the assignment becomes active |
| `end_date` | DateTime | When the assignment expires (optional) |
| `assigned_by` | ForeignKey | User who created the assignment |

### Assignment Rules

1. **Unique per combination** - Only one assignment per user/role/organization
2. **Date validation** - End date must be after start date
3. **Active status** - Only active assignments grant access
4. **Time-bound** - Assignments can have start and end dates
5. **Cache invalidation** - Changing assignments clears access cache

### Example: Assigning User to Organization

```python
from app_users.models import UserRoleAssignment, Role
from organizations.models import Organization
from django.utils import timezone

# Get role and organization
role = Role.objects.get(code='MEMBER')
organization = Organization.objects.get(code='ACME')

# Create assignment
assignment = UserRoleAssignment.objects.create(
    user=user,
    role=role,
    organization=organization,
    is_active=True,
    start_date=timezone.now(),
    assigned_by=admin_user,
)
```

### Checking Organization Access

```python
# Check if user has access to organization
def check_access(user, organization):
    from app_users.models import UserRoleAssignment
    from django.utils import timezone

    return UserRoleAssignment.objects.filter(
        user=user,
        organization=organization,
        is_active=True,
        start_date__lte=timezone.now()
    ).exclude(
        end_date__isnull=False,
        end_date__lte=timezone.now()
    ).exists()
```

### Getting User's Organizations

```python
# Get all organizations a user has access to
organizations = user.get_organizations()

for org in organizations:
    print(f"Organization: {org.name} ({org.code})")
```

### Multi-Organization Users

Users can belong to multiple organizations with different roles:

```python
# User has different roles in different organizations
user.has_role('ADMIN', organization=org_a)  # True
user.has_role('ADMIN', organization=org_b)  # False
user.has_role('MEMBER', organization=org_b) # True
```

---

## Data Isolation

All organization-scoped data must be filtered by organization.

### Model Design

Organization-scoped models should include an organization foreign key:

```python
from django.db import models
from organizations.models import Organization

class FileAttachment(models.Model):
    name = models.CharField(max_length=255)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='files'
    )
    # ... other fields
```

### View-Level Filtering

Always filter querysets by organization:

```python
from rest_framework import viewsets

class FileViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        # Filter by current organization
        return FileAttachment.objects.filter(
            organization=self.request.organization
        )

    def perform_create(self, serializer):
        # Automatically set organization on create
        serializer.save(
            organization=self.request.organization,
            created_by=self.request.user
        )
```

### Cross-Tenant Prevention

The system prevents cross-tenant operations:

```python
# Attempting to access file from another organization
response = client.get(
    f'/api/files/{other_org_file.id}/',
    HTTP_X_ORGANIZATION_ID=str(my_org.id)
)
# Returns 404 Not Found - file not visible in this context
```

### Isolation Test Example

```python
def test_user_cannot_access_other_org_files(
    client_for_org_a, file_in_org_b
):
    """Files from other organizations should not be accessible."""
    response = client_for_org_a.get(
        f'/api/file-attachments/{file_in_org_b.id}/'
    )
    assert response.status_code == 404
```

---

## API Integration

### Required Headers

All organization-scoped API requests require:

```http
GET /api/files/ HTTP/1.1
Authorization: Bearer <access_token>
Organization-ID: <organization-uuid>
```

### Alternative Header Names

The middleware also accepts:

- `Organization-ID` (primary)
- `X-Organization-ID` (alternative)

### Smart Default Behavior

If a user has access to only one organization, the Organization-ID header is optional:

```python
# If user has exactly one active organization, it's auto-selected
if user_orgs.count() == 1:
    organization_id = str(user_orgs.first().id)
```

### Error Responses

| Status | Message | Cause |
|--------|---------|-------|
| 400 | "Organization-ID header is required" | Missing header for multi-org user |
| 400 | "Invalid Organization-ID format" | Malformed UUID |
| 401 | "Authentication credentials were not provided" | Missing or invalid token |
| 403 | "You do not have access to this organization" | No role assignment |
| 403 | "Account is temporarily locked" | Account lockout active |
| 404 | "Organization not found or inactive" | Invalid or inactive org |
| 429 | "Rate limit exceeded" | Too many requests |

### Example: Making API Requests

```typescript
// Making an organization-scoped API request
const fetchFiles = async (organizationId: string) => {
  const response = await fetch('/api/files/', {
    method: 'GET',
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
      'Organization-ID': organizationId,
      'Content-Type': 'application/json',
    },
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  return response.json();
};
```

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DEFAULT_ORGANIZATION_LANGUAGE` | Default language for new organizations | `FR` |
| `API_RATE_LIMIT_PER_MINUTE` | Max requests per minute per IP | `100` |

### Django Settings

```python
# apps/backend/app/settings.py

# Middleware configuration
MIDDLEWARE = [
    # ... other middleware
    'core.middleware.organization.OrganizationMiddleware',
]

# Installed apps
INSTALLED_APPS = [
    # ... other apps
    'organizations',
]

# Organization Language Configuration
SUPPORTED_LANGUAGES = [
    ('EN', 'English'),
    ('FR', 'French'),
]

DEFAULT_ORGANIZATION_LANGUAGE = config(
    'DEFAULT_ORGANIZATION_LANGUAGE', default='FR'
)
```

### Cache Configuration

Organization and access checks use Django's cache framework:

```python
# Cache settings (recommended: Redis for production)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://localhost:6379/1',
    }
}
```

Cache timeouts:

- Organization objects: 5 minutes
- User access checks: 5 minutes

---

## Frontend Integration

### Organization Context Store

```typescript
// stores/organization.ts
import { defineStore } from 'pinia';

interface Organization {
  id: string;
  name: string;
  code: string;
  language: string;
}

export const useOrganizationStore = defineStore('organization', {
  state: () => ({
    current: null as Organization | null,
    available: [] as Organization[],
  }),

  getters: {
    hasOrganization: (state) => !!state.current,
    organizationId: (state) => state.current?.id,
  },

  actions: {
    setCurrentOrganization(org: Organization) {
      this.current = org;
    },

    async fetchAvailableOrganizations() {
      const response = await fetch('/api/profile/', {
        headers: {
          'Authorization': `Bearer ${authStore.access}`,
        },
      });
      const profile = await response.json();
      this.available = profile.organizations;

      // Auto-select if only one
      if (this.available.length === 1) {
        this.current = this.available[0];
      }
    },

    clearOrganization() {
      this.current = null;
      this.available = [];
    },
  },

  persist: true,
});
```

### API Client with Organization Context

```typescript
// composables/useApi.ts
export const useApi = () => {
  const authStore = useAuthStore();
  const orgStore = useOrganizationStore();

  const request = async (url: string, options: RequestInit = {}) => {
    const headers = {
      'Authorization': `Bearer ${authStore.access}`,
      'Content-Type': 'application/json',
      ...(orgStore.organizationId && {
        'Organization-ID': orgStore.organizationId,
      }),
      ...options.headers,
    };

    const response = await fetch(url, {
      ...options,
      headers,
    });

    if (response.status === 401) {
      // Handle token refresh
      const refreshed = await authStore.refreshAccessToken();
      if (refreshed) {
        return request(url, options);
      }
    }

    return response;
  };

  return { request };
};
```

### Organization Selector Component

```vue
<template>
  <div class="organization-selector">
    <select
      v-model="selectedOrg"
      @change="onOrganizationChange"
      :disabled="available.length <= 1"
    >
      <option
        v-for="org in available"
        :key="org.id"
        :value="org.id"
      >
        {{ org.name }} ({{ org.code }})
      </option>
    </select>
  </div>
</template>

<script setup lang="ts">
const orgStore = useOrganizationStore();
const { available, current } = storeToRefs(orgStore);

const selectedOrg = ref(current.value?.id);

const onOrganizationChange = () => {
  const org = available.value.find(o => o.id === selectedOrg.value);
  if (org) {
    orgStore.setCurrentOrganization(org);
    // Reload page or refetch data
    window.location.reload();
  }
};
</script>
```

### Route Guards

```typescript
// middleware/organization.ts
export default defineNuxtRouteMiddleware((to, from) => {
  const orgStore = useOrganizationStore();
  const authStore = useAuthStore();

  // Skip for unauthenticated users
  if (!authStore.isAuthenticated) {
    return;
  }

  // Check if route requires organization
  const requiresOrg = to.meta.requiresOrganization !== false;

  if (requiresOrg && !orgStore.hasOrganization) {
    // Redirect to organization selection
    return navigateTo('/select-organization');
  }
});
```

---

## Security Considerations

### Data Isolation

1. **Query-level filtering** - All queries must include organization filter
2. **View-level enforcement** - Views must use `request.organization`
3. **Serializer validation** - Validate organization context on writes
4. **Foreign key constraints** - Ensure related objects belong to same org

### Access Control

1. **Role-based access** - Users must have active role assignment
2. **Time-bound assignments** - Enforce start and end dates
3. **Active checks** - Verify organization and assignment are active
4. **Superuser handling** - Superusers still require organization context

### Attack Prevention

The system protects against:

- **SQL injection** - Invalid organization IDs are safely rejected
- **IDOR attacks** - Resources are filtered by organization
- **Cross-tenant access** - All queries are organization-scoped
- **Brute force** - Rate limiting and account lockout

### Audit Trail

All organization access is logged:

```python
# Security logger captures access events
logger = logging.getLogger('security')
logger.info(f"User {user.email} accessed organization {org.code}")
```

---

## Best Practices

### Model Design

1. **Always include organization FK** - All tenant-scoped models need organization reference
2. **Use CASCADE delete** - When organization is deleted, related data is removed
3. **Add database indexes** - Index organization foreign keys for performance
4. **Consider soft deletes** - Use `is_active` flags instead of hard deletes

### View Implementation

1. **Filter in get_queryset()** - Always scope queries to organization
2. **Set organization on create** - Use `perform_create()` to set organization
3. **Validate cross-references** - Ensure related objects belong to same org
4. **Use permission classes** - Combine with RBAC permissions

### Testing

1. **Test isolation** - Verify users cannot access other org's data
2. **Test edge cases** - Invalid org IDs, inactive orgs, expired assignments
3. **Test multi-org users** - Verify context switching works correctly
4. **Test concurrent access** - Ensure isolation under load

### Performance

1. **Use caching** - Cache organization objects and access checks
2. **Batch operations** - Use select_related and prefetch_related
3. **Index foreign keys** - Database indexes on organization_id columns
4. **Monitor cache hit rates** - Ensure caching is effective

---

## Troubleshooting

### Common Issues

**"Organization-ID header is required" error:**
- User belongs to multiple organizations
- Must provide Organization-ID header in request
- Frontend should track and send current organization

**"You do not have access to this organization" error:**
- User has no active role assignment for this organization
- Role assignment may have expired (check end_date)
- Role assignment may be inactive (is_active=False)

**"Organization not found or inactive" error:**
- Organization ID is invalid
- Organization has been deactivated (is_active=False)
- Organization UUID format is incorrect

**Data appears missing:**
- Data may exist in a different organization
- Check if correct Organization-ID is being sent
- Verify user has access to the expected organization

**Cache issues:**
- Clear cache after role assignment changes
- Wait for cache timeout (5 minutes) or clear manually
- Verify Redis is running if using Redis cache

### Debug Commands

```python
# Check user's organization access
from app_users.models import AppUser
from organizations.models import Organization

user = AppUser.objects.get(email="user@example.com")
organizations = user.get_organizations()
print(f"User has access to: {list(organizations.values_list('code', flat=True))}")

# Check role assignments
from app_users.models import UserRoleAssignment

assignments = UserRoleAssignment.objects.filter(
    user=user,
    is_active=True
)
for a in assignments:
    print(f"Org: {a.organization.code}, Role: {a.role.name}, Current: {a.is_current()}")
```

### Clear Access Cache

```python
from django.core.cache import cache

# Clear specific user's access cache
cache.delete(f'organization_access:{user.id}:{organization.id}')

# Clear all user role caches
cache.delete(f'user_roles_{user.id}')

# Clear organization cache
cache.delete(f'organization:{organization.id}')
```

### Verify Organization Configuration

```python
from organizations.models import Organization

# List all organizations
for org in Organization.objects.all():
    print(f"{org.code}: {org.name} (active={org.is_active})")

# Check specific organization
org = Organization.objects.get(code='ACME')
print(f"ID: {org.id}")
print(f"Active: {org.is_active}")
print(f"Language: {org.language}")
print(f"User count: {org.user_role_assignments.filter(is_active=True).count()}")
```

---

## Related Documentation

- [User Management](./user-management.md) - User accounts and profiles
- [Authentication](./authentication.md) - JWT authentication system
- [Role-Based Access Control](./rbac.md) - Permissions and roles
- [File Attachments](./file-attachments.md) - Organization-scoped file handling
- [Audit Logging](./audit-logging.md) - Organization-scoped audit trails
- [API Documentation](./api-documentation.md) - Tenant-aware API endpoints
- [Organization Tests](../../apps/backend/organizations/tests/test_isolation.py) - Isolation test examples
