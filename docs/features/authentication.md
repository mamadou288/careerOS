# Authentication

This document covers the JWT-based authentication system, including token management, session handling, password operations, and security considerations.

## Table of Contents

- [Overview](#overview)
- [JWT Token Architecture](#jwt-token-architecture)
- [Authentication Flow](#authentication-flow)
- [API Endpoints](#api-endpoints)
- [Token Lifecycle](#token-lifecycle)
- [Session Handling](#session-handling)
- [Password Management](#password-management)
- [Configuration](#configuration)
- [Frontend Integration](#frontend-integration)
- [Security Considerations](#security-considerations)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The authentication system uses JSON Web Tokens (JWT) for stateless API authentication. Key features include:

- **JWT-based authentication** - Stateless tokens for API access
- **Access and refresh tokens** - Short-lived access tokens with longer-lived refresh tokens
- **Token rotation** - Automatic rotation and blacklisting of refresh tokens
- **Email-based login** - Users authenticate with email address instead of username
- **Account security** - Lockout protection, password expiration, and audit logging

The system is built on `djangorestframework-simplejwt` with custom extensions for enterprise security requirements.

---

## JWT Token Architecture

### Token Types

The authentication system uses two types of tokens:

| Token Type | Purpose | Default Lifetime | Storage |
|------------|---------|------------------|---------|
| **Access Token** | API authentication | 15 minutes | Memory/LocalStorage |
| **Refresh Token** | Obtain new access tokens | 24 hours | Secure storage |

### Token Structure

JWT tokens contain encoded claims:

```json
{
  "token_type": "access",
  "exp": 1735689600,
  "iat": 1735688700,
  "jti": "unique-token-id",
  "user_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

| Claim | Description |
|-------|-------------|
| `token_type` | Type of token (`access` or `refresh`) |
| `exp` | Expiration timestamp (Unix epoch) |
| `iat` | Issued at timestamp |
| `jti` | Unique token identifier |
| `user_id` | UUID of the authenticated user |

### Token Security Features

- **Signature verification** - Tokens are signed with HS256 algorithm using the application secret key
- **Token blacklisting** - Rotated refresh tokens are blacklisted to prevent reuse
- **Expiration enforcement** - Expired tokens are rejected automatically

---

## Authentication Flow

### Login Flow

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│   Frontend   │       │   Backend    │       │   Database   │
└──────┬───────┘       └──────┬───────┘       └──────┬───────┘
       │                      │                      │
       │  POST /api/login/    │                      │
       │  {email, password}   │                      │
       │─────────────────────>│                      │
       │                      │  Validate user       │
       │                      │─────────────────────>│
       │                      │                      │
       │                      │  Check password      │
       │                      │<─────────────────────│
       │                      │                      │
       │  {access, refresh}   │                      │
       │<─────────────────────│                      │
       │                      │                      │
       │  Store tokens        │                      │
       │  locally             │                      │
       │                      │                      │
       │  GET /api/profile/   │                      │
       │  Authorization:      │                      │
       │  Bearer {access}     │                      │
       │─────────────────────>│                      │
       │                      │  Verify token        │
       │                      │  Get user data       │
       │                      │─────────────────────>│
       │                      │                      │
       │  User profile data   │                      │
       │<─────────────────────│                      │
       │                      │                      │
```

### Token Refresh Flow

```
┌──────────────┐       ┌──────────────┐
│   Frontend   │       │   Backend    │
└──────┬───────┘       └──────┬───────┘
       │                      │
       │  API call returns    │
       │  401 Unauthorized    │
       │<─────────────────────│
       │                      │
       │  POST /api/token/    │
       │  refresh/            │
       │  {refresh}           │
       │─────────────────────>│
       │                      │
       │  {access}            │
       │<─────────────────────│
       │                      │
       │  Retry original      │
       │  request with        │
       │  new access token    │
       │─────────────────────>│
       │                      │
```

---

## API Endpoints

### Obtain Token (Login)

Authenticate a user and obtain JWT tokens.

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

- Uses email-based authentication (not username)
- Failed attempts are tracked for account lockout
- Inactive or locked accounts cannot authenticate

---

### Refresh Token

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

- Refresh tokens are rotated on each use (old token is blacklisted)
- When refresh token expires, user must log in again
- Use this endpoint proactively before access token expires

---

### Verify Token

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

- Can verify either access or refresh tokens
- A 200 OK response indicates the token is valid
- Useful for checking token validity before making API calls

---

### Password Reset Request

Request a password reset email.

**URL**: `/api/accounts/password/reset/`

**Method**: `POST`

**Auth required**: No

**Permissions required**: None

**Request Body**:

```json
{
  "email": "user@example.com"
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "detail": "Password reset email has been sent."
}
```

**Notes**:

- Always returns success (even if email doesn't exist) for security
- Reset link is valid for 24 hours
- User receives email with reset URL containing uid and token

---

### Password Reset Confirm

Complete password reset with new password.

**URL**: `/api/accounts/password/reset/confirm/`

**Method**: `POST`

**Auth required**: No

**Permissions required**: None

**Request Body**:

```json
{
  "uid": "encoded-user-id",
  "token": "reset-token",
  "password": "NewSecurePassword123!"
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "detail": "Password has been reset successfully."
}
```

**Error Response**:

- **Code**: 400 BAD REQUEST
- **Content**:

```json
{
  "detail": "Invalid or expired token."
}
```

**Notes**:

- Token is single-use and expires after 24 hours
- Password must meet complexity requirements
- Confirmation email is sent after successful reset

---

### Password Change

Change password for authenticated user.

**URL**: `/api/accounts/password/change/`

**Method**: `POST`

**Auth required**: Yes

**Permissions required**: Authenticated user

**Request Headers**:

```
Authorization: Bearer <access_token>
```

**Request Body**:

```json
{
  "old_password": "CurrentPassword123!",
  "new_password": "NewSecurePassword456!"
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "detail": "Password changed successfully."
}
```

**Error Response**:

- **Code**: 400 BAD REQUEST
- **Content**:

```json
{
  "old_password": ["Incorrect current password."]
}
```

**Notes**:

- Requires current password for verification
- New password must meet complexity requirements
- Updates `last_password_change` timestamp
- Sends confirmation email to user

---

### Email Confirmation

Verify user's email address.

**URL**: `/api/accounts/email/confirm/<uid>/<token>/` (GET) or `/api/accounts/email/verify/` (POST)

**Method**: `GET` or `POST`

**Auth required**: No

**Permissions required**: None

**Request Body** (POST method):

```json
{
  "uid": "encoded-user-id",
  "token": "verification-token"
}
```

**Success Response**:

- **Code**: 200 OK
- **Content**:

```json
{
  "detail": "Email verified successfully."
}
```

**Error Response**:

- **Code**: 400 BAD REQUEST
- **Content**:

```json
{
  "detail": "Invalid or expired verification link."
}
```

**Notes**:

- Used after registration to verify email ownership
- Token expires after 24 hours
- Triggers welcome email upon successful verification

---

## Token Lifecycle

### Token Lifecycle Stages

1. **Issuance**: Tokens are issued upon successful login
2. **Usage**: Access token authenticates API requests
3. **Refresh**: Access token is refreshed before/after expiration
4. **Rotation**: Refresh tokens are rotated on use (old tokens blacklisted)
5. **Expiration**: Expired tokens are rejected; requires re-authentication

### Token Refresh Strategy

```typescript
// Recommended: Proactive refresh before expiration
const isTokenExpiringSoon = (token: string): boolean => {
  const payload = JSON.parse(atob(token.split('.')[1]));
  const expiresIn = payload.exp * 1000 - Date.now();
  return expiresIn < 60000; // Less than 1 minute
};

// Refresh before making API call if needed
if (isTokenExpiringSoon(accessToken)) {
  await refreshAccessToken();
}
```

### Token Storage Recommendations

| Storage Method | Access Token | Refresh Token | Security Level |
|---------------|--------------|---------------|----------------|
| **Memory** | Recommended | Not recommended | Highest |
| **LocalStorage** | Acceptable | Use with caution | Medium |
| **HttpOnly Cookie** | Best | Recommended | Highest |
| **SessionStorage** | Acceptable | Not recommended | Medium |

---

## Session Handling

### Session State Management

The frontend auth store manages session state:

```typescript
interface AuthState {
  access: string | null;      // Access token
  refresh: string | null;     // Refresh token
  user: IUser | null;         // Current user profile
  currentHospital: IHospital | null;  // Selected organization
}

// Check if authenticated
const isAuthenticated = computed(() => !!authStore.access);
```

### Session Persistence

- Sessions are persisted using Pinia persistence plugin
- State survives page reloads and browser restarts
- Logout clears all session data

### Multi-Tab Session Handling

When using multiple browser tabs:

1. Token updates in one tab are not automatically synced to others
2. Consider using `BroadcastChannel` API for cross-tab communication
3. Each tab should independently validate and refresh tokens

### Session Timeout Behavior

| Event | Action |
|-------|--------|
| Access token expires | Automatically refresh using refresh token |
| Refresh token expires | Redirect to login page |
| User logs out | Clear tokens and redirect to login |
| Network error during refresh | Logout and redirect to login |

---

## Password Management

### Password Policy

Passwords must meet the following requirements:

| Requirement | Description |
|-------------|-------------|
| **Minimum length** | 8 characters |
| **Uppercase** | At least one uppercase letter |
| **Lowercase** | At least one lowercase letter |
| **Number** | At least one digit |
| **Special character** | At least one of `!@#$%^&*(),.?":{}|<>` |

### Password Expiration

Passwords expire after 90 days (configurable). When expired:

1. User can still log in
2. `force_password_change` flag is set to `true`
3. Application should prompt for password change
4. Access is limited until password is updated

### Password Change Detection

```python
# Check if password change is required
if user.requires_password_change():
    # Redirect to password change page
    pass

# Check password age
from datetime import timedelta
from django.utils import timezone

if user.password_changed_at:
    age = timezone.now() - user.password_changed_at
    if age > timedelta(days=90):
        # Password has expired
        pass
```

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `TOKEN_ACCESS_LIFETIME_SECONDS` | Access token lifetime in seconds | `900` (15 min) |
| `TOKEN_REFRESH_LIFETIME_SECONDS` | Refresh token lifetime in seconds | `86400` (24 hr) |
| `APP_REQUIRE_EMAIL_VERIFICATION` | Require email verification | `True` |

### Django Settings

```python
# apps/backend/app/settings.py

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(seconds=900),   # 15 minutes
    'REFRESH_TOKEN_LIFETIME': timedelta(seconds=86400), # 24 hours
    'ROTATE_REFRESH_TOKENS': True,         # Issue new refresh token on refresh
    'BLACKLIST_AFTER_ROTATION': True,      # Blacklist old refresh tokens
}

# Password Security Settings
PASSWORD_EXPIRY_DAYS = 90
MAX_LOGIN_ATTEMPTS = 5
ACCOUNT_LOCKOUT_MINUTES = 30
PASSWORD_MIN_LENGTH = 8
TOKEN_EXPIRY_HOURS = 24
```

### REST Framework Configuration

```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}
```

---

## Frontend Integration

### Auth Store (Pinia)

```typescript
// stores/auth.ts
import { defineStore } from 'pinia';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    access: null as string | null,
    refresh: null as string | null,
    user: null as IUser | null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.access,
  },

  actions: {
    setTokenPairs(tokenPairs: ILoginResponse) {
      this.access = tokenPairs.access;
      this.refresh = tokenPairs.refresh;
    },

    logout() {
      this.access = null;
      this.refresh = null;
      this.user = null;
      const router = useRouter();
      router.push('/login');
    },

    async refreshAccessToken(): Promise<boolean> {
      if (!this.refresh) {
        this.logout();
        return false;
      }

      try {
        const response = await fetch('/api/token/refresh/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh: this.refresh }),
        });

        if (!response.ok) {
          this.logout();
          return false;
        }

        const data = await response.json();
        this.access = data.access;
        return true;
      } catch {
        this.logout();
        return false;
      }
    },
  },

  persist: true, // Enable state persistence
});
```

### Auth Composable

```typescript
// composables/useAuth.ts
export const useAuth = () => {
  const login = async (email: string, password: string) => {
    const response = await fetch('/api/login/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
      throw new Error('Invalid credentials');
    }

    const tokenPair = await response.json();
    const user = await getUserInfo(tokenPair.access);

    return { tokenPair, user };
  };

  const getUserInfo = async (token: string) => {
    const response = await fetch('/api/profile/', {
      headers: { Authorization: `Bearer ${token}` },
    });
    return response.json();
  };

  return { login, getUserInfo };
};
```

### Auth Middleware

```typescript
// middleware/auth.ts
export default defineNuxtRouteMiddleware((to, from) => {
  const authStore = useAuthStore();

  if (!authStore.isAuthenticated) {
    return navigateTo('/login');
  }
});

// Usage in pages:
definePageMeta({
  middleware: ['auth']
});
```

### Making Authenticated Requests

```typescript
// Include access token in API requests
const fetchData = async () => {
  const authStore = useAuthStore();

  const response = await fetch('/api/resource/', {
    headers: {
      'Authorization': `Bearer ${authStore.access}`,
      'Content-Type': 'application/json',
    },
  });

  if (response.status === 401) {
    // Token expired, try to refresh
    const refreshed = await authStore.refreshAccessToken();
    if (refreshed) {
      // Retry request with new token
      return fetchData();
    }
  }

  return response.json();
};
```

---

## Security Considerations

### Token Security

1. **Never expose tokens in URLs** - Use headers for authentication
2. **Use HTTPS in production** - Tokens are transmitted over the network
3. **Short access token lifetime** - Limits damage if token is compromised
4. **Token blacklisting** - Prevents reuse of rotated refresh tokens

### Account Security

1. **Account lockout** - Prevents brute force attacks (5 attempts, 30 min lockout)
2. **Password complexity** - Enforces strong password requirements
3. **Password expiration** - Forces periodic password changes (90 days)
4. **Audit logging** - All authentication events are logged

### CORS and CSRF Protection

```python
# Production settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

### Token Storage Security

```typescript
// AVOID: Storing tokens in easily accessible places
localStorage.setItem('access_token', token); // Vulnerable to XSS

// BETTER: Use memory for access tokens when possible
const authStore = useAuthStore();
authStore.access = token;

// BEST: Use HttpOnly cookies (requires backend support)
// Cookies are automatically included in requests
```

---

## Best Practices

### Authentication

1. **Implement token refresh** - Handle 401 responses by refreshing tokens
2. **Use interceptors** - Set up request/response interceptors for token handling
3. **Handle offline scenarios** - Queue requests when offline, retry on reconnect
4. **Graceful logout** - Clear all tokens and redirect to login on auth failures

### Password Handling

1. **Never log passwords** - Passwords are excluded from audit logs
2. **Use secure reset flow** - Time-limited, single-use reset tokens
3. **Notify on changes** - Send confirmation emails for password changes
4. **Rate limit attempts** - Prevent brute force attacks

### Session Management

1. **Validate on app init** - Check token validity when app loads
2. **Handle token expiration** - Implement automatic refresh logic
3. **Support concurrent sessions** - Users may be logged in on multiple devices
4. **Provide logout everywhere** - Allow users to invalidate all sessions

---

## Troubleshooting

### Common Issues

**401 Unauthorized on all requests:**
- Check if access token is expired
- Verify token is being sent in Authorization header
- Ensure token format is `Bearer <token>` (with space)

**Refresh token not working:**
- Refresh tokens are single-use; ensure you're using the latest one
- Check if refresh token has expired (default: 24 hours)
- Verify token hasn't been blacklisted

**Account locked:**
- Wait for lockout period to expire (default: 30 minutes)
- Admin can reset failed login attempts via Django admin

**Password reset link expired:**
- Reset tokens expire after 24 hours
- Request a new password reset email

**Email verification not working:**
- Check if `APP_REQUIRE_EMAIL_VERIFICATION=True`
- Ensure `APP_SEND_EMAILS_IN_DEV=True` in development
- Verify email configuration in `.env`

### Debug Tips

```python
# Check user authentication status
user = AppUser.objects.get(email="user@example.com")
print(f"Active: {user.is_active}")
print(f"Email verified: {user.email_verified}")
print(f"Locked: {user.is_account_locked()}")
print(f"Failed attempts: {user.failed_login_attempts}")
print(f"Locked until: {user.account_locked_until}")
```

```typescript
// Debug token in frontend
const debugToken = (token: string) => {
  const payload = JSON.parse(atob(token.split('.')[1]));
  console.log('Token payload:', payload);
  console.log('Expires:', new Date(payload.exp * 1000));
  console.log('Issued:', new Date(payload.iat * 1000));
};
```

### Token Inspection

```bash
# Decode JWT token (base64)
echo "eyJ0eXAiOiJKV1Q..." | cut -d. -f2 | base64 -d | jq
```

---

## Related Documentation

- [User Management](./user-management.md) - User accounts and profiles
- [Role-Based Access Control](./rbac.md) - Permissions and roles
- [Multi-Tenancy](./multi-tenancy.md) - Organizations and tenant isolation
- [Email System](./email-system.md) - Password reset and verification emails
- [Audit Logging](./audit-logging.md) - Authentication event tracking
- [API Reference: Authentication](../../apps/backend/app_users/docs/authentication.md) - Detailed API docs
- [API Reference: Users](../../apps/backend/app_users/docs/users.md) - User API endpoints
