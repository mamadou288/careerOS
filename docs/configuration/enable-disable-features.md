# Enable/Disable Features

This document provides a comprehensive reference for enabling and disabling features in the Django + Nuxt Monorepo Starter. Features can be controlled at multiple levels: environment variables, Django settings, runtime feature flags, and frontend configuration.

## Table of Contents

- [Overview](#overview)
- [Feature Control Levels](#feature-control-levels)
- [Environment Variable Feature Toggles](#environment-variable-feature-toggles)
  - [Registration Features](#registration-features)
  - [Email Features](#email-features)
  - [Security Features](#security-features)
  - [Storage Features](#storage-features)
- [Backend App Features](#backend-app-features)
  - [Core Apps](#core-apps)
  - [Optional Apps](#optional-apps)
  - [Disabling Apps](#disabling-apps)
- [Runtime Feature Flags](#runtime-feature-flags)
  - [Creating Feature Flags](#creating-feature-flags)
  - [Managing Feature Flags](#managing-feature-flags)
- [Frontend Features](#frontend-features)
  - [Nuxt Layers](#nuxt-layers)
  - [Feature Components](#feature-components)
- [Feature Matrix](#feature-matrix)
- [Common Scenarios](#common-scenarios)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The monorepo provides multiple mechanisms for controlling feature availability:

| Control Level | Persistence | Restart Required | Use Case |
|--------------|-------------|------------------|----------|
| **Environment Variables** | `.env` file | Yes | Deployment-time configuration |
| **Django Settings** | `settings.py` | Yes | App-level feature inclusion |
| **Feature Flags** | Database | No | Runtime toggles, A/B testing |
| **Frontend Config** | `nuxt.config.ts` | Yes (dev server) | UI feature control |

---

## Feature Control Levels

### Level 1: Environment Variables

Environment variables provide the simplest way to toggle features. Changes require a service restart.

```bash
# Example: Toggle email verification
APP_REQUIRE_EMAIL_VERIFICATION=True  # Enabled
APP_REQUIRE_EMAIL_VERIFICATION=False # Disabled
```

### Level 2: Django Settings

Backend apps can be enabled/disabled by modifying `INSTALLED_APPS` in `settings.py`. This is useful for completely removing features from the application.

```python
# apps/backend/app/settings.py
INSTALLED_APPS = [
    # ... core apps ...
    'notifications',  # Comment out to disable notifications
]
```

### Level 3: Runtime Feature Flags

The django-waffle integration allows runtime feature toggling without code changes or restarts. Perfect for gradual rollouts and A/B testing.

```python
from waffle import flag_is_active

if flag_is_active(request, 'new_dashboard'):
    # Show new dashboard
```

### Level 4: Frontend Configuration

Frontend features are controlled through Nuxt configuration and layer system.

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  extends: [
    './layers/base',
    './layers/auth',
    // Comment out to disable demo features
    // './layers/demo',
  ],
});
```

---

## Environment Variable Feature Toggles

### Registration Features

Control how users can register for your application.

| Variable | Description | Default | Effect When `True` |
|----------|-------------|---------|-------------------|
| `APP_ALLOW_OPEN_REGISTRATION` | Allow public registration | `False` | Anyone can register |
| `APP_REQUIRE_INVITATION_TO_REGISTER` | Require invitation code | `True` | Registration requires valid invitation |
| `APP_REQUIRE_EMAIL_VERIFICATION` | Require email verification | `True` | Users must verify email before access |

#### Configuration Examples

**Open Registration (Public App):**
```bash
APP_ALLOW_OPEN_REGISTRATION=True
APP_REQUIRE_INVITATION_TO_REGISTER=False
APP_REQUIRE_EMAIL_VERIFICATION=True
```

**Invitation-Only (Private Beta):**
```bash
APP_ALLOW_OPEN_REGISTRATION=False
APP_REQUIRE_INVITATION_TO_REGISTER=True
APP_REQUIRE_EMAIL_VERIFICATION=True
```

**Development Mode (No Restrictions):**
```bash
APP_ALLOW_OPEN_REGISTRATION=True
APP_REQUIRE_INVITATION_TO_REGISTER=False
APP_REQUIRE_EMAIL_VERIFICATION=False
```

**Enterprise (Admin-Created Users Only):**
```bash
APP_ALLOW_OPEN_REGISTRATION=False
APP_REQUIRE_INVITATION_TO_REGISTER=True
APP_REQUIRE_EMAIL_VERIFICATION=False  # Admins pre-verify emails
```

---

### Email Features

Control email sending behavior.

| Variable | Description | Default | Effect When `True` |
|----------|-------------|---------|-------------------|
| `APP_SEND_EMAILS_IN_DEV` | Send real emails in development | `False` | Emails sent even in dev mode |
| `EMAIL_BACKEND` | Email backend class | Console | Determines how emails are sent |

#### Configuration Examples

**Development (Console Output):**
```bash
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
APP_SEND_EMAILS_IN_DEV=False
```
*Emails are printed to console, not actually sent.*

**Development (Real Emails via Test Service):**
```bash
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
APP_SEND_EMAILS_IN_DEV=True
EMAIL_HOST=smtp.mailtrap.io
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_mailtrap_user
EMAIL_HOST_PASSWORD=your_mailtrap_password
```
*Emails are sent to Mailtrap for testing.*

**Production:**
```bash
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your_sendgrid_api_key
```

---

### Security Features

Control security-related functionality.

| Variable | Description | Default | Effect |
|----------|-------------|---------|--------|
| `DEBUG` | Django debug mode | `True` | Enables detailed error pages |
| `API_RATE_LIMIT_PER_MINUTE` | API rate limiting | `100` | Requests per user per minute |
| `PERMISSION_CACHE_TIMEOUT` | Permission cache duration | `300` | Seconds to cache permissions |

#### Security Settings

| Setting | Location | Default | Description |
|---------|----------|---------|-------------|
| `PASSWORD_EXPIRY_DAYS` | `settings.py` | `90` | Days before password expires |
| `MAX_LOGIN_ATTEMPTS` | `settings.py` | `5` | Failed attempts before lockout |
| `ACCOUNT_LOCKOUT_MINUTES` | `settings.py` | `30` | Lockout duration |
| `PASSWORD_MIN_LENGTH` | `settings.py` | `8` | Minimum password length |

**To disable password expiration:**
```python
# apps/backend/app/settings.py
PASSWORD_EXPIRY_DAYS = 0  # 0 = never expires
```

**To disable account lockout:**
```python
# apps/backend/app/settings.py
MAX_LOGIN_ATTEMPTS = 0  # 0 = no lockout
```

---

### Storage Features

Control file storage backend.

| Variable | Description | Effect |
|----------|-------------|--------|
| `ENVIRONMENT` | Environment name | `local`/`development` = filesystem, others = S3 |
| `AWS_*` variables | S3 configuration | Required when using S3 storage |

**Local Storage (Development):**
```bash
ENVIRONMENT=local
# No AWS variables needed
```

**S3 Storage (Production):**
```bash
ENVIRONMENT=production
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket
AWS_S3_REGION_NAME=us-east-1
```

---

## Backend App Features

### Core Apps

These apps are required for the application to function:

| App | Purpose | Can Disable? |
|-----|---------|--------------|
| `core` | Base models, utilities, middleware | No |
| `app_users` | User authentication and management | No |
| `organizations` | Multi-tenancy support | No |

### Optional Apps

These apps can be disabled if their features are not needed:

| App | Purpose | Dependencies |
|-----|---------|--------------|
| `mails` | Email templating and sending | None |
| `files` | File attachments with versioning | None |
| `notifications` | In-app notifications | None |

### Disabling Apps

To disable an optional app:

1. **Comment out in `INSTALLED_APPS`:**
```python
# apps/backend/app/settings.py
INSTALLED_APPS = [
    # ... core apps ...
    'mails',
    'files',
    # 'notifications',  # Disabled
]
```

2. **Remove related middleware (if applicable):**
```python
MIDDLEWARE = [
    # ... other middleware ...
    # Remove any middleware from disabled apps
]
```

3. **Update URL configuration:**
```python
# apps/backend/app/urls.py
urlpatterns = [
    # ... other urls ...
    # Comment out URLs for disabled apps
    # path('api/notifications/', include('notifications.urls')),
]
```

4. **Run migrations:**
```bash
cd apps/backend
python manage.py migrate
```

#### Example: Disabling Notifications

```python
# settings.py - Comment out the app
INSTALLED_APPS = [
    # ...
    # 'notifications',  # Disabled
]

# urls.py - Comment out the URL
urlpatterns = [
    # ...
    # path('api/notifications/', include('notifications.urls')),
]
```

---

## Runtime Feature Flags

Runtime feature flags allow enabling/disabling features without code changes or restarts, using django-waffle.

### Creating Feature Flags

**Via Django Admin:**

1. Navigate to `/admin/waffle/flag/`
2. Click "Add Flag"
3. Configure the flag:
   - **Name**: Unique identifier (e.g., `new_checkout_flow`)
   - **Everyone**: `True` (all users), `False` (no users), or `None` (use other criteria)
   - **Percent**: Percentage of users (0-100)
   - **Superusers/Staff**: Always enable for these users
   - **Note**: Description of the flag's purpose

**Via Code (Migrations or Management Command):**

```python
from waffle.models import Flag

# Create a flag for beta users
Flag.objects.create(
    name='beta_dashboard',
    everyone=None,  # Use other criteria
    percent=10,     # 10% of users
    superusers=True,
    staff=True,
    note='New dashboard beta'
)
```

**Via Django Shell:**

```bash
python manage.py shell
```

```python
from waffle.models import Flag, Switch, Sample

# Boolean flag
Flag.objects.create(name='new_feature', everyone=True)

# Percentage rollout
Flag.objects.create(name='gradual_feature', percent=25)

# Global switch (non-user-specific)
Switch.objects.create(name='maintenance_mode', active=False)

# Random sampling
Sample.objects.create(name='show_survey', percent=5.0)
```

### Managing Feature Flags

**Enable for All Users:**
```python
flag = Flag.objects.get(name='new_feature')
flag.everyone = True
flag.save()
```

**Disable for All Users:**
```python
flag = Flag.objects.get(name='new_feature')
flag.everyone = False
flag.save()
```

**Gradual Rollout:**
```python
flag = Flag.objects.get(name='new_feature')
flag.everyone = None
flag.percent = 50  # 50% of users
flag.save()
```

**Enable for Specific Users:**
```python
from django.contrib.auth import get_user_model

flag = Flag.objects.get(name='beta_feature')
User = get_user_model()
user = User.objects.get(email='beta@example.com')
flag.users.add(user)
```

**Enable for Groups:**
```python
from django.contrib.auth.models import Group

flag = Flag.objects.get(name='premium_feature')
premium_group = Group.objects.get(name='premium_users')
flag.groups.add(premium_group)
```

### Checking Feature Flags

**In Views:**
```python
from waffle import flag_is_active

class DashboardView(APIView):
    def get(self, request):
        if flag_is_active(request, 'new_dashboard'):
            return self.get_new_dashboard()
        return self.get_legacy_dashboard()
```

**With Decorators:**
```python
from waffle.decorators import waffle_flag

@waffle_flag('beta_feature')
def beta_view(request):
    return render(request, 'beta.html')
```

**In Templates:**
```html
{% load waffle_tags %}

{% flag "new_header" %}
    <header class="new-header">New Header</header>
{% else %}
    <header class="old-header">Old Header</header>
{% endflag %}
```

**In Frontend (Vue):**
```vue
<template>
  <NewDashboard v-if="isEnabled('new_dashboard')" />
  <LegacyDashboard v-else />
</template>

<script setup lang="ts">
const { isEnabled } = useFeatureFlags();
</script>
```

---

## Frontend Features

### Nuxt Layers

The frontend uses a layered architecture. Layers can be enabled/disabled in `nuxt.config.ts`.

| Layer | Purpose | Required |
|-------|---------|----------|
| `base` | Core utilities and composables | Yes |
| `auth` | Authentication components and pages | Yes |
| `site` | Main site pages and layouts | Yes |
| `demo` | Demo/example components | No |

**Enable/Disable Layers:**

```typescript
// apps/frontend/nuxt.config.ts
export default defineNuxtConfig({
  extends: [
    './layers/base',    // Required
    './layers/auth',    // Required
    './layers/site',    // Required
    // './layers/demo', // Optional - comment out to disable
  ],
});
```

### Feature Components

Create feature-gated components in the frontend:

```vue
<!-- components/FeatureGate.vue -->
<template>
  <slot v-if="isActive" />
  <slot v-else name="fallback" />
</template>

<script setup lang="ts">
interface Props {
  feature: string;
}

const props = defineProps<Props>();
const { isEnabled } = useFeatureFlags();
const isActive = computed(() => isEnabled(props.feature));
</script>
```

**Usage:**
```vue
<FeatureGate feature="new_checkout">
  <NewCheckoutFlow />
  <template #fallback>
    <LegacyCheckoutFlow />
  </template>
</FeatureGate>
```

---

## Feature Matrix

Quick reference for all toggleable features:

| Feature | Control Method | Configuration | Default |
|---------|---------------|---------------|---------|
| **Open Registration** | Env var | `APP_ALLOW_OPEN_REGISTRATION` | `False` |
| **Invitation Required** | Env var | `APP_REQUIRE_INVITATION_TO_REGISTER` | `True` |
| **Email Verification** | Env var | `APP_REQUIRE_EMAIL_VERIFICATION` | `True` |
| **Development Emails** | Env var | `APP_SEND_EMAILS_IN_DEV` | `False` |
| **Debug Mode** | Env var | `DEBUG` | `True` |
| **S3 Storage** | Env var | `ENVIRONMENT` | `local` |
| **Notifications** | Settings | `INSTALLED_APPS` | Enabled |
| **File Attachments** | Settings | `INSTALLED_APPS` | Enabled |
| **Audit Logging** | Settings | `INSTALLED_APPS` | Enabled |
| **Custom Features** | Feature Flags | Django Admin | Per-flag |
| **Demo Layer** | Nuxt Config | `extends` | Enabled |

---

## Common Scenarios

### Scenario 1: Launch Private Beta

```bash
# .env
APP_ALLOW_OPEN_REGISTRATION=False
APP_REQUIRE_INVITATION_TO_REGISTER=True
APP_REQUIRE_EMAIL_VERIFICATION=True
```

```python
# Create beta feature flag
Flag.objects.create(
    name='beta_features',
    everyone=False,
    percent=100,  # All beta users get all beta features
    note='Beta program features'
)
```

### Scenario 2: Gradual Feature Rollout

```python
# Start at 10%
flag = Flag.objects.create(
    name='new_checkout',
    percent=10,
    superusers=True,  # Always enabled for superusers
    note='New checkout flow'
)

# Increase to 25%
flag.percent = 25
flag.save()

# Increase to 50%
flag.percent = 50
flag.save()

# Full rollout
flag.everyone = True
flag.save()
```

### Scenario 3: Emergency Feature Disable

```python
# Immediately disable feature for all users
flag = Flag.objects.get(name='problematic_feature')
flag.everyone = False
flag.save()
```

### Scenario 4: Enable Feature for Testing

```python
from django.contrib.auth import get_user_model

# Enable only for QA team
User = get_user_model()
flag = Flag.objects.get(name='new_feature')

qa_users = User.objects.filter(email__endswith='@qa.company.com')
flag.users.add(*qa_users)
```

### Scenario 5: Maintenance Mode

```python
from waffle.models import Switch

# Enable maintenance mode
switch = Switch.objects.get_or_create(
    name='maintenance_mode',
    defaults={'active': True, 'note': 'Site under maintenance'}
)[0]
switch.active = True
switch.save()

# Disable maintenance mode
switch.active = False
switch.save()
```

---

## Best Practices

### Feature Flag Naming

- Use **snake_case**: `new_checkout_flow`
- Be **descriptive**: `advanced_analytics_v2`
- Include **version** for A/B tests: `homepage_hero_2024`
- **Prefix by area**: `billing_new_invoice`, `dashboard_widgets`

### Feature Flag Lifecycle

1. **Create** - Document the flag's purpose
2. **Test** - Enable for internal users first
3. **Rollout** - Gradually increase percentage
4. **Monitor** - Watch for issues at each stage
5. **Complete** - Set `everyone=True` when stable
6. **Cleanup** - Remove flag after full adoption

### Environment-Specific Defaults

```python
# settings.py - Different defaults per environment
if ENVIRONMENT == 'production':
    REQUIRE_EMAIL_VERIFICATION = True
    ALLOW_OPEN_REGISTRATION = False
elif ENVIRONMENT == 'staging':
    REQUIRE_EMAIL_VERIFICATION = True
    ALLOW_OPEN_REGISTRATION = True
else:  # local/development
    REQUIRE_EMAIL_VERIFICATION = False
    ALLOW_OPEN_REGISTRATION = True
```

### Document Your Toggles

Maintain a feature toggle registry:

```markdown
# Feature Toggle Registry

| Toggle | Owner | Created | Status | Notes |
|--------|-------|---------|--------|-------|
| `new_dashboard` | @jane | 2024-01-15 | 50% rollout | Tracking metrics |
| `beta_analytics` | @john | 2024-01-10 | Internal only | In testing |
```

---

## Troubleshooting

### Feature Flag Not Taking Effect

1. **Check flag exists:**
```python
from waffle.models import Flag
Flag.objects.filter(name='my_flag').exists()
```

2. **Clear cache:**
```python
from django.core.cache import cache
cache.delete('waffle:flag:my_flag')
```

3. **Verify user meets criteria:**
```python
from waffle import flag_is_active
from django.test import RequestFactory

factory = RequestFactory()
request = factory.get('/')
request.user = user
print(flag_is_active(request, 'my_flag'))
```

### Environment Variable Not Applied

1. **Restart the service** - Env vars are loaded at startup
2. **Check `.env` syntax:**
```bash
# Correct
APP_FEATURE=True

# Incorrect
APP_FEATURE = True  # No spaces
APP_FEATURE="True"  # No quotes needed for boolean
```

3. **Verify in Django shell:**
```python
from django.conf import settings
print(settings.REQUIRE_EMAIL_VERIFICATION)
```

### App Not Disabled After Removal

1. **Clear cached imports:**
```bash
find . -name "*.pyc" -delete
find . -name "__pycache__" -delete
```

2. **Restart Django:**
```bash
make dev  # or restart your server
```

3. **Check for import errors:**
```python
# Remove references to disabled app in other apps
# Check urls.py, admin.py, and any imports
```

### Frontend Feature Not Toggling

1. **Refresh feature flags:**
```typescript
const { refresh } = useFeatureFlags();
await refresh();
```

2. **Check API response:**
```bash
curl -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/feature-flags/me/
```

3. **Verify flag name matches exactly** (case-sensitive)

---

## Related Documentation

- [Feature Flags](../features/feature-flags.md) - Detailed feature flag documentation
- [Configuration Guide](../getting-started/configuration.md) - Environment variables reference
- [Environment Variables](./environment-variables.md) - Complete env var reference
- [Backend Architecture](../architecture/backend.md) - Backend system overview
- [Frontend Layers](../frontend/layers-architecture.md) - Nuxt layers system
- [Multi-Tenancy](../features/multi-tenancy.md) - Organization-specific features
