# Feature Flags System

This document provides comprehensive documentation for the feature flags system implemented with django-waffle. Feature flags enable gradual feature rollouts, A/B testing, and instant feature toggling without deployments.

## Table of Contents

- [Overview](#overview)
- [Flag Types](#flag-types)
- [Backend Usage](#backend-usage)
- [Frontend Usage](#frontend-usage)
- [Admin Interface](#admin-interface)
- [Targeting Rules and Precedence](#targeting-rules-and-precedence)
- [Testing](#testing)
- [Flag Lifecycle and Cleanup](#flag-lifecycle-and-cleanup)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [API Reference](#api-reference)
- [Development Tools](#development-tools)
- [Related Documentation](#related-documentation)

## Overview

The feature flags system uses [django-waffle](https://waffle.readthedocs.io/) to provide:

- **Gradual Rollouts** - Release features to a percentage of users
- **User/Organization Targeting** - Enable features for specific users or organizations
- **A/B Testing** - Test different feature variants
- **Kill Switches** - Instantly disable features without deployment
- **Development Safety** - Merge incomplete features behind flags

### Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Admin UI      │────▶│   Django API    │────▶│   PostgreSQL    │
│   (Waffle)      │     │   (Waffle)      │     │   (Flag State)  │
└─────────────────┘     └────────┬────────┘     └─────────────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │   REST API      │
                        │ /api/feature-   │
                        │    flags/       │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │   Nuxt Frontend │
                        │ useFeatureFlags │
                        └─────────────────┘
```

## Flag Types

django-waffle provides three distinct flag types, each designed for different use cases:

### 1. Flags

**Best for:** User-specific feature enablement, percentage rollouts, and targeted releases.

Flags support sophisticated targeting:
- Enable for specific users
- Enable for specific groups
- Percentage-based rollouts
- Enable for authenticated users only
- Enable for staff members
- Enable for superusers
- Global enable/disable (everyone setting)

**Example Use Cases:**
- New dashboard for beta users
- Premium features for paying customers
- Experimental features for internal testing

### 2. Switches

**Best for:** Global on/off toggles that apply to all users equally.

Switches are simpler than Flags - they are either on or off for everyone. No user/group targeting.

**Example Use Cases:**
- Maintenance mode
- Emergency kill switches
- Global feature toggles

```python
from waffle import switch_is_active

if switch_is_active('maintenance_mode'):
    return Response({'error': 'System is under maintenance'}, status=503)
```

### 3. Samples

**Best for:** Random sampling, A/B testing where you need statistical distribution.

Samples are enabled for a percentage of requests (not users). Unlike Flag percentage rollouts, the same user may get different results on different requests.

**Example Use Cases:**
- A/B testing with random distribution
- Gradual feature introduction with random sampling
- Performance testing with subset of traffic

```python
from waffle import sample_is_active

if sample_is_active('ab_test_checkout_flow'):
    # Show variant A
    pass
else:
    # Show variant B (control)
    pass
```

## Backend Usage

### Basic Flag Checking

Use `org_flag_is_active()` for organization-aware flag checking:

```python
from feature_flags.utils import org_flag_is_active

class MyView(APIView):
    def get(self, request):
        if org_flag_is_active(request, 'new_dashboard'):
            # Return new dashboard data
            return Response({'version': 'v2', 'features': ['enhanced']})
        else:
            # Return original dashboard data
            return Response({'version': 'v1'})
```

### Checking Flags Without Request Context

For background tasks or contexts without a request object:

```python
from feature_flags.utils import flag_is_active_for_user

def process_user_data(user):
    if flag_is_active_for_user(user, 'enhanced_processing'):
        # Use enhanced processing
        pass
    else:
        # Use standard processing
        pass
```

### Getting All Flags

To retrieve all flags for a request context:

```python
from feature_flags.utils import get_all_flags_for_request

def get_feature_states(request):
    all_flags = get_all_flags_for_request(request)
    # Returns: {'new_dashboard': True, 'beta_feature': False, ...}
    return all_flags
```

### Gating Entire Endpoints

To block access to an endpoint based on a flag:

```python
from feature_flags.utils import org_flag_is_active

class BetaFeatureView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not org_flag_is_active(request, 'beta_access'):
            return Response(
                {'error': 'This feature is not yet available for your account.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Proceed with beta feature logic
        return Response({'message': 'Welcome to the beta!'})
```

### Checking Multiple Flags

When you need to check several flags at once:

```python
from feature_flags.utils import org_flag_is_active

class FeatureOverviewView(APIView):
    def get(self, request):
        feature_states = {
            'new_dashboard': org_flag_is_active(request, 'new_dashboard'),
            'advanced_analytics': org_flag_is_active(request, 'advanced_analytics'),
            'dark_mode': org_flag_is_active(request, 'dark_mode'),
        }

        available_features = [
            name for name, enabled in feature_states.items() if enabled
        ]

        return Response({
            'feature_states': feature_states,
            'available_features': available_features,
        })
```

### Using Waffle Template Tags (Django Templates)

If using server-rendered Django templates:

```html
{% load waffle_tags %}

{% flag "new_dashboard" %}
  <div class="new-dashboard">
    New Dashboard UI
  </div>
{% else %}
  <div class="old-dashboard">
    Classic Dashboard
  </div>
{% endflag %}
```

## Frontend Usage

### The `useFeatureFlags` Composable

The frontend uses a Nuxt composable for feature flag management:

```typescript
import { useFeatureFlags } from '~/composables/useFeatureFlags';

const { flags, loading, error, fetchFlags, isEnabled } = useFeatureFlags();
```

### TypeScript Interfaces

The composable exports several TypeScript interfaces for type-safe usage:

```typescript
import type {
  IFeatureFlag,
  IFeatureFlagsState,
  IUseFeatureFlagsReturn,
  IFeatureFlagsResponse,
  IFeatureFlagCheck,
} from '~/composables/useFeatureFlags';

// IFeatureFlag - Single feature flag from API
interface IFeatureFlag {
  name: string;      // Unique flag identifier
  is_active: boolean; // Whether flag is active
}

// IFeatureFlagsState - Internal composable state
interface IFeatureFlagsState {
  flags: Record<string, boolean>;
  loading: boolean;
  error: Error | null;
  lastFetchedAt: number | null;
}

// IUseFeatureFlagsReturn - Composable return type
interface IUseFeatureFlagsReturn {
  flags: ComputedRef<Record<string, boolean>>;
  loading: ComputedRef<boolean>;
  error: ComputedRef<Error | null>;
  fetchFlags: (forceRefresh?: boolean) => Promise<void>;
  isEnabled: (flagName: string) => boolean;
  areAllEnabled: (flagNames: string[]) => boolean;
  isAnyEnabled: (flagNames: string[]) => boolean;
  clearFlags: () => void;
}
```

### Basic Usage in Components

```vue
<script setup>
const { fetchFlags, isEnabled, loading, error } = useFeatureFlags();

// Fetch flags on component mount
onMounted(() => {
  fetchFlags();
});
</script>

<template>
  <div v-if="loading">Loading features...</div>
  <div v-else-if="error">Error loading features</div>
  <div v-else>
    <!-- Conditional rendering based on flag -->
    <NewDashboard v-if="isEnabled('new_dashboard')" />
    <ClassicDashboard v-else />

    <!-- Another feature -->
    <BetaFeatures v-if="isEnabled('beta_feature')" />
  </div>
</template>
```

### Composable API Reference

| Method | Description | Returns |
|--------|-------------|---------|
| `fetchFlags(forceRefresh?)` | Fetch flags from API. Cached for 5 minutes. | `Promise<void>` |
| `isEnabled(flagName)` | Check if a flag is enabled | `boolean` |
| `areAllEnabled(flagNames[])` | Check if ALL flags are enabled | `boolean` |
| `isAnyEnabled(flagNames[])` | Check if ANY flag is enabled | `boolean` |
| `clearFlags()` | Clear cached flags (use on logout) | `void` |
| `flags` | Computed ref with all flag states | `ComputedRef<Record<string, boolean>>` |
| `loading` | Computed ref for loading state | `ComputedRef<boolean>` |
| `error` | Computed ref for error state | `ComputedRef<Error \| null>` |

### Checking Multiple Flags

```typescript
const { areAllEnabled, isAnyEnabled } = useFeatureFlags();

// All must be enabled
if (areAllEnabled(['feature_a', 'feature_b', 'feature_c'])) {
  // All three features are enabled
}

// At least one must be enabled
if (isAnyEnabled(['beta_v1', 'beta_v2'])) {
  // At least one beta version is available
}
```

### Caching Behavior

The composable implements smart caching:

- **Cache Duration:** 5 minutes
- **Shared State:** All components share the same flag state via `useState`
- **Automatic Caching:** Subsequent calls within cache duration return cached data
- **Force Refresh:** Call `fetchFlags(true)` to bypass cache

```typescript
// Normal call - uses cache if available
await fetchFlags();

// Force refresh - always fetches from API
await fetchFlags(true);
```

### Clearing Flags on Logout

When users log out or switch organizations, clear the cached flags:

```typescript
const { clearFlags } = useFeatureFlags();

async function logout() {
  await authStore.logout();
  clearFlags(); // Clear feature flag cache
  navigateTo('/login');
}
```

## Admin Interface

### Accessing the Admin

Feature flags are managed through Django Admin:

1. Navigate to `http://localhost:8000/admin/`
2. Login with superuser credentials
3. Find "Waffle" section in the sidebar
4. Click on "Flags", "Switches", or "Samples"

### Creating a New Flag

1. Go to **Admin > Waffle > Flags**
2. Click **"Add Flag"**
3. Fill in the required fields:
   - **Name:** Unique identifier (e.g., `new_dashboard`)
   - **Everyone:** Yes/No/Unknown (global toggle)
   - **Percent:** 0-100 for percentage rollout
   - **Superusers/Staff:** Enable for privileged users
   - **Authenticated:** Enable for logged-in users only
   - **Note:** Description and metadata

### Targeting Configuration

| Field | Description |
|-------|-------------|
| **Everyone** | `Yes` = all users, `No` = no users, `Unknown` = use other rules |
| **Percent** | Percentage of users (0-100), consistent per user |
| **Superusers** | Enable for Django superusers |
| **Staff** | Enable for Django staff users |
| **Authenticated** | Require authentication |
| **Users** | Specific users to include |
| **Groups** | Django groups to include |

### Organization-Level Targeting

For organization-specific flags, use the **Note** field with special syntax:

```
org:<organization_id>:enabled
org:<organization_id>:disabled
```

**Example Note Field:**
```
Enable new dashboard for Acme Corp.
org:123:enabled
org:456:disabled
```

Or add organizations to Django Groups and target those groups.

## Targeting Rules and Precedence

When evaluating flags, the system follows this precedence order (highest to lowest):

1. **Organization-Level Override**
   - Explicit org targeting in flag notes
   - Organization membership in targeted groups

2. **User-Level Targeting** (waffle built-in)
   - User explicitly added to flag's users list
   - User belongs to a targeted group

3. **Percentage-Based Rollout** (waffle built-in)
   - Consistent hashing ensures same users always get same result
   - Based on user ID, not random per request

4. **Global Flag State** (everyone setting)
   - `everyone=Yes` enables for all
   - `everyone=No` disables for all
   - `everyone=Unknown` falls through to other rules

### Precedence Example

```
Flag: "new_dashboard"
- Everyone: Unknown
- Percent: 50%
- Users: [user_a, user_b]
- Note: "org:123:disabled"

Results:
- User from org 123     → FALSE (org override)
- user_a                → TRUE (explicit user)
- user_b                → TRUE (explicit user)
- Other users (50%)     → TRUE (percentage)
- Other users (50%)     → FALSE (percentage)
```

## Testing

### Backend Testing with `@override_flag`

django-waffle provides test decorators for easy flag mocking:

```python
from waffle.testutils import override_flag

class FeatureFlagTests(TestCase):

    @override_flag('new_dashboard', active=True)
    def test_new_dashboard_enabled(self):
        """Test behavior when new_dashboard flag is enabled."""
        response = self.client.get('/api/dashboard/')
        self.assertEqual(response.data['version'], 'v2')

    @override_flag('new_dashboard', active=False)
    def test_new_dashboard_disabled(self):
        """Test behavior when new_dashboard flag is disabled."""
        response = self.client.get('/api/dashboard/')
        self.assertEqual(response.data['version'], 'v1')
```

### Context Manager Usage

```python
from waffle.testutils import override_flag

def test_feature_toggle():
    with override_flag('beta_feature', active=True):
        # Feature is enabled within this block
        assert org_flag_is_active(request, 'beta_feature') is True

    # Outside the block, normal flag evaluation applies
```

### Testing Multiple Flags

```python
@override_flag('feature_a', active=True)
@override_flag('feature_b', active=False)
def test_combined_features(self):
    # feature_a is True, feature_b is False
    pass
```

### Frontend Testing

Mock the composable in your tests:

```typescript
// In your test file
import { vi } from 'vitest';

vi.mock('~/composables/useFeatureFlags', () => ({
  useFeatureFlags: () => ({
    flags: ref({ new_dashboard: true }),
    loading: ref(false),
    error: ref(null),
    fetchFlags: vi.fn(),
    isEnabled: (name: string) => name === 'new_dashboard',
    areAllEnabled: vi.fn(),
    isAnyEnabled: vi.fn(),
    clearFlags: vi.fn(),
  }),
}));
```

## Flag Lifecycle and Cleanup

### Flag States

1. **Development** - Flag created, feature being built
2. **Testing** - Flag enabled for QA/beta users
3. **Rollout** - Gradually increasing percentage
4. **General Availability** - 100% enabled
5. **Cleanup** - Flag removed, code cleaned up

### Creating a New Flag

1. Create flag in admin with `Everyone: No`
2. Add flag check to code
3. Deploy code
4. Enable flag for testing groups
5. Gradually roll out to users

### Removing a Flag (Cleanup Process)

When a feature is fully rolled out and stable:

1. **Verify Stability**
   - Flag at 100% for at least 2 weeks
   - No issues reported
   - Rollback not anticipated

2. **Remove Code References**
   ```python
   # Before (with flag)
   if org_flag_is_active(request, 'new_dashboard'):
       return new_dashboard_data()
   else:
       return old_dashboard_data()

   # After (flag removed)
   return new_dashboard_data()
   ```

3. **Remove Frontend References**
   ```vue
   <!-- Before -->
   <NewDashboard v-if="isEnabled('new_dashboard')" />
   <OldDashboard v-else />

   <!-- After -->
   <NewDashboard />
   ```

4. **Deploy Code Changes**

5. **Delete Flag from Admin**
   - Go to Admin > Waffle > Flags
   - Delete the flag

6. **Remove Old Code** (if applicable)
   - Delete old dashboard component
   - Remove unused imports

### Flag Naming Conventions

Use clear, descriptive names:

| Pattern | Example | Use Case |
|---------|---------|----------|
| `feature_name` | `new_dashboard` | New feature |
| `experiment_name` | `experiment_checkout_v2` | A/B test |
| `beta_name` | `beta_analytics` | Beta feature |
| `rollout_name` | `rollout_dark_mode` | Gradual rollout |
| `kill_name` | `kill_email_notifications` | Emergency switch |

## Best Practices

### DO

- **Use descriptive names:** `new_checkout_flow` not `flag1`
- **Document flags:** Use the Note field to describe purpose
- **Plan cleanup:** Set a removal date when creating flags
- **Test both states:** Always test enabled AND disabled paths
- **Use request context:** Always pass the request object
- **Cache flag states:** Frontend composable caches for 5 minutes
- **Log flag decisions:** For debugging and analytics

### DON'T

- **Avoid nested flags:** Don't check flags inside flag blocks
  ```python
  # Bad
  if flag_a:
      if flag_b:
          ...
  ```

- **Don't call without request:** This will raise an error
  ```python
  # Bad
  flag_is_active('my_flag')  # Missing request!

  # Good
  flag_is_active(request, 'my_flag')
  ```

- **Don't make flags permanent:** Clean up after rollout

- **Don't use for config:** Use Django settings for configuration

- **Avoid too many flags:** Each flag adds complexity

### Performance Considerations

- **Database queries:** Each `flag_is_active` call may hit DB
- **Use caching:** Waffle supports Redis caching
- **Batch flag checks:** Use `get_all_flags_for_request()` when checking multiple
- **Frontend caching:** Composable caches for 5 minutes by default

## Troubleshooting

### Common Issues

#### Flag Not Working

1. **Check flag exists:** Verify in admin
2. **Check flag name:** Names are case-sensitive
3. **Check targeting:** Review Everyone/Percent/Users settings
4. **Check request context:** Ensure request has authenticated user
5. **Check caching:** Clear browser cache or force refresh

#### API Returns Empty Flags

1. Verify user is authenticated
2. Check waffle migrations are applied
3. Verify flags exist in admin
4. Check `superusers=False` filter in `get_all_flags_for_request()`

#### Frontend Not Updating

1. Flags are cached for 5 minutes
2. Use `fetchFlags(true)` to force refresh
3. Call `clearFlags()` on logout

### Debug Logging

Enable debug logging for feature flags:

```python
# settings.py
LOGGING = {
    'loggers': {
        'feature_flags': {
            'level': 'DEBUG',
        },
        'waffle': {
            'level': 'DEBUG',
        },
    },
}
```

### Useful Admin Queries

```python
# Django shell
from waffle import get_waffle_flag_model

Flag = get_waffle_flag_model()

# List all flags
Flag.objects.all()

# Find specific flag
Flag.objects.get(name='new_dashboard')

# Check flag's users
flag.users.all()

# Check flag's groups
flag.groups.all()
```

## API Reference

### REST Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/feature-flags/` | GET | List all flags with their states |
| `/api/feature-flags/<flag_name>/` | GET | Check specific flag state |

### Response Format

**List Flags:**
```json
[
  {"name": "new_dashboard", "is_active": true},
  {"name": "beta_feature", "is_active": false}
]
```

**Check Flag:**
```json
{"name": "new_dashboard", "is_active": true}
```

## Development Tools

### Management Command: `setup_sample_flags`

A Django management command is available to create sample feature flags for development and testing:

```bash
# Create sample flags (idempotent - safe to run multiple times)
python manage.py setup_sample_flags

# Reset existing sample flags to default values
python manage.py setup_sample_flags --reset

# List all existing feature flags
python manage.py setup_sample_flags --list
```

**Sample Flags Created:**

| Flag Name | Description | Default State |
|-----------|-------------|---------------|
| `sample_feature` | Sample flag for testing | Enabled for everyone |
| `beta_access` | Beta feature access | Enabled for superusers/staff |
| `new_dashboard` | New dashboard UI | Rollout mode (0% initially) |
| `experimental_api` | Experimental API features | Disabled |
| `premium_features` | Premium user features | Enabled for authenticated users |

### Sample API Endpoints

The following sample endpoints demonstrate feature flag usage patterns:

| Endpoint | Description |
|----------|-------------|
| `/api/feature-flags/sample/` | Basic sample feature flag check |
| `/api/feature-flags/sample/conditional/` | Conditional endpoint based on flag state |
| `/api/feature-flags/sample/multi/` | Multiple flag check example |

These sample endpoints can be used for testing and as reference implementations.

## Related Documentation

- [django-waffle Documentation](https://waffle.readthedocs.io/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Nuxt 3 Composables](https://nuxt.com/docs/guide/directory-structure/composables)
