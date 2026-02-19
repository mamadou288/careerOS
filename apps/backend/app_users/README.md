# User Management System

This module provides a comprehensive user management system with role-based access control and invitation-based registration.

> For detailed API documentation, please refer to:
> - [API Documentation Overview](../docs/api/README.md) - General API conventions
> - [Authentication API](./docs/authentication.md) - JWT authentication endpoints
> - [Users API](./docs/users.md) - User management endpoints
> - [Profiles API](./docs/profiles.md) - User profile endpoints
> - [Roles API](./docs/roles.md) - Role management endpoints
> - [Permissions API](./docs/permissions.md) - Permission management endpoints

## Overview

The `app_users` app implements the core user management functionality including:

- User authentication and authorization
- Role-based access control (RBAC)
- User profiles and preferences
- Invitation-based user registration
- Admin dashboard data

## Implementation Details

### Models

- `AppUser`: Extended Django user model with additional fields and methods
- `Role`: Custom role implementation for RBAC
- `Permission`: Extended permissions model
- `Invitation`: Handles invitation-based registration

### Key Components

#### User Management

- Custom user manager with enhanced password validation
- Email-based authentication
- Soft delete support for user accounts
- Audit logging for user actions

#### Role-Based Access Control

- Hierarchical role system
- Permission inheritance
- Role assignment validation
- Permission checking decorators

#### Invitation System

- Secure invitation token generation
- Email verification
- Role pre-assignment
- Invitation expiry handling

### Security Features

- Password complexity validation
- Account lockout after failed attempts
- Password expiry enforcement
- Session management
- Email verification requirement

### Custom Management Commands

```bash
# Create roles
python manage.py create_roles

# Create superuser
python manage.py create_superuser

# Cleanup expired invitations
python manage.py cleanup_invitations
```

### Signals

The app implements the following Django signals:

- `user_registered`: Fired when a new user completes registration
- `user_activated`: Fired when a user account is activated
- `user_deactivated`: Fired when a user account is deactivated
- `role_assigned`: Fired when a role is assigned to a user
- `role_removed`: Fired when a role is removed from a user

### Testing

The app includes comprehensive tests for all major functionality. Run the tests using:

```bash
python manage.py test app_users
```

For coverage report:

```bash
coverage run manage.py test app_users
coverage report
```

## Dependencies

- Django 4.2+
- djangorestframework
- djangorestframework-simplejwt
- django-cors-headers

## Contributing

When contributing to this app:

1. Follow the project's coding style
2. Add tests for new functionality
3. Update documentation as needed
4. Use type hints for better code clarity
5. Follow security best practices

## Related Documentation

- [Authentication API](../docs/api/authentication.md)
- [User API](../docs/api/users.md)
- [Profile API](../docs/api/profiles.md)
- [Permissions API](../docs/api/permissions.md)
- [Roles API](../docs/api/roles.md)

## Features

- **User Management**: Update and manage user accounts
- **Role-Based Access Control**: Assign roles and permissions to users
- **Invitation-Only Registration**: Control user registration through a secure invitation system
- **Profile Management**: Manage user profiles with personal information

## Invitation System

The invitation system ensures that only users with valid invitations can register in the system. This provides control over who can access the application.

### How It Works

1. **Admin Creates Invitation**: An administrator creates an invitation for a specific email address and assigns a role.
2. **User Registration**: When a user tries to register, the system checks if there's a valid invitation for their email.
3. **Role Assignment**: Upon successful registration, the user is automatically assigned the role specified in the invitation.

### API Endpoints

#### User Management

```
# List all users
GET /api/users/

# Get user details
GET /api/users/{user_id}/

# Update user
PUT /api/users/{user_id}/
PATCH /api/users/{user_id}/

# Delete user
DELETE /api/users/{user_id}/

# Assign role to user
POST /api/users/{user_id}/assign-role/

# Remove role from user
POST /api/users/{user_id}/remove-role/

# Get current user profile
GET /api/profile/
```

> Note: Users cannot be created directly through the API. New users must be invited using the invitation system, and they can then register using the registration endpoint.

#### Role Management

```
# List all roles
GET /api/roles/

# Get role details
GET /api/roles/{role_id}/
```

> Note: Roles and permissions are read-only and can only be managed by system administrators through the Django admin interface or management commands.

#### Permission Management

```
# List all permissions
GET /api/permissions/

# Get permission details
GET /api/permissions/{permission_id}/
```

#### Invitation Management

```
# List all invitations
GET /api/invitations/

# Create a new invitation
POST /api/invitations/

# Get invitation details
GET /api/invitations/{invitation_id}/

# Update invitation
PUT /api/invitations/{invitation_id}/
PATCH /api/invitations/{invitation_id}/

# Delete invitation
DELETE /api/invitations/{invitation_id}/

# Verify invitation
POST /api/invitations/verify/

# Revoke invitation
POST /api/invitations/{invitation_id}/revoke/

# Resend invitation
POST /api/invitations/{invitation_id}/resend/
```

#### User Registration

```
# Register a new user (requires valid invitation)
POST /api/register/
```

#### Permission and Role Checking

```
# Check if user has permission
POST /api/check-permission/

# Check if user has role
POST /api/check-role/
```

#### Admin Dashboard

```
# Get admin dashboard data
GET /api/admin/dashboard/
```

## Permissions

The invitation system uses the following permissions:

- `send_invitations`: Ability to create and resend invitations
- `view_invitations`: Ability to view existing invitations
- `revoke_invitations`: Ability to revoke pending invitations

These permissions should be assigned to appropriate roles in the system.
