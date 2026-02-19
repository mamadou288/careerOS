# User Management

This document covers the user management system in the Django backend, including user accounts, email authentication, profiles, invitations, and security features.

## Table of Contents

- [Overview](#overview)
- [User Model](#user-model)
- [Email Authentication](#email-authentication)
- [User Profiles](#user-profiles)
- [Invitation System](#invitation-system)
- [Security Features](#security-features)
- [Configuration](#configuration)
- [API Endpoints](#api-endpoints)
- [Backend Usage](#backend-usage)
- [Frontend Integration](#frontend-integration)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The user management system provides comprehensive functionality for managing user accounts in a multi-tenant environment:

- **Email-based authentication** - Users authenticate using their email address instead of a username
- **Profile management** - Separate profile model for personal information
- **Invitation-based registration** - Optional requirement for invitations to join organizations
- **Email verification** - Configurable email verification for new accounts
- **Security features** - Account lockout, password policies, and audit logging

The system is built on Django's `AbstractUser` with customizations for enterprise requirements.

---

## User Model

The `AppUser` model (`apps/backend/app_users/models/app_user.py`) is the core user model with the following structure:

### Key Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key (auto-generated) |
| `email` | EmailField | Unique email address (used for login) |
| `is_active` | Boolean | Whether the account is active |
| `email_verified` | Boolean | Whether email has been verified |
| `last_active` | DateTime | Last activity timestamp |

### Security Fields

| Field | Type | Description |
|-------|------|-------------|
| `failed_login_attempts` | Integer | Count of failed login attempts |
| `account_locked_until` | DateTime | Lock expiration time (if locked) |
| `password_changed_at` | DateTime | Last password change timestamp |
| `force_password_change` | Boolean | Whether user must change password |

### Audit Fields

| Field | Type | Description |
|-------|------|-------------|
| `created_at` | DateTime | Account creation timestamp |
| `updated_at` | DateTime | Last modification timestamp |
| `deactivated_at` | DateTime | Deactivation timestamp (if applicable) |
| `deactivated_by` | ForeignKey | User who deactivated the account |

### Example User Object

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "is_active": true,
  "email_verified": true,
  "last_active": "2023-01-01T12:00:00Z",
  "profile": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "first_name": "John",
    "last_name": "Doe",
    "title": "Developer"
  }
}
```

---

## Email Authentication

The system uses email-based authentication instead of traditional username-based login.

### How It Works

1. Users register with their email address
2. An optional email verification step confirms email ownership
3. Users log in using email + password
4. JWT tokens are issued for API authentication

### Login Endpoint

```http
POST /api/login/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "your_secure_password"
}
```

**Response:**

```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### Email Verification Flow

1. User registers and receives verification email
2. User clicks verification link with token
3. Backend validates token and marks email as verified
4. User can now fully access the application

Enable/disable email verification:

```bash
# .env
APP_REQUIRE_EMAIL_VERIFICATION=True  # Require verification (default)
APP_REQUIRE_EMAIL_VERIFICATION=False # Skip verification
```

---

## User Profiles

The `Profile` model stores additional personal information separate from authentication data.

### Profile Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `user` | OneToOne | Link to AppUser |
| `first_name` | CharField | User's first name |
| `last_name` | CharField | User's last name |
| `title` | CharField | Job title or role |

### Profile API

**Get Current User Profile:**

```http
GET /api/profile/
Authorization: Bearer <access_token>
```

**Response:**

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "is_active": true,
  "email_verified": true,
  "last_active": "2023-01-01T12:00:00Z",
  "profile": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "first_name": "John",
    "last_name": "Doe",
    "title": "Developer"
  },
  "user_roles": [...]
}
```

### Profile Helper Methods

```python
# Get full name
profile.get_full_name()  # Returns "John Doe"

# Get display name (with title)
profile.get_display_name()  # Returns "Developer Doe"
```

---

## Invitation System

New users can be invited to join organizations with pre-assigned roles.

### How Invitations Work

1. Admin creates an invitation with email, role, and organization
2. Invitation email is sent with unique token
3. Recipient clicks link and registers
4. Upon registration, user is automatically assigned the specified role
5. Invitation is marked as accepted

### Invitation Statuses

| Status | Description |
|--------|-------------|
| `pending` | Waiting for recipient to accept |
| `accepted` | Recipient registered successfully |
| `rejected` | Recipient declined the invitation |
| `expired` | Invitation passed expiration date |
| `revoked` | Admin cancelled the invitation |

### Invitation Configuration

```bash
# .env
APP_REQUIRE_INVITATION_TO_REGISTER=True  # Require invitation (default)
APP_REQUIRE_INVITATION_TO_REGISTER=False # Allow open registration
APP_ALLOW_OPEN_REGISTRATION=False        # Alternative setting
```

### Invitation Constraints

- Default expiration: 7 days from creation
- Rate limit: 10 invitations per email per day
- One pending invitation per email per organization
- Cannot assign inactive roles to invitations

### Creating an Invitation (Admin)

```http
POST /api/invitations/
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "email": "newuser@example.com",
  "role_id": "880e8400-e29b-41d4-a716-446655440003",
  "organization_id": "990e8400-e29b-41d4-a716-446655440004"
}
```

---

## Security Features

### Password Policy

Passwords must meet complexity requirements:

| Requirement | Description |
|-------------|-------------|
| Minimum length | 8 characters (configurable) |
| Uppercase | At least one uppercase letter |
| Lowercase | At least one lowercase letter |
| Number | At least one digit |
| Special character | At least one of `!@#$%^&*(),.?":{}|<>` |

### Account Lockout

After too many failed login attempts, accounts are temporarily locked:

```bash
# .env (not directly set, but in settings)
MAX_LOGIN_ATTEMPTS=5      # Attempts before lockout
ACCOUNT_LOCKOUT_MINUTES=30  # Lockout duration
```

### Password Expiration

Passwords can be configured to expire after a set period:

```bash
# .env (in settings)
PASSWORD_EXPIRY_DAYS=90   # Days before password expires
```

### Token Expiration

JWT tokens have configurable lifetimes:

```bash
# .env
TOKEN_ACCESS_LIFETIME_SECONDS=900     # 15 minutes
TOKEN_REFRESH_LIFETIME_SECONDS=86400  # 24 hours
```

### Audit Logging

All user model changes are tracked via django-auditlog:

- Sensitive fields (`password`, `password_reset_token`, `email_verification_token`) are excluded
- Changes are logged with timestamp, user, and field values

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_REQUIRE_EMAIL_VERIFICATION` | Require email verification for new accounts | `True` |
| `APP_REQUIRE_INVITATION_TO_REGISTER` | Require invitation to register | `True` |
| `APP_ALLOW_OPEN_REGISTRATION` | Allow registration without invitation | `False` |
| `APP_SEND_EMAILS_IN_DEV` | Send actual emails in development | `False` |
| `TOKEN_ACCESS_LIFETIME_SECONDS` | Access token lifetime (seconds) | `900` |
| `TOKEN_REFRESH_LIFETIME_SECONDS` | Refresh token lifetime (seconds) | `86400` |

### Application Settings

These settings are configured in `apps/backend/app/settings.py`:

```python
# Password settings
PASSWORD_EXPIRY_DAYS = 90
PASSWORD_MIN_LENGTH = 8
MAX_LOGIN_ATTEMPTS = 5
ACCOUNT_LOCKOUT_MINUTES = 30
TOKEN_EXPIRY_HOURS = 24
```

---

## API Endpoints

### User Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/users/` | GET | List all users (requires `view_users` permission) |
| `/api/users/:id/` | GET | Get specific user |
| `/api/users/:id/` | PUT | Update user (requires `edit_users` permission) |
| `/api/users/:id/` | PATCH | Partial update user |
| `/api/users/:id/` | DELETE | Delete user (requires `delete_users` permission) |
| `/api/users/:id/assign-role/` | POST | Assign role to user |
| `/api/users/:id/remove-role/` | POST | Remove role from user |

### Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/login/` | POST | Obtain JWT tokens |
| `/api/token/refresh/` | POST | Refresh access token |
| `/api/token/verify/` | POST | Verify token validity |

### Profile

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/profile/` | GET | Get current user profile |
| `/api/check-role/` | POST | Check if user has a role |

### Admin

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/admin/dashboard/` | GET | Admin dashboard data |

For detailed API documentation, see:
- [Users API](../../apps/backend/app_users/docs/users.md)
- [Authentication API](../../apps/backend/app_users/docs/authentication.md)
- [Profiles API](../../apps/backend/app_users/docs/profiles.md)

---

## Backend Usage

### Creating Users Programmatically

```python
from app_users.models import AppUser, Profile

# Create user (usually done via invitation system)
user = AppUser.objects.create_user(
    email="user@example.com",
    password="SecurePass123!"
)

# Profile is not auto-created, create it manually if needed
Profile.objects.create(
    user=user,
    first_name="John",
    last_name="Doe",
    title="Developer"
)
```

### Creating a Superuser

```bash
python manage.py createsuperuser
```

### Checking User Roles

```python
# Check if user has a specific role
user.has_role("Administrator")

# Check if user has a role in an organization
user.has_role("Administrator", organization=org)

# Get all active roles
roles = user.get_active_roles()

# Get roles in a specific organization
roles = user.get_active_roles(organization=org)
```

### Checking Permissions

```python
# Check if user has a permission
user.has_permission("view_files", organization=org)

# Superusers have all permissions
if user.is_superuser:
    # Full access
    pass
```

### Account Management

```python
# Deactivate a user
user.deactivate(deactivated_by=admin_user)

# Reactivate a user
user.reactivate()

# Check if account is locked
if user.is_account_locked():
    # Account is temporarily locked
    pass

# Check if password change is required
if user.requires_password_change():
    # Force password change
    pass
```

---

## Frontend Integration

### Authentication Flow

```typescript
// Login
const { data } = await $fetch('/api/login/', {
  method: 'POST',
  body: {
    email: 'user@example.com',
    password: 'password'
  }
})

// Store tokens
localStorage.setItem('access_token', data.access)
localStorage.setItem('refresh_token', data.refresh)

// Use token in requests
const profile = await $fetch('/api/profile/', {
  headers: {
    Authorization: `Bearer ${localStorage.getItem('access_token')}`
  }
})
```

### Token Refresh

```typescript
// Refresh token when access token expires
const { data } = await $fetch('/api/token/refresh/', {
  method: 'POST',
  body: {
    refresh: localStorage.getItem('refresh_token')
  }
})

// Update access token
localStorage.setItem('access_token', data.access)
```

For complete frontend authentication documentation, see the auth layer in `apps/frontend/layers/auth/`.

---

## Best Practices

### Security

1. **Always use HTTPS in production** - Tokens are transmitted in headers
2. **Store tokens securely** - Use HttpOnly cookies or secure storage
3. **Implement token refresh** - Handle 401 responses by refreshing tokens
4. **Enable email verification** - Verify email ownership for sensitive applications
5. **Use invitation system** - Control who can access your application

### Performance

1. **Role caching** - Active roles are cached for 5 minutes
2. **Index optimization** - Database indexes on email, is_active, and last_active
3. **Lazy loading** - Profile is loaded via related query when needed

### Data Management

1. **Don't delete users** - Use `deactivate()` instead of deleting
2. **Audit trail** - All changes are logged via django-auditlog
3. **Profile separation** - Keep personal data in Profile model

---

## Troubleshooting

### Common Issues

**Account is locked:**
- Wait for the lockout period to expire (default: 30 minutes)
- Admin can reset failed login attempts in Django admin

**Password reset not working:**
- Check if `APP_SEND_EMAILS_IN_DEV=True` in development
- Verify email configuration in `.env`
- Check console output for email in development mode

**Email verification link expired:**
- Default token expiry is 24 hours
- Request a new verification email

**"Organization is required" error:**
- Permission checks require organization context
- Ensure organization is provided in API requests

**Cannot create user directly:**
- User creation is only through invitations (by default)
- Set `APP_REQUIRE_INVITATION_TO_REGISTER=False` to allow direct registration

### Debug Tips

```python
# Check user status
user = AppUser.objects.get(email="user@example.com")
print(f"Active: {user.is_active}")
print(f"Email verified: {user.email_verified}")
print(f"Locked: {user.is_account_locked()}")
print(f"Requires password change: {user.requires_password_change()}")

# Check failed login attempts
print(f"Failed attempts: {user.failed_login_attempts}")
print(f"Locked until: {user.account_locked_until}")
```

---

## Related Documentation

- [Authentication](./authentication.md) - JWT authentication system
- [Role-Based Access Control](./rbac.md) - Permissions and roles
- [Multi-Tenancy](./multi-tenancy.md) - Organizations and tenant isolation
- [Email System](./email-system.md) - Email configuration and templates
- [Audit Logging](./audit-logging.md) - User activity and change tracking
- [Users API Reference](../../apps/backend/app_users/docs/users.md)
- [Profiles API Reference](../../apps/backend/app_users/docs/profiles.md)
- [Authentication API Reference](../../apps/backend/app_users/docs/authentication.md)
