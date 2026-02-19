# API Documentation

This section provides comprehensive documentation for all API endpoints available in the Django Enterprise Backend Template.

## Authentication

All API endpoints (except for authentication endpoints) require authentication using JWT (JSON Web Tokens).

### JWT Authentication

The template uses JWT for authentication. To authenticate:

1. Obtain a token using the `/api/login/` endpoint
2. Include the token in the Authorization header of subsequent requests:
   ```
   Authorization: Bearer <your_token>
   ```
3. Refresh the token using the `/api/token/refresh/` endpoint when needed
4. Verify a token using the `/api/token/verify/` endpoint

For detailed information, see [Authentication API](../../app_users/docs/authentication.md).

## API Endpoints

### User Management

App-specific API documentation is located in the respective app's `docs/` directory:

- [User API](../../app_users/docs/users.md) - Endpoints for user management
- [Profile API](../../app_users/docs/profiles.md) - Endpoints for user profile management

### Role-Based Access Control

- [Roles API](../../app_users/docs/roles.md) - Endpoints for role management
- [Permissions API](../../app_users/docs/permissions.md) - Endpoints for permission management

### Dashboard

- [Admin Dashboard API](../../app_users/docs/profiles.md#admin-dashboard) - Endpoints for admin dashboard data

## Common Response Formats

### Success Responses

Successful responses typically return:

- `200 OK` for successful GET requests
- `201 Created` for successful resource creation
- `204 No Content` for successful deletion

Example success response:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "profile": {
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

### Error Responses

Error responses follow a consistent format:

```json
{
  "error": "Error message",
  "detail": "Detailed error information"
}
```

Common error status codes:

- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

## Pagination

List endpoints support pagination with the following query parameters:

- `page`: Page number (default: 1)
- `page_size`: Number of items per page (default: 10, max: 100)

Example paginated response:

```json
{
  "count": 100,
  "next": "http://example.com/api/users/?page=2",
  "previous": null,
  "results": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "user@example.com"
    },
    ...
  ]
}
```

## Filtering and Sorting

Many list endpoints support filtering and sorting:

- Filtering: `?field_name=value`
- Sorting: `?ordering=field_name` or `?ordering=-field_name` (descending)

Example:

```
GET /api/users/?is_active=true&ordering=-created_at
```

## Rate Limiting

API endpoints are rate-limited to prevent abuse. The current limits are:

- Authenticated requests: 100 requests per minute
- Authentication endpoints: 20 requests per minute

Rate limit headers are included in responses:

- `X-RateLimit-Limit`: Maximum requests allowed in the period
- `X-RateLimit-Remaining`: Requests remaining in the current period
- `X-RateLimit-Reset`: Seconds until the rate limit resets

## API Versioning

The API uses URL-based versioning. The current version is v1:

```
/api/v1/users/
```

## Cross-Origin Resource Sharing (CORS)

CORS is enabled for frontend applications. The allowed origins can be configured in the settings.
