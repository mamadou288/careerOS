# Feature Flags

This document covers the feature flag system for managing feature rollouts, A/B testing, and gradual feature releases using django-waffle.

## Table of Contents

- [Overview](#overview)
- [Core Concepts](#core-concepts)
- [Flag Types](#flag-types)
- [Architecture](#architecture)
- [API Endpoints](#api-endpoints)
- [Backend Usage](#backend-usage)
- [Frontend Integration](#frontend-integration)
- [Configuration](#configuration)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The feature flag system provides dynamic control over feature visibility and behavior. Key features include:

- **Dynamic feature toggling** - Enable/disable features without code deployments
- **Gradual rollouts** - Release features to a percentage of users
- **User targeting** - Enable features for specific users or groups
- **A/B testing** - Test different feature variants with user segments
- **Multi-tenant support** - Organization-specific feature configurations
- **Real-time updates** - Changes take effect immediately without restarts

The system is built on django-waffle with custom extensions for multi-tenant organization support.

---

## Core Concepts

### Flags

Flags are boolean switches that control whether a feature is enabled or disabled.

| Attribute | Description |
|-----------|-------------|
| `name` | Unique identifier for the flag (e.g., `new_dashboard`) |
| `everyone` | If set, applies to all users (True = on, False = off, None = use other criteria) |
| `percent` | Percentage of users for whom the flag is active (0-100) |
| `superusers` | If True, always active for superusers |
| `staff` | If True, always active for staff users |
| `authenticated` | If True, only applies to authenticated users |
| `note` | Description of the flag's purpose |

### Switches

Switches are simple on/off toggles that apply globally (not user-specific).

| Attribute | Description |
|-----------|-------------|
| `name` | Unique identifier for the switch |
| `active` | Whether the switch is currently on |
| `note` | Description of the switch's purpose |

### Samples

Samples are probabilistic flags that activate for a random percentage of requests.

| Attribute | Description |
|-----------|-------------|
| `name` | Unique identifier for the sample |
| `percent` | Percentage of requests for which this is active (0.0-100.0) |
| `note` | Description of the sample's purpose |

---

## Flag Types

The system supports different flag types for various use cases:

### Boolean Flags

Simple on/off flags for feature visibility:

```python
# Check if feature is enabled
if flag_is_active(request, 'new_dashboard'):
    # Show new dashboard
    pass
```

### Percentage Rollouts

Gradually release features to a percentage of users:

```python
# In Django Admin or via code
Flag.objects.create(
    name='new_checkout_flow',
    percent=25,  # 25% of users
    note='Gradual rollout of new checkout experience'
)
```

### User-Targeted Flags

Enable features for specific users or groups:

```python
# Enable for specific users
flag = Flag.objects.get(name='beta_features')
flag.users.add(user)

# Enable for specific groups
flag.groups.add(beta_testers_group)
```

### Organization-Scoped Flags (Custom)

Enable features for specific organizations in a multi-tenant setup:

```python
# Custom organization flag check
if organization_flag_is_active('advanced_analytics', organization):
    # Show advanced analytics for this organization
    pass
```

---

## Architecture

### Data Model

```
┌──────────────────┐       ┌──────────────────┐
│      Flag        │       │     Switch       │
│                  │       │                  │
│ - name           │       │ - name           │
│ - everyone       │       │ - active         │
│ - percent        │       │ - note           │
│ - superusers     │       │                  │
│ - staff          │       └──────────────────┘
│ - authenticated  │
│ - note           │       ┌──────────────────┐
│                  │       │     Sample       │
│ - users (M2M)    │       │                  │
│ - groups (M2M)   │       │ - name           │
└──────────────────┘       │ - percent        │
                           │ - note           │
                           └──────────────────┘
```

### Flag Resolution Flow

```
Request with User
       │
       ▼
┌─────────────────────────────────────────┐
│ 1. Check if 'everyone' is set           │
│    → True = active, False = inactive    │
└────────────────┬────────────────────────┘
                 │ None
                 ▼
┌─────────────────────────────────────────┐
│ 2. Check superusers flag                │
│    → If True and user.is_superuser      │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ 3. Check staff flag                     │
│    → If True and user.is_staff          │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ 4. Check user-specific assignment       │
│    → If user in flag.users              │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ 5. Check group membership               │
│    → If any user.groups in flag.groups  │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│ 6. Check percentage rollout             │
│    → Consistent hashing by user ID      │
└────────────────┬────────────────────────┘
                 │
                 ▼
            Flag Result
```

---

## API Endpoints

### List Feature Flags

Retrieve all available feature flags.

**URL**: `/api/feature-flags/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: `view_feature_flags` or superuser

**Success Response**:

```json
{
  "count": 3,
  "results": [
    {
      "name": "new_dashboard",
      "is_active": true,
      "description": "New dashboard experience"
    },
    {
      "name": "beta_analytics",
      "is_active": false,
      "description": "Advanced analytics features"
    }
  ]
}
```

### Check Flag Status

Check if a specific flag is active for the current user.

**URL**: `/api/feature-flags/:name/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: Authenticated user

**Success Response**:

```json
{
  "name": "new_dashboard",
  "is_active": true
}
```

### Get User Flags

Get all active flags for the current user.

**URL**: `/api/feature-flags/me/`

**Method**: `GET`

**Auth required**: Yes

**Permissions required**: Authenticated user

**Success Response**:

```json
{
  "flags": {
    "new_dashboard": true,
    "beta_analytics": false,
    "advanced_reporting": true
  }
}
```

### Update Flag (Admin)

Update a feature flag configuration.

**URL**: `/api/feature-flags/:name/`

**Method**: `PATCH`

**Auth required**: Yes

**Permissions required**: `manage_feature_flags`

**Request Body**:

```json
{
  "everyone": true,
  "note": "Enabled for all users after successful beta"
}
```

**Success Response**:

```json
{
  "name": "new_dashboard",
  "everyone": true,
  "percent": null,
  "note": "Enabled for all users after successful beta",
  "is_active": true
}
```

---

## Backend Usage

### Checking Flags in Views

Use the `flag_is_active` function to check flag status:

```python
from waffle import flag_is_active

class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if flag_is_active(request, 'new_dashboard'):
            return Response(self.get_new_dashboard_data())
        return Response(self.get_legacy_dashboard_data())
```

### Using Decorators

Restrict view access based on flag status:

```python
from waffle.decorators import waffle_flag

@waffle_flag('beta_features')
def beta_feature_view(request):
    """Only accessible when 'beta_features' flag is active."""
    return render(request, 'beta_feature.html')

# With fallback
@waffle_flag('beta_features', redirect_to='feature_unavailable')
def beta_feature_view(request):
    return render(request, 'beta_feature.html')
```

### Using Switches

Switches are for global on/off toggles:

```python
from waffle import switch_is_active

def maintenance_middleware(get_response):
    def middleware(request):
        if switch_is_active('maintenance_mode'):
            return HttpResponse('Site under maintenance', status=503)
        return get_response(request)
    return middleware
```

### Using Samples

Samples are for probabilistic features:

```python
from waffle import sample_is_active

def process_request(request):
    if sample_is_active('show_survey'):
        # 10% of requests will see the survey
        context['show_survey'] = True
```

### Creating Flags Programmatically

```python
from waffle.models import Flag, Switch, Sample

# Create a flag
flag = Flag.objects.create(
    name='new_checkout',
    everyone=None,  # Use other criteria
    percent=10,     # 10% rollout
    superusers=True,  # Always on for superusers
    note='New checkout flow experiment'
)

# Add specific users
flag.users.add(user1, user2)

# Add groups
flag.groups.add(beta_testers)

# Create a switch
switch = Switch.objects.create(
    name='maintenance_mode',
    active=False,
    note='Enable to put site in maintenance mode'
)

# Create a sample
sample = Sample.objects.create(
    name='show_feedback_prompt',
    percent=5.0,  # 5% of requests
    note='Random feedback survey prompt'
)
```

### Organization-Specific Flags

For multi-tenant feature flags:

```python
from feature_flags.models import OrganizationFlag

def check_org_flag(organization, flag_name):
    """Check if a flag is enabled for an organization."""
    try:
        org_flag = OrganizationFlag.objects.get(
            organization=organization,
            flag__name=flag_name
        )
        return org_flag.is_active
    except OrganizationFlag.DoesNotExist:
        # Fall back to global flag
        return Flag.objects.filter(
            name=flag_name,
            everyone=True
        ).exists()

# Usage in views
class AnalyticsView(APIView):
    def get(self, request):
        if check_org_flag(request.organization, 'advanced_analytics'):
            return Response(self.get_advanced_analytics())
        return Response(self.get_basic_analytics())
```

### Using in Templates

```html
{% load waffle_tags %}

{% flag "new_header" %}
    <header class="new-header">
        <!-- New header design -->
    </header>
{% else %}
    <header class="legacy-header">
        <!-- Legacy header design -->
    </header>
{% endflag %}

{% switch "maintenance_banner" %}
    <div class="alert alert-warning">
        Scheduled maintenance tonight at midnight.
    </div>
{% endswitch %}
```

---

## Frontend Integration

### Fetching Flag Status

```typescript
// composables/useFeatureFlags.ts
export const useFeatureFlags = () => {
  const authStore = useAuthStore();
  const flags = ref<Record<string, boolean>>({});
  const loading = ref(true);

  const fetchFlags = async () => {
    try {
      const response = await fetch('/api/feature-flags/me/', {
        headers: {
          'Authorization': `Bearer ${authStore.access}`,
          'Organization-ID': authStore.currentOrganization?.id,
        },
      });
      const data = await response.json();
      flags.value = data.flags;
    } finally {
      loading.value = false;
    }
  };

  const isEnabled = (flagName: string): boolean => {
    return flags.value[flagName] ?? false;
  };

  onMounted(fetchFlags);

  return { flags, loading, isEnabled, refresh: fetchFlags };
};
```

### Conditional Rendering

```vue
<template>
  <div>
    <!-- Feature flag controlled content -->
    <NewDashboard v-if="isEnabled('new_dashboard')" />
    <LegacyDashboard v-else />

    <!-- Loading state -->
    <LoadingSpinner v-if="flagsLoading" />

    <!-- Alternative: Using v-show for performance -->
    <BetaFeatures v-show="isEnabled('beta_features')" />
  </div>
</template>

<script setup lang="ts">
const { isEnabled, loading: flagsLoading } = useFeatureFlags();
</script>
```

### Feature Flag Component

```vue
<!-- components/FeatureFlag.vue -->
<template>
  <slot v-if="isActive" />
  <slot v-else name="fallback" />
</template>

<script setup lang="ts">
interface Props {
  name: string;
  fallbackEnabled?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  fallbackEnabled: true,
});

const { isEnabled } = useFeatureFlags();
const isActive = computed(() => isEnabled(props.name));
</script>

<!-- Usage -->
<FeatureFlag name="new_checkout">
  <NewCheckoutFlow />
  <template #fallback>
    <LegacyCheckoutFlow />
  </template>
</FeatureFlag>
```

### Caching Flag Values

```typescript
// plugins/featureFlags.ts
export default defineNuxtPlugin(async (nuxtApp) => {
  const authStore = useAuthStore();

  // Fetch flags on app initialization
  if (authStore.isAuthenticated) {
    const response = await fetch('/api/feature-flags/me/', {
      headers: {
        'Authorization': `Bearer ${authStore.access}`,
      },
    });
    const data = await response.json();

    // Store in Pinia for reactive access
    const flagStore = useFlagStore();
    flagStore.setFlags(data.flags);
  }
});
```

### Refreshing Flags

```typescript
// Refresh flags periodically or on navigation
const { refresh } = useFeatureFlags();

// Refresh on route change
router.afterEach(() => {
  refresh();
});

// Refresh periodically (e.g., every 5 minutes)
setInterval(refresh, 5 * 60 * 1000);
```

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `WAFFLE_CREATE_MISSING_FLAGS` | Auto-create flags when checked | `False` |
| `WAFFLE_FLAG_DEFAULT` | Default value for missing flags | `False` |
| `WAFFLE_SWITCH_DEFAULT` | Default value for missing switches | `False` |
| `WAFFLE_SAMPLE_DEFAULT` | Default value for missing samples | `False` |
| `WAFFLE_CACHE_PREFIX` | Cache key prefix | `waffle:` |
| `WAFFLE_CACHE_TIMEOUT` | Cache timeout in seconds | `300` |

### Django Settings

```python
# apps/backend/app/settings.py

INSTALLED_APPS = [
    ...
    'waffle',
    'feature_flags',  # Custom app for multi-tenant support
]

# Waffle configuration
WAFFLE_CREATE_MISSING_FLAGS = False  # Don't auto-create in production
WAFFLE_FLAG_DEFAULT = False  # Default to disabled
WAFFLE_SWITCH_DEFAULT = False
WAFFLE_SAMPLE_DEFAULT = False

# Caching
WAFFLE_CACHE_PREFIX = 'waffle:'
WAFFLE_CACHE_TIMEOUT = 300  # 5 minutes

# Custom settings
WAFFLE_FLAG_MODEL = 'waffle.Flag'  # Use default or custom model
WAFFLE_SWITCH_MODEL = 'waffle.Switch'
WAFFLE_SAMPLE_MODEL = 'waffle.Sample'
```

### Cache Configuration

```python
# Use Redis for flag caching
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://localhost:6379/1',
    }
}

# Waffle will use the default cache
```

### Creating Default Flags via Migrations

```python
# feature_flags/migrations/0002_create_default_flags.py
from django.db import migrations

def create_default_flags(apps, schema_editor):
    Flag = apps.get_model('waffle', 'Flag')

    flags = [
        {
            'name': 'new_dashboard',
            'everyone': False,
            'superusers': True,
            'note': 'New dashboard experience'
        },
        {
            'name': 'beta_features',
            'everyone': False,
            'percent': 0,
            'note': 'Beta features for early adopters'
        },
        {
            'name': 'advanced_analytics',
            'everyone': False,
            'staff': True,
            'note': 'Advanced analytics module'
        },
    ]

    for flag_data in flags:
        Flag.objects.get_or_create(
            name=flag_data['name'],
            defaults=flag_data
        )

class Migration(migrations.Migration):
    dependencies = [
        ('waffle', '0004_update_everyone_nullbooleanfield'),
        ('feature_flags', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_default_flags),
    ]
```

---

## Best Practices

### Flag Naming Conventions

1. **Use snake_case** - Consistent naming (e.g., `new_checkout_flow`)
2. **Be descriptive** - Name should indicate what the flag controls
3. **Include version** - For A/B tests: `checkout_v2`, `header_redesign_2024`
4. **Prefix by feature area** - `billing_new_invoice`, `dashboard_widgets`

### Flag Lifecycle Management

1. **Document purpose** - Always add a meaningful note
2. **Set expiration dates** - Plan to remove temporary flags
3. **Clean up old flags** - Remove flags after full rollout
4. **Track in issue tracker** - Link flags to issues/stories

### Gradual Rollout Strategy

```python
# Recommended rollout stages
ROLLOUT_STAGES = {
    'internal': 0,      # Just team members
    'beta': 10,         # 10% of users
    'early_access': 25, # 25% of users
    'general': 50,      # 50% of users
    'full': 100,        # All users
}

# Rollout example
def rollout_feature(flag_name, stage):
    flag = Flag.objects.get(name=flag_name)
    if stage == 'internal':
        flag.staff = True
        flag.superusers = True
        flag.everyone = False
    else:
        flag.percent = ROLLOUT_STAGES[stage]
    flag.save()
```

### Testing with Feature Flags

```python
# tests/test_feature_flags.py
from waffle.testutils import override_flag

class TestNewDashboard(TestCase):

    @override_flag('new_dashboard', active=True)
    def test_new_dashboard_enabled(self):
        response = self.client.get('/dashboard/')
        self.assertContains(response, 'New Dashboard')

    @override_flag('new_dashboard', active=False)
    def test_legacy_dashboard_when_flag_disabled(self):
        response = self.client.get('/dashboard/')
        self.assertContains(response, 'Legacy Dashboard')

# Using context manager
def test_feature_toggle(self):
    with override_flag('new_feature', active=True):
        # Flag is active in this block
        pass
```

### Security Considerations

1. **Don't expose all flags** - Only return flags relevant to the current user
2. **Validate permissions** - Require appropriate permissions to modify flags
3. **Audit changes** - Log all flag modifications
4. **Review flag access** - Periodically review who can modify flags

---

## Troubleshooting

### Common Issues

**Flag not taking effect:**
- Check if the flag exists in the database
- Verify the flag name matches exactly (case-sensitive)
- Clear the cache: `cache.delete('waffle:flag:flag_name')`
- Ensure middleware is properly configured

**Percentage rollout not working as expected:**
- Percentage is based on consistent user ID hashing
- Same user always gets the same result
- Verify user is authenticated

**Flag changes not reflecting immediately:**
- Check cache timeout settings
- Clear cache after flag updates
- Verify cache backend is working

**Organization flags not applying:**
- Ensure Organization-ID header is set
- Check organization flag model configuration
- Verify user has access to the organization

### Debug Commands

```python
# Check flag status in Django shell
from waffle.models import Flag
from waffle import flag_is_active

# List all flags
for flag in Flag.objects.all():
    print(f"{flag.name}: everyone={flag.everyone}, percent={flag.percent}")

# Check flag for specific user
from django.contrib.auth import get_user_model
User = get_user_model()
user = User.objects.get(email="user@example.com")

# Simulate flag check (requires mock request)
from django.test import RequestFactory
factory = RequestFactory()
request = factory.get('/')
request.user = user
print(f"new_dashboard active: {flag_is_active(request, 'new_dashboard')}")
```

### Clear Flag Cache

```python
from django.core.cache import cache

# Clear specific flag
cache.delete('waffle:flag:new_dashboard')

# Clear all waffle cache (if using prefix)
from django.core.cache import caches
cache = caches['default']
keys = cache.keys('waffle:*')
cache.delete_many(keys)
```

### Logging Flag Decisions

```python
# settings.py
LOGGING = {
    'loggers': {
        'waffle': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
```

### Testing Flag Configuration

```bash
# Django management command to list flags
python manage.py shell -c "
from waffle.models import Flag, Switch, Sample
print('Flags:')
for f in Flag.objects.all():
    print(f'  {f.name}: everyone={f.everyone}, percent={f.percent}')
print('Switches:')
for s in Switch.objects.all():
    print(f'  {s.name}: active={s.active}')
print('Samples:')
for s in Sample.objects.all():
    print(f'  {s.name}: percent={s.percent}')
"
```

---

## Related Documentation

- [User Management](./user-management.md) - User accounts and profiles
- [Authentication](./authentication.md) - JWT authentication system
- [Role-Based Access Control](./rbac.md) - Permissions and roles
- [Multi-Tenancy](./multi-tenancy.md) - Organizations and tenant isolation
- [Environment Variables](../configuration/environment-variables.md) - Feature flag configuration
- [Configuration Guide](../getting-started/configuration.md) - General configuration
- [Backend Architecture](../architecture/backend.md) - Backend system overview
