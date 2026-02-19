# User Profile API

The User Profile API provides endpoints for users to view and manage their own profile.

## Get Current User Profile

Retrieve the profile of the currently authenticated user.

**URL**: `/api/profile/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: None (authenticated user can always access their own profile)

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

**Error Response**:

- **Code**: 401 UNAUTHORIZED
- **Content**:

```json
{
  "detail": "Authentication credentials were not provided."
}
```

## Check Role

Check if the current user has a specific role.

**URL**: `/api/check-role/`

**Method**: `POST`

**Auth required**: Yes

**Permissions required**: None

**Request Body**:

```json
{
  "role_name": "Administrator"
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "role_name": "Administrator",
  "has_role": true
}
```

**Error Response**:

- **Code**: 400 BAD REQUEST
- **Content**:

```json
{
  "role_name": ["This field is required."]
}
```

## Admin Dashboard

Get dashboard information for administrators.

**URL**: `/api/admin/dashboard/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: Must have the "Administrator" role

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "user_count": 25,
  "role_count": 5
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
