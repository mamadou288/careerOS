# Users API

The Users API provides endpoints for managing user accounts.

## List Users

Retrieve a list of all users.

**URL**: `/api/users/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_users`

**Query Parameters**:

- `page`: Page number (default: 1)
- `page_size`: Number of items per page (default: 10, max: 100)
- `is_active`: Filter by active status (`true` or `false`)
- `email`: Filter by email (partial match)
- `ordering`: Order by field (e.g., `created_at`, `-created_at` for descending)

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
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "admin@example.com",
      "is_active": true,
      "email_verified": true,
      "last_active": "2023-01-01T12:00:00Z",
      "profile": {
        "id": "660e8400-e29b-41d4-a716-446655440001",
        "first_name": "Admin",
        "last_name": "User",
        "title": "Administrator"
      },
      "user_roles": [
        {
          "id": "770e8400-e29b-41d4-a716-446655440002",
          "role": {
            "id": "880e8400-e29b-41d4-a716-446655440003",
            "name": "Administrator",
            "description": "System administrator with full access",
            "permissions": [...],
            "is_active": true,
            "is_system_role": true
          },
          "is_active": true,
          "start_date": "2023-01-01T00:00:00Z",
          "end_date": null
        }
      ]
    },
    {
      "id": "550e8400-e29b-41d4-a716-446655440004",
      "email": "user@example.com",
      "is_active": true,
      "email_verified": true,
      "last_active": "2023-01-02T12:00:00Z",
      "profile": {
        "id": "660e8400-e29b-41d4-a716-446655440005",
        "first_name": "Regular",
        "last_name": "User",
        "title": "Staff"
      },
      "user_roles": [
        {
          "id": "770e8400-e29b-41d4-a716-446655440006",
          "role": {
            "id": "880e8400-e29b-41d4-a716-446655440007",
            "name": "Staff",
            "description": "Regular staff member",
            "permissions": [...],
            "is_active": true,
            "is_system_role": true
          },
          "is_active": true,
          "start_date": "2023-01-02T00:00:00Z",
          "end_date": null
        }
      ]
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

## Get User

Retrieve a specific user by ID.

**URL**: `/api/users/:id/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_users`

**URL Parameters**:

- `id`: UUID of the user to retrieve

**Success Response**:

- **Code**: 200 OK
- **Content**:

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
  "user_roles": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "role": {
        "id": "880e8400-e29b-41d4-a716-446655440003",
        "name": "Staff",
        "description": "Regular staff member",
        "permissions": [...],
        "is_active": true,
        "is_system_role": true
      },
      "is_active": true,
      "start_date": "2023-01-01T00:00:00Z",
      "end_date": null
    }
  ]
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

## Create User

> **Note**: Direct user creation is not supported. Users can only be created through the invitation system.
> Please use the [Create Invitation](#create-invitation) endpoint to invite new users, who can then
> register using the [Register](#register) endpoint.

## Update User

Update an existing user.

**URL**: `/api/users/:id/`

**Method**: `PUT`

**Auth required**: Yes

**Permissions required**: `edit_users`

**URL Parameters**:

- `id`: UUID of the user to update

**Request Body**:

```json
{
  "email": "updated@example.com",
  "is_active": true,
  "profile": {
    "first_name": "Updated",
    "last_name": "User",
    "title": "Senior Developer"
  }
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "updated@example.com",
  "is_active": true,
  "email_verified": true,
  "last_active": "2023-01-01T12:00:00Z",
  "profile": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "first_name": "Updated",
    "last_name": "User",
    "title": "Senior Developer"
  },
  "user_roles": [...]
}
```

**Error Responses**:

- **Code**: 400 BAD REQUEST
- **Content**:

```json
{
  "email": ["A user with that email already exists."]
}
```

OR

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

## Partial Update User

Partially update an existing user.

**URL**: `/api/users/:id/`

**Method**: `PATCH`

**Auth required**: Yes

**Permissions required**: `edit_users`

**URL Parameters**:

- `id`: UUID of the user to update

**Request Body**:

```json
{
  "is_active": false
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "is_active": false,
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

**Error Responses**: Same as for Update User.

## Delete User

Delete a user.

**URL**: `/api/users/:id/`

**Method**: `DELETE`

**Auth required**: Yes

**Permissions required**: `delete_users`

**URL Parameters**:

- `id`: UUID of the user to delete

**Success Response**:

- **Code**: 204 NO CONTENT
- **Content**: None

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

## Assign Role to User

Assign a role to a user.

**URL**: `/api/users/:id/assign-role/`

**Method**: `POST`

**Auth required**: Yes

**Permissions required**: Superuser

**URL Parameters**:

- `id`: UUID of the user to assign a role to

**Request Body**:

```json
{
  "role_id": "880e8400-e29b-41d4-a716-446655440003",
  "start_date": "2023-01-01T00:00:00Z",
  "end_date": "2023-12-31T23:59:59Z"
}
```

**Success Response**:

- **Code**: 201 CREATED
- **Content**:

```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "role": {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "name": "Staff",
    "description": "Regular staff member",
    "permissions": [...],
    "is_active": true,
    "is_system_role": true
  },
  "is_active": true,
  "start_date": "2023-01-01T00:00:00Z",
  "end_date": "2023-12-31T23:59:59Z"
}
```

**Error Responses**:

- **Code**: 400 BAD REQUEST
- **Content**:

```json
{
  "error": "Role not found"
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

## Remove Role from User

Remove a role from a user.

**URL**: `/api/users/:id/remove-role/`

**Method**: `POST`

**Auth required**: Yes

**Permissions required**: Superuser

**URL Parameters**:

- `id`: UUID of the user to remove a role from

**Request Body**:

```json
{
  "role_id": "880e8400-e29b-41d4-a716-446655440003"
}
```

**Success Response**:

- **Code**: 204 NO CONTENT
- **Content**: None

**Error Responses**:

- **Code**: 400 BAD REQUEST
- **Content**:

```json
{
  "error": "Role not found"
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
