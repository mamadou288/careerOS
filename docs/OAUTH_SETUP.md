# OAuth Setup Guide

This guide covers setting up OAuth social authentication for Google, GitHub, and Microsoft providers in the Django backend.

## Overview

The application uses [django-allauth](https://django-allauth.readthedocs.io/) and [dj-rest-auth](https://dj-rest-auth.readthedocs.io/) to provide OAuth authentication. OAuth allows users to sign up and log in using their existing social accounts, reducing friction and improving the user experience.

### How It Works

1. User clicks a social login button (e.g., "Continue with Google")
2. Browser redirects to the backend OAuth endpoint (`/dj-rest-auth/google/`)
3. Backend redirects to the provider's authorization page
4. User authorizes the application
5. Provider redirects back to the callback URL with an authorization code
6. Backend exchanges the code for user data
7. Backend creates or links the user account
8. Backend returns JWT tokens for authentication

### Callback URLs

Each OAuth provider requires a callback URL to be configured. The format is:

```
http://localhost:8000/accounts/<provider>/login/callback/
```

For production, replace `localhost:8000` with your domain:

```
https://yourdomain.com/accounts/<provider>/login/callback/
```

**Provider-specific callback URLs:**

| Provider   | Development Callback URL                                    | Production Callback URL                                          |
|------------|-------------------------------------------------------------|------------------------------------------------------------------|
| Google     | `http://localhost:8000/accounts/google/login/callback/`     | `https://yourdomain.com/accounts/google/login/callback/`        |
| GitHub     | `http://localhost:8000/accounts/github/login/callback/`     | `https://yourdomain.com/accounts/github/login/callback/`        |
| Microsoft  | `http://localhost:8000/accounts/microsoft/login/callback/`  | `https://yourdomain.com/accounts/microsoft/login/callback/`     |

---

## Google OAuth Setup

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **Select a project** → **New Project**
3. Enter a project name and click **Create**
4. Select the new project from the project dropdown

### Step 2: Configure the OAuth Consent Screen

1. In the left sidebar, navigate to **APIs & Services** → **OAuth consent screen**
2. Select **External** user type (or **Internal** if using Google Workspace)
3. Click **Create**
4. Fill in the required fields:
   - **App name**: Your application name
   - **User support email**: Your email address
   - **Developer contact information**: Your email address
5. Click **Save and Continue**
6. On the **Scopes** page, click **Add or Remove Scopes**
7. Select these scopes:
   - `openid`
   - `email`
   - `profile`
8. Click **Update** then **Save and Continue**
9. On the **Test users** page, add your test email addresses (for development)
10. Click **Save and Continue**, then **Back to Dashboard**

### Step 3: Create OAuth Credentials

1. Navigate to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Select **Web application** as the application type
4. Enter a name for your client (e.g., "OAuth Web Client")
5. Under **Authorized JavaScript origins**, add:
   - `http://localhost:8000` (development)
   - `https://yourdomain.com` (production)
6. Under **Authorized redirect URIs**, add:
   - `http://localhost:8000/accounts/google/login/callback/` (development)
   - `https://yourdomain.com/accounts/google/login/callback/` (production)
7. Click **Create**
8. Copy the **Client ID** and **Client Secret**

### Step 4: Store Credentials

Save the credentials securely:

```bash
# Add to your environment variables
export GOOGLE_OAUTH_CLIENT_ID="your-google-client-id"
export GOOGLE_OAUTH_CLIENT_SECRET="your-google-client-secret"
```

---

## GitHub OAuth Setup

### Step 1: Register a New OAuth Application

1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Click **OAuth Apps** in the left sidebar
3. Click **New OAuth App**
4. Fill in the application details:
   - **Application name**: Your application name
   - **Homepage URL**: `http://localhost:3000` (development) or your production URL
   - **Application description**: Brief description of your app
   - **Authorization callback URL**: `http://localhost:8000/accounts/github/login/callback/`
5. Click **Register application**

### Step 2: Get Client Credentials

1. After registration, you'll see your **Client ID**
2. Click **Generate a new client secret**
3. Copy the **Client Secret** immediately (it won't be shown again)

### Step 3: Store Credentials

Save the credentials securely:

```bash
# Add to your environment variables
export GITHUB_OAUTH_CLIENT_ID="your-github-client-id"
export GITHUB_OAUTH_CLIENT_SECRET="your-github-client-secret"
```

### Step 4: Update for Production

When deploying to production:

1. Go back to [GitHub Developer Settings](https://github.com/settings/developers)
2. Click on your OAuth app
3. Update the **Homepage URL** and **Authorization callback URL** with your production domain
4. Or create a separate OAuth app for production

---

## Microsoft OAuth Setup

### Step 1: Register an Application in Azure

1. Go to [Azure Portal - App registrations](https://portal.azure.com/#blade/Microsoft_AAD_RegisteredApps/ApplicationsListBlade)
2. Click **New registration**
3. Fill in the application details:
   - **Name**: Your application name
   - **Supported account types**: Select one:
     - **Accounts in any organizational directory and personal Microsoft accounts** (most common)
     - **Accounts in any organizational directory** (work/school accounts only)
     - **Personal Microsoft accounts only**
   - **Redirect URI**:
     - Platform: **Web**
     - URI: `http://localhost:8000/accounts/microsoft/login/callback/`
4. Click **Register**

### Step 2: Get Application (Client) ID

1. After registration, you'll be on the app's **Overview** page
2. Copy the **Application (client) ID** - this is your Client ID

### Step 3: Create a Client Secret

1. In the left sidebar, click **Certificates & secrets**
2. Click **New client secret**
3. Add a description and select an expiration period
4. Click **Add**
5. Copy the **Value** immediately (it won't be shown again) - this is your Client Secret

### Step 4: Configure API Permissions

1. In the left sidebar, click **API permissions**
2. Click **Add a permission**
3. Select **Microsoft Graph**
4. Select **Delegated permissions**
5. Add these permissions:
   - `openid`
   - `email`
   - `profile`
   - `User.Read`
6. Click **Add permissions**
7. Click **Grant admin consent** (if you have admin rights)

### Step 5: Store Credentials

Save the credentials securely:

```bash
# Add to your environment variables
export MICROSOFT_OAUTH_CLIENT_ID="your-microsoft-client-id"
export MICROSOFT_OAUTH_CLIENT_SECRET="your-microsoft-client-secret"
```

### Step 6: Update for Production

When deploying to production:

1. Go back to your app in Azure Portal
2. Navigate to **Authentication**
3. Add the production redirect URI: `https://yourdomain.com/accounts/microsoft/login/callback/`

---

## Creating SocialApp Instances

After obtaining OAuth credentials from each provider, you need to create SocialApp instances in Django to store these credentials.

### Option 1: Using the Management Command (Recommended)

Run the management command to create SocialApp instances:

```bash
cd apps/backend

# Create SocialApps with placeholder credentials
python manage.py setup_oauth_providers

# Or create/update with environment variable credentials
export GOOGLE_OAUTH_CLIENT_ID="your-client-id"
export GOOGLE_OAUTH_CLIENT_SECRET="your-client-secret"
# ... set other environment variables ...

python manage.py setup_oauth_providers --force
```

The `--force` flag updates existing SocialApps with credentials from environment variables.

### Option 2: Using Django Admin

1. Start the Django development server:
   ```bash
   cd apps/backend
   python manage.py runserver
   ```

2. Navigate to Django Admin: `http://localhost:8000/admin/`

3. Log in with your superuser credentials

4. Navigate to **Social accounts** → **Social applications**

5. Click **Add Social Application**

6. For each provider (Google, GitHub, Microsoft):
   - **Provider**: Select the provider from dropdown
   - **Name**: Enter a friendly name (e.g., "Google")
   - **Client ID**: Paste the client ID from the provider
   - **Secret key**: Paste the client secret from the provider
   - **Sites**: Select your site (usually "localhost:8000" for development)
   - Click **Save**

### Option 3: Using Django Shell

```python
from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site

# Get the site
site = Site.objects.get(id=1)

# Create Google SocialApp
google_app = SocialApp.objects.create(
    provider='google',
    name='Google',
    client_id='your-google-client-id',
    secret='your-google-client-secret'
)
google_app.sites.add(site)

# Create GitHub SocialApp
github_app = SocialApp.objects.create(
    provider='github',
    name='GitHub',
    client_id='your-github-client-id',
    secret='your-github-client-secret'
)
github_app.sites.add(site)

# Create Microsoft SocialApp
microsoft_app = SocialApp.objects.create(
    provider='microsoft',
    name='Microsoft',
    client_id='your-microsoft-client-id',
    secret='your-microsoft-client-secret'
)
microsoft_app.sites.add(site)
```

---

## Account Linking

The application automatically links OAuth accounts to existing users with matching email addresses. This means:

- If a user registered with `user@example.com` via email/password
- And later logs in with Google using the same email
- They will be linked to the same user account (no duplicate created)

This behavior is controlled by these settings in `settings.py`:

```python
# Auto-connect OAuth to existing accounts with matching email
SOCIALACCOUNT_EMAIL_AUTHENTICATION = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True
```

---

## Adding New Providers

To add support for a new OAuth provider (e.g., Apple, Facebook, Twitter):

### Step 1: Add Provider to INSTALLED_APPS

In `apps/backend/app/settings.py`, add the provider app:

```python
INSTALLED_APPS = [
    # ... existing apps ...
    'allauth.socialaccount.providers.apple',  # Example: Apple
    'allauth.socialaccount.providers.facebook',  # Example: Facebook
    'allauth.socialaccount.providers.twitter',  # Example: Twitter
]
```

See the [django-allauth providers documentation](https://django-allauth.readthedocs.io/en/latest/socialaccount/providers/index.html) for the full list of supported providers.

### Step 2: Configure Provider Settings (if needed)

Some providers require additional settings. Add to `settings.py`:

```python
SOCIALACCOUNT_PROVIDERS = {
    # ... existing providers ...
    'apple': {
        'APP': {
            'client_id': 'your-apple-client-id',
            'secret': 'your-apple-secret',
            'key': 'your-apple-key-id',
            'certificate_key': '''-----BEGIN PRIVATE KEY-----
            ...
            -----END PRIVATE KEY-----''',
        }
    },
    'facebook': {
        'METHOD': 'oauth2',
        'SDK_URL': '//connect.facebook.net/{locale}/sdk.js',
        'SCOPE': ['email', 'public_profile'],
        'AUTH_PARAMS': {'auth_type': 'reauthenticate'},
        'INIT_PARAMS': {'cookie': True},
        'FIELDS': [
            'id',
            'first_name',
            'last_name',
            'name',
            'email',
        ],
        'EXCHANGE_TOKEN': True,
        'VERIFIED_EMAIL': False,
        'VERSION': 'v13.0',
    },
}
```

### Step 3: Create the OAuth Endpoint

Add a new view in `apps/backend/app/urls.py`:

```python
from dj_rest_auth.registration.views import SocialLoginView
from allauth.socialaccount.providers.apple.views import AppleOAuth2Adapter
from allauth.socialaccount.providers.facebook.views import FacebookOAuth2Adapter

class AppleLogin(SocialLoginRedirectView):
    adapter_class = AppleOAuth2Adapter

class FacebookLogin(SocialLoginRedirectView):
    adapter_class = FacebookOAuth2Adapter

urlpatterns = [
    # ... existing patterns ...
    path('dj-rest-auth/apple/', AppleLogin.as_view(), name='apple_login'),
    path('dj-rest-auth/facebook/', FacebookLogin.as_view(), name='facebook_login'),
]
```

### Step 4: Add to Management Command (Optional)

Update `apps/backend/app_users/management/commands/setup_oauth_providers.py`:

```python
OAUTH_PROVIDERS = [
    # ... existing providers ...
    {
        'provider': 'apple',
        'name': 'Apple',
        'client_id_env': 'APPLE_OAUTH_CLIENT_ID',
        'secret_env': 'APPLE_OAUTH_CLIENT_SECRET',
    },
    {
        'provider': 'facebook',
        'name': 'Facebook',
        'client_id_env': 'FACEBOOK_OAUTH_APP_ID',
        'secret_env': 'FACEBOOK_OAUTH_APP_SECRET',
    },
]
```

### Step 5: Create SocialApp Instance

Follow the [Creating SocialApp Instances](#creating-socialapp-instances) section above for the new provider.

### Step 6: Add Frontend Button

Add a new button in `apps/frontend/layers/auth/components/Auth/SocialLoginButtons.vue`:

```vue
<a
  :href="`${backendUrl}/dj-rest-auth/facebook/`"
  class="flex items-center justify-center w-full px-4 py-2 border rounded-lg ..."
>
  <!-- Facebook icon -->
  <svg class="w-5 h-5 mr-2" viewBox="0 0 24 24">
    <!-- Facebook SVG path -->
  </svg>
  Continue with Facebook
</a>
```

### Step 7: Run Migrations

```bash
cd apps/backend
python manage.py migrate
```

---

## Testing OAuth Locally

### Prerequisites

1. Ensure the Django backend is running:
   ```bash
   cd apps/backend
   python manage.py runserver
   ```

2. Ensure the Nuxt frontend is running:
   ```bash
   cd apps/frontend
   npm run dev
   ```

3. Ensure SocialApp instances are created with valid credentials

### Test Steps

1. Navigate to `http://localhost:3000/login`
2. Click a social login button (e.g., "Continue with Google")
3. You should be redirected to the provider's authorization page
4. Authorize the application
5. You should be redirected back and logged in

### Debugging Tips

- Check Django console for error messages
- Verify callback URLs match exactly what's configured in the provider dashboard
- Ensure the SocialApp has the correct Site associated
- Check that all required scopes are configured

---

## Troubleshooting

### "No OAuth credentials configured"

**Cause**: SocialApp instance doesn't exist or has placeholder credentials.

**Solution**:
1. Run `python manage.py setup_oauth_providers` to create SocialApps
2. Configure real credentials via Django Admin or environment variables

### "Redirect URI mismatch"

**Cause**: The callback URL in your provider dashboard doesn't match the one Django uses.

**Solution**:
1. Check the exact callback URL format: `/accounts/<provider>/login/callback/`
2. Ensure there's no trailing slash mismatch
3. Ensure http vs https matches your environment

### "Site matching query does not exist"

**Cause**: The Site instance isn't configured or SITE_ID doesn't match.

**Solution**:
```bash
cd apps/backend
python manage.py shell
>>> from django.contrib.sites.models import Site
>>> Site.objects.all()  # Check existing sites
>>> site, _ = Site.objects.update_or_create(id=1, defaults={'domain': 'localhost:8000', 'name': 'Development'})
```

### "Invalid client_id"

**Cause**: The Client ID in your SocialApp doesn't match the one from the provider.

**Solution**:
1. Double-check the Client ID in Django Admin
2. Ensure there are no extra spaces or characters
3. Verify the OAuth app in the provider dashboard is active

### Account not linking

**Cause**: Settings for auto-connect may not be enabled.

**Solution**: Ensure these settings are in `settings.py`:
```python
SOCIALACCOUNT_EMAIL_AUTHENTICATION = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True
```

---

## Security Considerations

1. **Never commit OAuth credentials** to version control
2. **Use environment variables** for storing secrets
3. **Rotate client secrets** periodically
4. **Use separate OAuth apps** for development and production
5. **Monitor OAuth logs** for suspicious activity
6. **Enable HTTPS** in production for all OAuth endpoints
7. **Restrict OAuth app access** in provider dashboards to necessary scopes only

---

## Environment Variables Reference

| Variable | Description | Provider |
|----------|-------------|----------|
| `GOOGLE_OAUTH_CLIENT_ID` | Google OAuth Client ID | Google |
| `GOOGLE_OAUTH_CLIENT_SECRET` | Google OAuth Client Secret | Google |
| `GITHUB_OAUTH_CLIENT_ID` | GitHub OAuth Client ID | GitHub |
| `GITHUB_OAUTH_CLIENT_SECRET` | GitHub OAuth Client Secret | GitHub |
| `MICROSOFT_OAUTH_CLIENT_ID` | Microsoft/Azure App Client ID | Microsoft |
| `MICROSOFT_OAUTH_CLIENT_SECRET` | Microsoft/Azure App Client Secret | Microsoft |

---

## Related Documentation

- [django-allauth Documentation](https://django-allauth.readthedocs.io/)
- [dj-rest-auth Documentation](https://dj-rest-auth.readthedocs.io/)
- [Authentication API](../apps/backend/docs/api/authentication.md)
- [Google OAuth Documentation](https://developers.google.com/identity/protocols/oauth2)
- [GitHub OAuth Documentation](https://docs.github.com/en/developers/apps/building-oauth-apps)
- [Microsoft Identity Platform Documentation](https://docs.microsoft.com/en-us/azure/active-directory/develop/)
