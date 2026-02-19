# Permissions API

The Permissions API provides endpoints for viewing permissions in the system. Permissions are read-only and cannot be created, updated, or deleted through the API.

## List Permissions

Retrieve a list of all permissions.

**URL**: `/api/resource-permissions/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_roles`

**Query Parameters**:

- `page`: Page number (default: 1)
- `page_size`: Number of items per page (default: 10, max: 100)
- `name`: Filter by name (partial match)
- `codename`: Filter by codename (partial match)
- `ordering`: Order by field (e.g., `name`, `-name` for descending)

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "count": 5,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "990e8400-e29b-41d4-a716-446655440001",
      "name": "View Users",
      "codename": "view_users",
      "description": "Can view user accounts"
    },
    {
      "id": "990e8400-e29b-41d4-a716-446655440003",
      "name": "Edit Users",
      "codename": "edit_users",
      "description": "Can edit user accounts"
    },
    {
      "id": "990e8400-e29b-41d4-a716-446655440004",
      "name": "Delete Users",
      "codename": "delete_users",
      "description": "Can delete user accounts"
    },
    {
      "id": "990e8400-e29b-41d4-a716-446655440005",
      "name": "View Roles",
      "codename": "view_roles",
      "description": "Can view roles"
    },
    {
      "id": "990e8400-e29b-41d4-a716-446655440006",
      "name": "Create Roles",
      "codename": "create_roles",
      "description": "Can create roles"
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

## Get Permission

Retrieve a specific permission by ID.

**URL**: `/api/resource-permissions/:id/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_roles`

**URL Parameters**:

- `id`: UUID of the permission to retrieve

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "id": "990e8400-e29b-41d4-a716-446655440001",
  "name": "View Users",
  "codename": "view_users",
  "description": "Can view user accounts"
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

## Check Permission

Check if the current user has a specific permission.

**URL**: `/api/check-permission/`

**Method**: `POST`

**Auth required**: Yes

**Permissions required**: None

**Request Body**:

```json
{
  "permission_codename": "view_users"
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "permission_codename": "view_users",
  "has_permission": true
}
```

**Error Response**:

- **Code**: 400 BAD REQUEST
- **Content**:

```json
{
  "permission_codename": ["This field is required."]
}
```
