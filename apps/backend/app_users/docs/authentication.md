# Authentication API

The Authentication API provides endpoints for obtaining, refreshing, and verifying JWT tokens.

## Obtain Token

Obtain a JWT token by providing valid credentials.

**URL**: `/api/login/`

**Method**: `POST`

**Auth required**: No

**Permissions required**: None

**Request Body**:

```json
{
  "email": "user@example.com",
  "password": "your_secure_password"
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Error Response**:

- **Code**: 401 UNAUTHORIZED
- **Content**:

```json
{
  "detail": "No active account found with the given credentials"
}
```

**Notes**:

- The `access` token is used for authentication and has a shorter lifespan (typically 5 minutes)
- The `refresh` token is used to obtain new access tokens and has a longer lifespan (typically 24 hours)
- If account lockout is enabled, too many failed attempts will lock the account

## Refresh Token

Obtain a new access token using a valid refresh token.

**URL**: `/api/token/refresh/`

**Method**: `POST`

**Auth required**: No

**Permissions required**: None

**Request Body**:

```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Error Response**:

- **Code**: 401 UNAUTHORIZED
- **Content**:

```json
{
  "detail": "Token is invalid or expired",
  "code": "token_not_valid"
}
```

**Notes**:

- Use this endpoint to get a new access token when the current one expires
- The refresh token itself has a longer expiration time but will eventually expire
- If the refresh token is expired, the user will need to log in again

## Verify Token

Verify that a token is valid.

**URL**: `/api/token/verify/`

**Method**: `POST`

**Auth required**: No

**Permissions required**: None

**Request Body**:

```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**: Empty response body

**Error Response**:

- **Code**: 401 UNAUTHORIZED
- **Content**:

```json
{
  "detail": "Token is invalid or expired",
  "code": "token_not_valid"
}
```

**Notes**:

- This endpoint can be used to verify either access or refresh tokens
- A 200 OK response indicates the token is valid
- No additional information about the token is returned

## Using JWT Tokens

After obtaining a token, include it in the `Authorization` header of your requests:

```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### Token Lifecycle Management

1. **Initial Authentication**: Use the `/api/login/` endpoint to get both access and refresh tokens
2. **Regular API Calls**: Use the access token in the Authorization header
3. **Token Refresh**: When the access token expires, use the refresh token to get a new access token
4. **Token Verification**: Optionally verify tokens using the verify endpoint
5. **Re-authentication**: When the refresh token expires, the user needs to log in again

### Security Considerations

- Store tokens securely (e.g., in HttpOnly cookies or secure storage)
- Implement token refresh logic in your frontend application
- Consider using shorter token lifetimes for sensitive operations
- Implement proper error handling for token expiration
