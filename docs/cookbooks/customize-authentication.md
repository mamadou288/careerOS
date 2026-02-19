# Cookbook: Customize Authentication

This cookbook provides a comprehensive guide to customizing the authentication system in this monorepo template. Learn how to configure JWT tokens, password policies, account security, and extend authentication behavior for both backend and frontend.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Backend Configuration](#backend-configuration)
  - [JWT Token Settings](#jwt-token-settings)
  - [Password Policies](#password-policies)
  - [Account Lockout](#account-lockout)
  - [Email Verification](#email-verification)
- [Custom Authentication Views](#custom-authentication-views)
- [Extending the User Model](#extending-the-user-model)
- [Frontend Authentication](#frontend-authentication)
  - [Auth Store Customization](#auth-store-customization)
  - [Custom Middleware](#custom-middleware)
  - [Protected Routes](#protected-routes)
- [Social Authentication](#social-authentication)
- [Two-Factor Authentication](#two-factor-authentication)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

---

## Overview

The authentication system in this template includes:

- **JWT-based authentication** using `djangorestframework-simplejwt`
- **Email-based login** (no username required)
- **Password security policies** with complexity requirements
- **Account lockout protection** after failed login attempts
- **Email verification** for new accounts
- **Password reset** via email
- **Multi-tenant role-based access control** (RBAC)

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (Nuxt)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  Auth Store │  │  Auth Layer │  │  Route Middleware   │  │
│  │   (Pinia)   │  │ (composable)│  │  (auth protection)  │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└────────────────────────────┬────────────────────────────────┘
                             │ HTTP/JWT
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                      Backend (Django)                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ SimpleJWT   │  │  AppUser    │  │  Password Policies  │  │
│  │ (tokens)    │  │  (model)    │  │  & Security         │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Prerequisites

Before customizing authentication:

- Backend service running (`make dev` or `docker-compose up`)
- Understanding of JWT authentication concepts
- Familiarity with Django settings and DRF
- Basic knowledge of Nuxt/Vue state management

### Key Files Reference

| Purpose | File Location |
|---------|---------------|
| Django settings | `apps/backend/app/settings.py` |
| User model | `apps/backend/app_users/models/app_user.py` |
| Auth views | `apps/backend/app_users/views/auth_views.py` |
| Auth URLs | `apps/backend/app_users/urls/auth.py` |
| User serializers | `apps/backend/app_users/serializers/user_serializers.py` |
| Frontend auth store | `apps/frontend/layers/auth/stores/auth.ts` |
| Frontend auth middleware | `apps/frontend/layers/auth/middleware/auth.ts` |

---

## Backend Configuration

### JWT Token Settings

Configure JWT token lifetimes and behavior in `apps/backend/app/settings.py`:

```python
# apps/backend/app/settings.py

from datetime import timedelta
from decouple import config

SIMPLE_JWT = {
    # Access token lifetime (default: 15 minutes)
    'ACCESS_TOKEN_LIFETIME': timedelta(
        seconds=config('TOKEN_ACCESS_LIFETIME_SECONDS', default=900, cast=int)
    ),

    # Refresh token lifetime (default: 1 day)
    'REFRESH_TOKEN_LIFETIME': timedelta(
        seconds=config('TOKEN_REFRESH_LIFETIME_SECONDS', default=86400, cast=int)
    ),

    # Rotate refresh tokens on use (recommended for security)
    'ROTATE_REFRESH_TOKENS': True,

    # Blacklist old refresh tokens after rotation
    'BLACKLIST_AFTER_ROTATION': True,

    # Algorithm for token signing
    'ALGORITHM': 'HS256',

    # Token type in header
    'AUTH_HEADER_TYPES': ('Bearer',),

    # Custom claims
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',

    # Token refresh settings
    'UPDATE_LAST_LOGIN': True,
}
```

**Environment Variables:**

```bash
# .env
TOKEN_ACCESS_LIFETIME_SECONDS=900      # 15 minutes
TOKEN_REFRESH_LIFETIME_SECONDS=86400   # 24 hours
```

**Common Token Configurations:**

| Use Case | Access Token | Refresh Token |
|----------|--------------|---------------|
| High Security (Banking) | 5 min | 1 hour |
| Standard Web App | 15 min | 24 hours |
| Mobile App | 30 min | 7 days |
| Internal Tool | 1 hour | 30 days |

### Password Policies

Configure password requirements in `apps/backend/app/settings.py`:

```python
# apps/backend/app/settings.py

# Password policy settings
PASSWORD_EXPIRY_DAYS = 90           # Days before password expires
PASSWORD_MIN_LENGTH = 8             # Minimum password length
TOKEN_EXPIRY_HOURS = 24             # Password reset token expiry

# Django password validators
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': PASSWORD_MIN_LENGTH,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]
```

**Custom Password Validation in the User Manager:**

The `AppUserManager` includes built-in password validation:

```python
# apps/backend/app_users/models/app_user.py

class AppUserManager(BaseUserManager):
    PASSWORD_SPECIAL_CHARS = r'[!@#$%^&*(),.?":{}|<>]'
    PASSWORD_MIN_LENGTH = PASSWORD_MIN_LENGTH

    def validate_password(self, password):
        """Validate password complexity."""
        # Minimum length
        if len(password) < self.PASSWORD_MIN_LENGTH:
            raise ValidationError(
                f"Password must be at least {self.PASSWORD_MIN_LENGTH} characters long"
            )

        # Uppercase letter
        if not re.search(r'[A-Z]', password):
            raise ValidationError(
                "Password must contain at least one uppercase letter"
            )

        # Lowercase letter
        if not re.search(r'[a-z]', password):
            raise ValidationError(
                "Password must contain at least one lowercase letter"
            )

        # Number
        if not re.search(r'\d', password):
            raise ValidationError(
                "Password must contain at least one number"
            )

        # Special character
        if not re.search(self.PASSWORD_SPECIAL_CHARS, password):
            raise ValidationError(
                "Password must contain at least one special character"
            )
```

**Customizing Password Requirements:**

To modify password requirements, update the `AppUserManager`:

```python
# apps/backend/app_users/models/app_user.py

class AppUserManager(BaseUserManager):
    # Add or remove special characters
    PASSWORD_SPECIAL_CHARS = r'[!@#$%^&*(),.?":{}|<>_\-+=]'

    # Increase minimum length
    PASSWORD_MIN_LENGTH = 12

    def validate_password(self, password):
        """Custom password validation."""
        if len(password) < self.PASSWORD_MIN_LENGTH:
            raise ValidationError(
                f"Password must be at least {self.PASSWORD_MIN_LENGTH} characters long"
            )

        # Example: Require at least 2 numbers
        if len(re.findall(r'\d', password)) < 2:
            raise ValidationError(
                "Password must contain at least two numbers"
            )

        # Example: Disallow common patterns
        common_patterns = ['123', 'abc', 'qwerty', 'password']
        for pattern in common_patterns:
            if pattern.lower() in password.lower():
                raise ValidationError(
                    f"Password cannot contain common patterns like '{pattern}'"
                )

        # ... rest of validation
```

### Account Lockout

Configure account lockout settings:

```python
# apps/backend/app/settings.py

MAX_LOGIN_ATTEMPTS = 5              # Failed attempts before lockout
ACCOUNT_LOCKOUT_MINUTES = 30        # Lockout duration
```

**How Account Lockout Works:**

The `AppUser` model tracks failed login attempts:

```python
# apps/backend/app_users/models/app_user.py

class AppUser(AbstractUser):
    # Security fields
    failed_login_attempts = models.IntegerField(default=0)
    last_failed_login = models.DateTimeField(null=True, blank=True)
    account_locked_until = models.DateTimeField(null=True, blank=True)

    def record_failed_login(self):
        """Record a failed login attempt."""
        self.failed_login_attempts += 1
        self.last_failed_login = timezone.now()

        # Lock account after MAX_LOGIN_ATTEMPTS
        if self.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
            self.account_locked_until = timezone.now() + timezone.timedelta(
                minutes=ACCOUNT_LOCKOUT_MINUTES
            )

        self.save(update_fields=[
            'failed_login_attempts',
            'last_failed_login',
            'account_locked_until'
        ])

    def reset_failed_login_attempts(self):
        """Reset after successful login."""
        self.failed_login_attempts = 0
        self.last_failed_login = None
        self.account_locked_until = None
        self.save(update_fields=[
            'failed_login_attempts',
            'last_failed_login',
            'account_locked_until'
        ])

    def is_account_locked(self):
        """Check if account is currently locked."""
        return (
            self.account_locked_until is not None and
            self.account_locked_until > timezone.now()
        )
```

**Custom Login View with Lockout:**

```python
# apps/backend/app_users/views/custom_auth_views.py

from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.response import Response
from rest_framework import status


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom login view with account lockout handling."""

    def post(self, request, *args, **kwargs):
        email = request.data.get('email')

        if email:
            try:
                user = AppUser.objects.get(email=email.lower())

                # Check if account is locked
                if user.is_account_locked():
                    return Response(
                        {
                            'detail': 'Account is temporarily locked due to too many failed login attempts.',
                            'locked_until': user.account_locked_until.isoformat()
                        },
                        status=status.HTTP_403_FORBIDDEN
                    )
            except AppUser.DoesNotExist:
                pass

        # Proceed with normal authentication
        response = super().post(request, *args, **kwargs)

        if response.status_code == 200:
            # Reset failed attempts on successful login
            try:
                user = AppUser.objects.get(email=email.lower())
                user.reset_failed_login_attempts()
            except AppUser.DoesNotExist:
                pass
        elif response.status_code == 401:
            # Record failed attempt
            try:
                user = AppUser.objects.get(email=email.lower())
                user.record_failed_login()
            except AppUser.DoesNotExist:
                pass

        return response
```

### Email Verification

Configure email verification settings:

```python
# apps/backend/app/settings.py

# Require email verification for new accounts
APP_REQUIRE_EMAIL_VERIFICATION = config(
    'APP_REQUIRE_EMAIL_VERIFICATION',
    default=True,
    cast=bool
)

# Require invitation to register
APP_REQUIRE_INVITATION_TO_REGISTER = config(
    'APP_REQUIRE_INVITATION_TO_REGISTER',
    default=True,
    cast=bool
)

# Frontend URL for verification links
FRONTEND_URL = config('FRONTEND_URL', default='http://localhost:3000')
```

**Email Verification Flow:**

1. User registers or is invited
2. Verification email is sent with unique token
3. User clicks link to verify email
4. Backend validates token and marks email as verified

```python
# apps/backend/app_users/views/auth_views.py

class EmailConfirmationAPIView(APIView):
    """Confirm a user's email address."""
    permission_classes = [AllowAny]

    def get(self, request, uid, token):
        try:
            # Decode the user ID
            user_id = force_str(urlsafe_base64_decode(uid))
            user = AppUser.objects.get(pk=user_id)

            # Check if the token is valid
            if default_token_generator.check_token(user, token):
                if not user.email_verified:
                    user.email_verified = True
                    user.save()

                    # Send welcome email
                    email_service = SimpleEmailService()
                    email_service.send_welcome_email(user=user)

                    return Response(
                        {"detail": "Email verified successfully."},
                        status=status.HTTP_200_OK
                    )
                else:
                    return Response(
                        {"detail": "Email already verified."},
                        status=status.HTTP_200_OK
                    )
            else:
                return Response(
                    {"detail": "Invalid or expired verification link."},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except (TypeError, ValueError, OverflowError, AppUser.DoesNotExist):
            return Response(
                {"detail": "Invalid verification link."},
                status=status.HTTP_400_BAD_REQUEST
            )
```

---

## Custom Authentication Views

### Adding Custom Login Response Data

Extend the token response to include user information:

```python
# apps/backend/app_users/serializers/token_serializers.py

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom token serializer that includes user data."""

    def validate(self, attrs):
        data = super().validate(attrs)

        # Add user information to the response
        user = self.user
        data['user'] = {
            'id': str(user.id),
            'email': user.email,
            'email_verified': user.email_verified,
            'is_active': user.is_active,
        }

        # Add profile information if available
        if hasattr(user, 'profile') and user.profile:
            data['user']['profile'] = {
                'first_name': user.profile.first_name,
                'last_name': user.profile.last_name,
                'title': user.profile.title,
            }

        # Add organizations
        organizations = user.get_organizations()
        data['organizations'] = [
            {
                'id': str(org.id),
                'name': org.name,
                'slug': org.slug,
            }
            for org in organizations
        ]

        return data
```

Register the custom serializer:

```python
# apps/backend/app_users/views/token_views.py

from rest_framework_simplejwt.views import TokenObtainPairView
from app_users.serializers.token_serializers import CustomTokenObtainPairSerializer


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
```

Update URLs:

```python
# apps/backend/app/urls.py

from app_users.views.token_views import CustomTokenObtainPairView

urlpatterns = [
    # ...
    path('api/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    # ...
]
```

### Adding Login Audit Logging

```python
# apps/backend/app_users/views/auth_views.py

import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


class AuditedTokenObtainPairView(TokenObtainPairView):
    """Token view with audit logging."""

    def post(self, request, *args, **kwargs):
        email = request.data.get('email', 'unknown')
        ip_address = self.get_client_ip(request)

        response = super().post(request, *args, **kwargs)

        if response.status_code == 200:
            logger.info(
                f"Successful login for {email} from {ip_address}",
                extra={
                    'email': email,
                    'ip_address': ip_address,
                    'event': 'login_success'
                }
            )

            # Update user's last active timestamp
            try:
                user = AppUser.objects.get(email=email.lower())
                user.update_last_active()
            except AppUser.DoesNotExist:
                pass
        else:
            logger.warning(
                f"Failed login attempt for {email} from {ip_address}",
                extra={
                    'email': email,
                    'ip_address': ip_address,
                    'event': 'login_failure'
                }
            )

        return response

    def get_client_ip(self, request):
        """Extract client IP from request headers."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')
```

---

## Extending the User Model

### Adding Custom Fields

To add custom fields to the user model:

```python
# apps/backend/app_users/models/app_user.py

@auditlog.register(exclude_fields=['password', 'password_reset_token'])
class AppUser(AbstractUser):
    # ... existing fields ...

    # Add custom fields
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="User's phone number"
    )
    timezone = models.CharField(
        max_length=50,
        default='UTC',
        help_text="User's preferred timezone"
    )
    language = models.CharField(
        max_length=10,
        default='en',
        help_text="User's preferred language"
    )
    two_factor_enabled = models.BooleanField(
        default=False,
        help_text="Whether 2FA is enabled"
    )
    last_login_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP address of last login"
    )
```

Create and run migrations:

```bash
cd apps/backend
python manage.py makemigrations app_users --name add_custom_user_fields
python manage.py migrate
```

### Extending User Serializers

Update serializers to include new fields:

```python
# apps/backend/app_users/serializers/user_serializers.py

class AppUserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(read_only=True)
    user_roles = serializers.SerializerMethodField()

    class Meta:
        model = AppUser
        fields = [
            'id', 'email', 'is_active', 'email_verified', 'last_active',
            'profile', 'user_roles',
            # Add new fields
            'phone_number', 'timezone', 'language', 'two_factor_enabled'
        ]
        read_only_fields = ['id', 'last_active', 'email_verified']


class AppUserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user settings."""

    class Meta:
        model = AppUser
        fields = ['phone_number', 'timezone', 'language']

    def validate_timezone(self, value):
        """Validate timezone is valid."""
        import pytz
        if value not in pytz.all_timezones:
            raise serializers.ValidationError("Invalid timezone")
        return value
```

---

## Frontend Authentication

### Auth Store Customization

The auth store manages authentication state in the frontend:

```typescript
// apps/frontend/layers/auth/stores/auth.ts

import { defineStore } from "pinia";
import type { ILoginResponse, IUser, IOrganization } from "../types/IUsers";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    access: null as string | null,
    refresh: null as string | null,
    user: null as IUser | null,
    currentOrganization: null as IOrganization | null,
    // Add custom state
    lastActivity: null as Date | null,
    sessionTimeout: 30 * 60 * 1000, // 30 minutes
  }),

  getters: {
    isAuthenticated: (state) => !!state.access,

    // Add custom getters
    isSessionExpired: (state) => {
      if (!state.lastActivity) return false;
      const now = new Date().getTime();
      const lastActive = new Date(state.lastActivity).getTime();
      return now - lastActive > state.sessionTimeout;
    },

    userFullName: (state) => {
      if (!state.user?.profile) return state.user?.email;
      const { first_name, last_name } = state.user.profile;
      if (first_name && last_name) return `${first_name} ${last_name}`;
      return first_name || state.user.email;
    },
  },

  actions: {
    setTokenPairs(tokenPairs: ILoginResponse) {
      this.access = tokenPairs.access;
      this.refresh = tokenPairs.refresh;
      this.updateLastActivity();
    },

    updateLastActivity() {
      this.lastActivity = new Date();
    },

    async refreshAccessToken(): Promise<boolean> {
      if (!this.refresh) {
        this.logout();
        return false;
      }

      try {
        const response = await fetch("/api/token/refresh/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh: this.refresh }),
        });

        if (response.status === 401 || response.status === 403) {
          this.logout();
          return false;
        }

        if (!response.ok) {
          this.logout();
          return false;
        }

        const data = await response.json();

        if (data.access) {
          this.access = data.access;
          // Update refresh token if rotated
          if (data.refresh) {
            this.refresh = data.refresh;
          }
          this.updateLastActivity();
          return true;
        }

        this.logout();
        return false;
      } catch (error) {
        console.error("Token refresh failed:", error);
        this.logout();
        return false;
      }
    },

    logout() {
      this.access = null;
      this.refresh = null;
      this.user = null;
      this.currentOrganization = null;
      this.lastActivity = null;

      const router = useRouter();
      router.push("/login");
    },

    // Check session and refresh if needed
    async checkSession(): Promise<boolean> {
      if (!this.isAuthenticated) return false;

      if (this.isSessionExpired) {
        return await this.refreshAccessToken();
      }

      this.updateLastActivity();
      return true;
    },
  },

  persist: {
    storage: persistedState.localStorage,
    paths: ["access", "refresh", "user", "currentOrganization"],
  },
});
```

### Custom Middleware

Create middleware for session management:

```typescript
// apps/frontend/layers/auth/middleware/session.ts

/**
 * Session Middleware
 *
 * Checks session validity and refreshes tokens if needed.
 */
export default defineNuxtRouteMiddleware(async (to, from) => {
  const authStore = useAuthStore();

  // Skip for public routes
  const publicRoutes = ["/login", "/register", "/forgot-password"];
  if (publicRoutes.includes(to.path)) {
    return;
  }

  // Check if authenticated
  if (!authStore.isAuthenticated) {
    return navigateTo("/login");
  }

  // Check session validity
  const sessionValid = await authStore.checkSession();
  if (!sessionValid) {
    return navigateTo("/login");
  }
});
```

Create middleware for email verification:

```typescript
// apps/frontend/layers/auth/middleware/verified.ts

/**
 * Email Verification Middleware
 *
 * Redirects unverified users to verification page.
 */
export default defineNuxtRouteMiddleware((to, from) => {
  const authStore = useAuthStore();

  if (!authStore.isAuthenticated) {
    return navigateTo("/login");
  }

  // Check if email is verified
  if (!authStore.user?.email_verified) {
    if (to.path !== "/verify-email") {
      return navigateTo("/verify-email");
    }
  }
});
```

### Protected Routes

Apply middleware to pages:

```vue
<!-- apps/frontend/pages/dashboard.vue -->
<script setup lang="ts">
definePageMeta({
  middleware: ["auth", "verified"],
});

const authStore = useAuthStore();
const user = computed(() => authStore.user);
</script>

<template>
  <div>
    <h1>Welcome, {{ authStore.userFullName }}</h1>
    <!-- Dashboard content -->
  </div>
</template>
```

---

## Social Authentication

### Adding OAuth Providers

To add social authentication (e.g., Google, GitHub):

1. **Install dependencies:**

```bash
pip install django-allauth
```

2. **Configure settings:**

```python
# apps/backend/app/settings.py

INSTALLED_APPS = [
    # ... existing apps
    'django.contrib.sites',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    'allauth.socialaccount.providers.github',
]

SITE_ID = 1

# Allauth settings
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_AUTHENTICATION_METHOD = 'email'

SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
    },
    'github': {
        'SCOPE': ['user:email'],
    },
}
```

3. **Create callback views:**

```python
# apps/backend/app_users/views/social_auth_views.py

from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.github.views import GitHubOAuth2Adapter
from dj_rest_auth.registration.views import SocialLoginView


class GoogleLogin(SocialLoginView):
    adapter_class = GoogleOAuth2Adapter


class GitHubLogin(SocialLoginView):
    adapter_class = GitHubOAuth2Adapter
```

---

## Two-Factor Authentication

### Basic 2FA Implementation

1. **Install dependencies:**

```bash
pip install django-otp qrcode
```

2. **Add 2FA fields to user model:**

```python
# apps/backend/app_users/models/app_user.py

class AppUser(AbstractUser):
    # ... existing fields ...

    two_factor_enabled = models.BooleanField(default=False)
    two_factor_secret = models.CharField(max_length=32, blank=True, null=True)
    backup_codes = models.JSONField(default=list, blank=True)
```

3. **Create 2FA setup views:**

```python
# apps/backend/app_users/views/two_factor_views.py

import pyotp
import qrcode
from io import BytesIO
from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


class TwoFactorSetupAPIView(APIView):
    """Setup 2FA for user."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Generate QR code for 2FA setup."""
        user = request.user

        # Generate secret if not exists
        if not user.two_factor_secret:
            user.two_factor_secret = pyotp.random_base32()
            user.save(update_fields=['two_factor_secret'])

        # Generate provisioning URI
        totp = pyotp.TOTP(user.two_factor_secret)
        provisioning_uri = totp.provisioning_uri(
            name=user.email,
            issuer_name="YourApp"
        )

        return Response({
            'secret': user.two_factor_secret,
            'provisioning_uri': provisioning_uri,
        })

    def post(self, request):
        """Verify and enable 2FA."""
        user = request.user
        code = request.data.get('code')

        if not code:
            return Response(
                {'error': 'Verification code is required'},
                status=400
            )

        totp = pyotp.TOTP(user.two_factor_secret)
        if totp.verify(code):
            user.two_factor_enabled = True
            user.save(update_fields=['two_factor_enabled'])
            return Response({'status': '2FA enabled successfully'})

        return Response(
            {'error': 'Invalid verification code'},
            status=400
        )
```

---

## Best Practices

### Security Best Practices

1. **Token Storage**
   - Store tokens in HttpOnly cookies or secure storage
   - Never expose tokens in URLs or logs
   - Clear tokens on logout

2. **Password Security**
   - Enforce strong password policies
   - Hash passwords using Django's default (PBKDF2)
   - Never log or expose passwords

3. **Session Management**
   - Use short-lived access tokens
   - Implement token refresh rotation
   - Invalidate tokens on password change

4. **Rate Limiting**
   - Limit login attempts per IP
   - Implement exponential backoff
   - Use CAPTCHA after multiple failures

### Implementation Best Practices

1. **Error Messages**
   - Don't reveal whether email exists
   - Use generic error messages for security
   - Log detailed errors server-side only

2. **Email Verification**
   - Always verify email for new accounts
   - Use time-limited tokens
   - Resend verification with rate limiting

3. **Password Reset**
   - Use secure, time-limited tokens
   - Invalidate token after use
   - Send confirmation email after reset

4. **Audit Logging**
   - Log all authentication events
   - Track IP addresses and user agents
   - Store logs securely

---

## Troubleshooting

### Common Issues

#### 1. "Token is invalid or expired"

**Problem**: Access token rejected.

**Solutions**:
1. Check token lifetime configuration
2. Verify token refresh is working
3. Check server time synchronization

```python
# Debug token in Django shell
from rest_framework_simplejwt.tokens import AccessToken
token = AccessToken("your-token-here")
print(token.payload)
print(token.lifetime)
```

#### 2. Account Locked Out

**Problem**: User cannot log in due to lockout.

**Solution**: Reset lockout via Django admin or shell:

```python
from app_users.models import AppUser
user = AppUser.objects.get(email='user@example.com')
user.reset_failed_login_attempts()
```

#### 3. Email Verification Not Working

**Problem**: Verification emails not being sent or links not working.

**Solutions**:
1. Check email configuration in settings
2. Verify FRONTEND_URL is correct
3. Check token expiry settings

```python
# Debug verification token
from django.contrib.auth.tokens import default_token_generator
from app_users.models import AppUser

user = AppUser.objects.get(email='user@example.com')
token = default_token_generator.make_token(user)
is_valid = default_token_generator.check_token(user, token)
print(f"Token valid: {is_valid}")
```

#### 4. Password Validation Failing

**Problem**: Valid passwords being rejected.

**Solution**: Check password validator configuration:

```python
# Test password validation
from django.contrib.auth.password_validation import validate_password
from app_users.models import AppUser

try:
    validate_password("TestPassword123!", AppUser())
    print("Password is valid")
except Exception as e:
    print(f"Password validation failed: {e}")
```

#### 5. Frontend Not Persisting Auth State

**Problem**: User logged out on page refresh.

**Solutions**:
1. Check Pinia persist configuration
2. Verify localStorage access
3. Check for hydration issues in SSR

```typescript
// Debug auth store
const authStore = useAuthStore();
console.log("Access token:", authStore.access);
console.log("Is authenticated:", authStore.isAuthenticated);
```

---

## Related Documentation

- [Authentication API](../../apps/backend/app_users/docs/authentication.md) - API endpoints reference
- [RBAC System](../features/rbac.md) - Role-Based Access Control
- [Backend Architecture](../architecture/backend.md) - Backend overview
- [Frontend Architecture](../architecture/frontend.md) - Frontend overview
- [Add New API Endpoint](./add-new-api-endpoint.md) - Creating custom endpoints
