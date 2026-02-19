# Roles API

The Roles API provides endpoints for viewing roles in the system. Roles can only be created, updated, or deleted by system administrators through the Django admin interface or management commands.

## List Roles

Retrieve a list of all roles.

**URL**: `/api/roles/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_roles`

**Query Parameters**:

- `page`: Page number (default: 1)
- `page_size`: Number of items per page (default: 10, max: 100)
- `is_active`: Filter by active status (`true` or `false`)
- `name`: Filter by name (partial match)
- `is_system_role`: Filter by system role status (`true` or `false`)
- `ordering`: Order by field (e.g., `name`, `-name` for descending)

**Success Response**:

- **Code**: 200 OK
- **Content**:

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
        },
        {
          "id": "990e8400-e29b-41d4-a716-446655440002",
          "name": "Create Users",
          "codename": "create_users",
          "description": "Can create user accounts"
        }
        // More permissions...
      ],
      "is_active": true,
      "is_system_role": true
    },
    {
      "id": "880e8400-e29b-41d4-a716-446655440007",
      "name": "Staff",
      "description": "Regular staff member",
      "permissions": [
        {
          "id": "990e8400-e29b-41d4-a716-446655440001",
          "name": "View Users",
          "codename": "view_users",
          "description": "Can view user accounts"
        }
        // More permissions...
      ],
      "is_active": true,
      "is_system_role": true
    }
  ]
}
```

**Error Response**:

- **Code**: 403 FORBIDDEN
- **Content**:

```json
{
  "detail": "You do not have permission to perform this action."
}
```

## Get Role

Retrieve a specific role by ID.

**URL**: `/api/roles/:id/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_roles`

**URL Parameters**:

- `id`: UUID of the role to retrieve

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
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
    },
    {
      "id": "990e8400-e29b-41d4-a716-446655440002",
      "name": "Create Users",
      "codename": "create_users",
      "description": "Can create user accounts"
    }
    // More permissions...
  ],
  "is_active": true,
  "is_system_role": true
}
```

**Error Responses**:

- **Code**: 404 NOT FOUND
- **Content**:

```json
{
  "detail": "Not found."
}
```

OR

- **Code**: 403 FORBIDDEN
- **Content**:

```json
{
  "detail": "You do not have permission to perform this action."
}
```

> **Note**: Role creation, updating, and deletion are only available to system administrators through the Django admin interface or management commands.
