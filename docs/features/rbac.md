# Role-Based Access Control (RBAC)

This document covers the Role-Based Access Control system, including roles, permissions, role assignments, and multi-tenant organization context.

## Table of Contents

- [Overview](#overview)
- [Core Concepts](#core-concepts)
- [Architecture](#architecture)
- [Permission Types](#permission-types)
- [Role Hierarchy](#role-hierarchy)
- [Multi-Tenant Context](#multi-tenant-context)
- [API Endpoints](#api-endpoints)
- [Backend Usage](#backend-usage)
- [Frontend Integration](#frontend-integration)
- [Configuration](#configuration)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The RBAC system provides fine-grained access control through a combination of roles, permissions, and organization context. Key features include:

- **Role-based authorization** - Users are assigned roles that grant specific permissions
- **Resource-level permissions** - Permissions can apply to specific resources or resource types
- **Multi-tenant support** - Role assignments are scoped to organizations
- **Role hierarchy** - Roles can inherit permissions from parent roles
- **Time-bound assignments** - Role assignments can have start and end dates
- **Permission caching** - Permissions are cached for performance

The system is designed for enterprise applications requiring organization-scoped access control with flexible permission management.

---

## Core Concepts

### Roles

Roles are collections of permissions that can be assigned to users. Each role has:

| Attribute | Description |
|-----------|-------------|
| `name` | Human-readable role name (e.g., "Administrator") |
| `code` | Unique code identifier (e.g., "ADMIN") |
| `description` | Description of the role's purpose |
| `parent_role` | Optional parent role for hierarchy |
| `is_active` | Whether the role is active |
| `is_system_role` | System roles cannot be modified or deleted |

### Permissions

Permissions define specific actions that can be performed on resources:

| Attribute | Description |
|-----------|-------------|
| `name` | Human-readable permission name (e.g., "View Users") |
| `codename` | Unique code (e.g., "view_users") |
| `permission_type` | Type: view, create, edit, delete, or manage |
| `content_type` | The Django model this permission applies to |
| `resource_id` | Optional specific resource instance |

### Role Assignments

Role assignments connect users to roles within an organization context:

| Attribute | Description |
|-----------|-------------|
| `user` | The user receiving the role |
| `role` | The role being assigned |
| `organization` | The organization context |
| `start_date` | When the assignment becomes active |
| `end_date` | When the assignment expires (optional) |
| `assigned_by` | User who created the assignment |

---

## Architecture

### Data Model

```
┌──────────────┐       ┌──────────────┐       ┌──────────────────┐
│   AppUser    │       │     Role     │       │ ResourcePermission│
│              │       │              │       │                   │
│ - email      │       │ - name       │       │ - name           │
│ - is_active  │       │ - code       │       │ - codename       │
│              │       │ - parent_role│       │ - permission_type│
└──────┬───────┘       └──────┬───────┘       │ - content_type   │
       │                      │               └────────┬──────────┘
       │                      │                        │
       │    ┌─────────────────┴─────────────┐         │
       │    │                               │         │
       ▼    ▼                               ▼         ▼
┌──────────────────────┐           ┌───────────────────────┐
│  UserRoleAssignment  │           │    RolePermission     │
│                      │           │                       │
│ - user               │           │ - role                │
│ - role               │           │ - permission          │
│ - organization       │           │ - organization        │
│ - start_date         │           │ - granted_by          │
│ - end_date           │           │ - expires_at          │
│ - is_active          │           │ - is_active           │
└──────────────────────┘           └───────────────────────┘
```

### Permission Resolution Flow

```
User Request
     │
     ▼
┌─────────────────────────────────────────┐
│ 1. Check if user is superuser           │
│    → Superusers have all permissions    │
└────────────────┬────────────────────────┘
                 │ No
                 ▼
┌─────────────────────────────────────────┐
│ 2. Get organization from request        │
│    → Set by OrganizationMiddleware      │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ 3. Get user's active role assignments   │
│    → Filter by organization             │
│    → Filter by date range               │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ 4. Include parent roles (hierarchy)     │
│    → Walk up the role tree              │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ 5. Check for matching permission        │
│    → First check 'manage' permission    │
│    → Then check specific permission     │
│    → Check resource-specific if needed  │
└────────────────┬────────────────────────┘
                 │
                 ▼
            Permission Result
```

---

## Permission Types

The system supports five permission types:

| Type | Description | Codename Example |
|------|-------------|------------------|
| **view** | Read-only access to resources | `view_users` |
| **create** | Can create new instances | `create_users` |
| **edit** | Can modify existing instances | `edit_users` |
| **delete** | Can delete instances | `delete_users` |
| **manage** | Full control (implies all other permissions) | `manage_users` |

### Permission Codename Format

Permission codenames follow the pattern: `{permission_type}_{resource_plural}`

Examples:
- `view_users` - Can view users
- `create_files` - Can create files
- `edit_organizations` - Can edit organizations
- `delete_roles` - Can delete roles
- `manage_users` - Full control over users

### HTTP Method Mapping

The `DynamicResourcePermission` class automatically maps HTTP methods to permission types:

| HTTP Method | Permission Type |
|-------------|-----------------|
| `GET` | view |
| `POST` | create |
| `PUT` | edit |
| `PATCH` | edit |
| `DELETE` | delete |

---

## Role Hierarchy

Roles can inherit permissions from parent roles through the `parent_role` relationship:

```
┌─────────────────┐
│  Super Admin    │  ← Has all organization permissions
│  (SUPER_ADMIN)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Administrator  │  ← Inherits from Super Admin
│  (ADMIN)        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    Manager      │  ← Inherits from Administrator
│  (MANAGER)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│     Staff       │  ← Inherits from Manager
│  (STAFF)        │
└─────────────────┘
```

### Hierarchy Rules

1. Child roles inherit all permissions from parent roles
2. A role cannot be its own parent (self-reference prevented)
3. Circular dependencies are detected and prevented
4. System roles cannot have their hierarchy modified

### Example: Permission Inheritance

```python
# If 'Manager' role is parent of 'Staff' role:
# - Staff users get their own permissions
# - Plus all permissions from Manager role
# - Plus all permissions from any Manager parent roles

# Check inheritance in code
user.has_permission('view_users', organization=org)  # Checks all roles in hierarchy
```

---

## Multi-Tenant Context

All RBAC operations require an organization context for proper multi-tenant isolation.

### Organization Middleware

The `OrganizationMiddleware` sets the organization context on each request:

```python
# Request object includes organization
request.organization  # The current organization context
```

### Organization-Scoped Operations

```python
# Role assignments are scoped to organizations
UserRoleAssignment.objects.create(
    user=user,
    role=admin_role,
    organization=organization,  # Required
    assigned_by=current_user,
)

# Permission checks require organization
user.has_permission('view_users', organization=organization)

# Role checks can optionally include organization
user.has_role('ADMIN', organization=organization)
```

### Cross-Organization Access

- Users can have different roles in different organizations
- Permission checks are always organization-specific
- Superusers bypass organization-specific checks

---

## API Endpoints

### List Roles

Retrieve all available roles.

**URL**: `/api/roles/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_roles`

**Query Parameters**:

- `page`: Page number (default: 1)
- `page_size`: Number of items per page (default: 10, max: 100)
- `is_active`: Filter by active status
- `name`: Filter by name (partial match)
- `is_system_role`: Filter by system role status
- `ordering`: Order by field (e.g., `name`, `-name`)

**Success Response**:

```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "880e8400-e29b-41d4-a716-446655440003",
      "name": "Administrator",
      "description": "System administrator with full access",
      "permissions": [
        {
          "id": "990e8400-e29b-41d4-a716-446655440001",
          "name": "View Users",
          "codename": "view_users",
          "description": "Can view user accounts"
        }
      ],
      "is_active": true,
      "is_system_role": true
    }
  ]
}
```

### Get Role

Retrieve a specific role by ID.

**URL**: `/api/roles/:id/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_roles`

### List Permissions

Retrieve all available permissions.

**URL**: `/api/resource-permissions/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_roles`

### Check Permission

Check if the current user has a specific permission.

**URL**: `/api/check-permission/`

**Method**: `POST`

**Auth required**: Yes

**Request Body**:

```json
{
  "permission_codename": "view_users"
}
```

**Success Response**:

```json
{
  "permission_codename": "view_users",
  "has_permission": true
}
```

### Check Role

Check if the current user has a specific role.

**URL**: `/api/check-role/`

**Method**: `POST`

**Auth required**: Yes

**Request Body**:

```json
{
  "role_name": "ADMIN"
}
```

**Success Response**:

```json
{
  "role_name": "ADMIN",
  "has_role": true
}
```

> **Note**: For detailed API documentation, see [Roles API](../../apps/backend/app_users/docs/roles.md) and [Permissions API](../../apps/backend/app_users/docs/permissions.md).

---

## Backend Usage

### Permission Classes (DRF Views)

Use DRF permission classes for ViewSets and APIViews:

#### DynamicResourcePermission

Automatically maps HTTP methods to permission types:

```python
from rest_framework import viewsets, permissions
from app_users.permissions import DynamicResourcePermission

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Patient  # Required: The model class

    # GET requests require 'view_patients' permission
    # POST requests require 'create_patients' permission
    # PUT/PATCH requests require 'edit_patients' permission
    # DELETE requests require 'delete_patients' permission
```

#### HasPermission

Check for a specific permission:

```python
from rest_framework.views import APIView
from app_users.permissions import HasPermission

class ExportUsersView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    permission_required = 'export_users'

    def get(self, request):
        # Only users with 'export_users' permission can access
        pass
```

#### HasRole

Check for a specific role:

```python
from app_users.permissions import HasRole

class AdminDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRole]
    role_required = 'ADMIN'

    def get(self, request):
        # Only users with 'ADMIN' role can access
        pass
```

#### IsSuperUser

Restrict to superusers only:

```python
from app_users.permissions import IsSuperUser

class SystemSettingsView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsSuperUser]

    def get(self, request):
        # Only superusers can access
        pass
```

### View Decorators (Function-Based Views)

Use decorators for function-based views:

#### @permission_required

```python
from app_users.decorators import permission_required

@permission_required('view_patients')
def patient_detail(request, patient_id):
    """Only users with 'view_patients' permission can access."""
    patient = get_object_or_404(Patient, id=patient_id)
    return render(request, 'patient_detail.html', {'patient': patient})

# With options
@permission_required('delete_patients', raise_exception=True)
def delete_patient(request, patient_id):
    """Raises 403 instead of redirecting if permission denied."""
    pass
```

#### @role_required

```python
from app_users.decorators import role_required

@role_required('DOCTOR')
def doctor_dashboard(request):
    """Only users with 'DOCTOR' role can access."""
    return render(request, 'doctor_dashboard.html')
```

#### @superuser_required

```python
from app_users.decorators import superuser_required

@superuser_required
def admin_settings(request):
    """Only superusers can access."""
    return render(request, 'admin_settings.html')
```

### Programmatic Permission Checks

Check permissions in your code:

```python
# Check if user has a role
if user.has_role('ADMIN', organization=organization):
    # User has admin role in this organization
    pass

# Check if user has a permission
if user.has_permission('view_users', organization=organization):
    # User can view users in this organization
    pass

# Get user's active roles
roles = user.get_active_roles(organization=organization)
for role in roles:
    print(f"Role: {role.name} ({role.code})")

# Get user's organizations
organizations = user.get_organizations()
```

### Role Assignment

Assign and remove roles programmatically:

```python
# Assign a role
assignment = user.assign_role(
    role='MANAGER',  # Role name or code
    organization=organization,
    assigned_by=current_user,
    start_date=timezone.now(),
    end_date=timezone.now() + timedelta(days=365),  # Optional
)

# Remove a role
user.remove_role('MANAGER', organization=organization)

# Direct assignment creation
from app_users.models import UserRoleAssignment

assignment = UserRoleAssignment.objects.create(
    user=user,
    role=role,
    organization=organization,
    assigned_by=admin_user,
    is_active=True,
)
```

---

## Frontend Integration

### Permission Checking

```typescript
// Check user permission via API
const checkPermission = async (codename: string): Promise<boolean> => {
  const response = await fetch('/api/check-permission/', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
      'Content-Type': 'application/json',
      'X-Organization-ID': currentOrganization.id,
    },
    body: JSON.stringify({ permission_codename: codename }),
  });

  const data = await response.json();
  return data.has_permission;
};

// Usage
const canViewUsers = await checkPermission('view_users');
if (canViewUsers) {
  // Show users list
}
```

### Role Checking

```typescript
// Check user role via API
const checkRole = async (roleName: string): Promise<boolean> => {
  const response = await fetch('/api/check-role/', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
      'Content-Type': 'application/json',
      'X-Organization-ID': currentOrganization.id,
    },
    body: JSON.stringify({ role_name: roleName }),
  });

  const data = await response.json();
  return data.has_role;
};

// Usage
const isAdmin = await checkRole('ADMIN');
if (isAdmin) {
  // Show admin features
}
```

### Permission-Based UI

```vue
<template>
  <div>
    <!-- Show based on permission -->
    <UserList v-if="canViewUsers" />

    <!-- Show based on role -->
    <AdminPanel v-if="isAdmin" />

    <!-- Disable button based on permission -->
    <button :disabled="!canDeleteUsers" @click="deleteUser">
      Delete User
    </button>
  </div>
</template>

<script setup lang="ts">
const canViewUsers = ref(false);
const canDeleteUsers = ref(false);
const isAdmin = ref(false);

onMounted(async () => {
  canViewUsers.value = await checkPermission('view_users');
  canDeleteUsers.value = await checkPermission('delete_users');
  isAdmin.value = await checkRole('ADMIN');
});
</script>
```

### Permission Composable

```typescript
// composables/usePermissions.ts
export const usePermissions = () => {
  const authStore = useAuthStore();
  const cache = new Map<string, boolean>();

  const hasPermission = async (codename: string): Promise<boolean> => {
    // Check cache first
    if (cache.has(codename)) {
      return cache.get(codename)!;
    }

    try {
      const response = await fetch('/api/check-permission/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${authStore.access}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ permission_codename: codename }),
      });

      const data = await response.json();
      cache.set(codename, data.has_permission);
      return data.has_permission;
    } catch {
      return false;
    }
  };

  const hasRole = async (roleName: string): Promise<boolean> => {
    // Similar implementation for roles
  };

  const clearCache = () => cache.clear();

  return { hasPermission, hasRole, clearCache };
};
```

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PERMISSION_CACHE_TIMEOUT` | Permission cache duration in seconds | `300` (5 min) |

### Django Settings

```python
# apps/backend/app/settings.py

# Permission cache timeout (seconds)
PERMISSION_CACHE_TIMEOUT = 300  # 5 minutes

# Cache backend (required for permission caching)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://localhost:6379/1',
    }
}
```

### Creating Permissions

Permissions can be created via Django admin or data migrations:

```python
# migrations/0002_create_permissions.py
from django.db import migrations

def create_permissions(apps, schema_editor):
    ResourcePermission = apps.get_model('app_users', 'ResourcePermission')
    ContentType = apps.get_model('contenttypes', 'ContentType')

    # Get content type for the model
    user_ct = ContentType.objects.get(app_label='app_users', model='appuser')

    permissions = [
        ('View Users', 'view_users', 'view'),
        ('Create Users', 'create_users', 'create'),
        ('Edit Users', 'edit_users', 'edit'),
        ('Delete Users', 'delete_users', 'delete'),
        ('Manage Users', 'manage_users', 'manage'),
    ]

    for name, codename, perm_type in permissions:
        ResourcePermission.objects.get_or_create(
            codename=codename,
            defaults={
                'name': name,
                'permission_type': perm_type,
                'content_type': user_ct,
            }
        )

class Migration(migrations.Migration):
    dependencies = [
        ('app_users', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_permissions),
    ]
```

### Creating Roles

Roles are typically created via Django admin or management commands:

```python
# management/commands/create_default_roles.py
from django.core.management.base import BaseCommand
from app_users.models import Role

class Command(BaseCommand):
    help = 'Create default system roles'

    def handle(self, *args, **options):
        roles = [
            {
                'name': 'Administrator',
                'code': 'ADMIN',
                'description': 'Full system access',
                'is_system_role': True,
            },
            {
                'name': 'Manager',
                'code': 'MANAGER',
                'description': 'Department management access',
                'is_system_role': True,
            },
            {
                'name': 'Staff',
                'code': 'STAFF',
                'description': 'Basic staff access',
                'is_system_role': True,
            },
        ]

        for role_data in roles:
            role, created = Role.objects.get_or_create(
                code=role_data['code'],
                defaults=role_data
            )
            if created:
                self.stdout.write(f"Created role: {role.name}")
            else:
                self.stdout.write(f"Role exists: {role.name}")
```

---

## Best Practices

### Role Design

1. **Use meaningful codes** - Role codes should be short and descriptive (e.g., `ADMIN`, `MANAGER`)
2. **Document role purposes** - Include clear descriptions for each role
3. **Limit role count** - Keep the number of roles manageable (5-10 typically)
4. **Use hierarchy wisely** - Only create hierarchy when permissions truly cascade

### Permission Design

1. **Follow naming conventions** - Use `{action}_{resource}` format consistently
2. **Use 'manage' sparingly** - Reserve for true admin access
3. **Be specific** - Prefer specific permissions over broad ones
4. **Document permissions** - Include descriptions for each permission

### Security

1. **Always check permissions** - Never assume access based on roles alone
2. **Require organization context** - All permission checks should include organization
3. **Cache appropriately** - Balance performance with security (5-minute cache)
4. **Audit role changes** - Use django-auditlog for tracking changes

### Performance

1. **Use permission caching** - Enable Redis caching for permission lookups
2. **Batch permission checks** - Fetch multiple permissions in one request when possible
3. **Clear cache on changes** - Invalidate cache when roles or permissions change

---

## Troubleshooting

### Common Issues

**Permission denied but user should have access:**
- Verify the role assignment is active (`is_active=True`)
- Check if assignment is within date range (`start_date` <= now <= `end_date`)
- Confirm organization context is correct
- Check if permission cache needs clearing

**Permission checks are slow:**
- Ensure Redis cache is configured and running
- Check `PERMISSION_CACHE_TIMEOUT` setting
- Verify database indexes are in place

**Role hierarchy not working:**
- Ensure parent role is set correctly
- Check for circular dependencies
- Verify parent role is active

**Cannot modify system role:**
- System roles (`is_system_role=True`) are protected
- Use Django admin with superuser to modify if needed
- Consider creating a new non-system role instead

### Debug Commands

```python
# Check user's roles
user = AppUser.objects.get(email="user@example.com")
org = Organization.objects.get(code="ORG1")

# Get active roles
roles = user.get_active_roles(organization=org)
print(f"Active roles: {list(roles.values_list('name', flat=True))}")

# Check specific role
print(f"Is admin: {user.has_role('ADMIN', organization=org)}")

# Check specific permission
print(f"Can view users: {user.has_permission('view_users', organization=org)}")

# List all role assignments
from app_users.models import UserRoleAssignment
assignments = UserRoleAssignment.objects.filter(user=user)
for a in assignments:
    print(f"Org: {a.organization.name}, Role: {a.role.name}, Active: {a.is_current()}")
```

### Clear Permission Cache

```python
from app_users.utils.permissions import clear_user_permission_cache

# Clear for specific user and organization
clear_user_permission_cache(user, organization)

# Or clear via Django cache directly
from django.core.cache import cache
cache.delete(f'user_roles_{user.id}')
cache.delete(f'user_roles_{user.id}_{organization.id}')
```

### Verify Role Assignment

```python
from app_users.models import UserRoleAssignment
from django.utils import timezone

# Check assignment validity
assignment = UserRoleAssignment.objects.get(
    user=user,
    role__code='ADMIN',
    organization=organization
)

print(f"Is active: {assignment.is_active}")
print(f"Start date: {assignment.start_date}")
print(f"End date: {assignment.end_date}")
print(f"Is current: {assignment.is_current()}")
print(f"Is expired: {assignment.is_expired()}")
```

---

## Related Documentation

- [User Management](./user-management.md) - User accounts and profiles
- [Authentication](./authentication.md) - JWT authentication system
- [Multi-Tenancy](./multi-tenancy.md) - Organizations and tenant isolation
- [Audit Logging](./audit-logging.md) - Permission change tracking
- [API Reference: Roles](../../apps/backend/app_users/docs/roles.md) - Roles API documentation
- [API Reference: Permissions](../../apps/backend/app_users/docs/permissions.md) - Permissions API documentation
