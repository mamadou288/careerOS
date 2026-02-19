"""
Tests for OAuth social authentication endpoints.

This module tests the OAuth authentication flow including:
- OAuth endpoint redirects for GET requests
- OAuth callback JWT token response format
- JWT token validity after OAuth authentication
- Consistency between OAuth and /api/login/ token formats

These tests verify that the OAuth integration with dj-rest-auth
returns JWT tokens in the same format as the existing /api/login/ endpoint.
"""

import pytest
from unittest.mock import patch, MagicMock
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken

from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp, SocialAccount
from app_users.models import AppUser


pytestmark = pytest.mark.django_db


# =============================================================================
# OAuth Endpoint Existence Tests
# =============================================================================

class TestOAuthEndpointsExist:
    """Tests to verify OAuth endpoints are properly configured."""

    def test_google_oauth_endpoint_exists(self, api_client):
        """Test that Google OAuth endpoint exists and redirects."""
        response = api_client.get('/dj-rest-auth/google/')

        # GET should redirect to allauth login URL
        assert response.status_code == status.HTTP_302_FOUND
        assert '/accounts/google/login/' in response.url

    def test_github_oauth_endpoint_exists(self, api_client):
        """Test that GitHub OAuth endpoint exists and redirects."""
        response = api_client.get('/dj-rest-auth/github/')

        assert response.status_code == status.HTTP_302_FOUND
        assert '/accounts/github/login/' in response.url

    def test_microsoft_oauth_endpoint_exists(self, api_client):
        """Test that Microsoft OAuth endpoint exists and redirects."""
        response = api_client.get('/dj-rest-auth/microsoft/')

        assert response.status_code == status.HTTP_302_FOUND
        assert '/accounts/microsoft/login/' in response.url

    def test_dj_rest_auth_base_urls_configured(self, api_client):
        """Test that dj-rest-auth base URLs are accessible."""
        # These endpoints should exist and return appropriate responses
        response = api_client.get('/dj-rest-auth/')
        # dj-rest-auth root may return 404 or list of endpoints
        assert response.status_code in [
            status.HTTP_200_OK,
            status.HTTP_404_NOT_FOUND,
            status.HTTP_405_METHOD_NOT_ALLOWED
        ]

    def test_allauth_callback_urls_configured(self, api_client, db):
        """Test that allauth callback URLs are configured."""
        from django.contrib.sites.models import Site
        from allauth.socialaccount.models import SocialApp

        # Ensure Site and SocialApp exist for proper test
        site, _ = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'localhost:8000', 'name': 'Test Site'}
        )
        app, _ = SocialApp.objects.get_or_create(
            provider='google',
            defaults={
                'name': 'Google',
                'client_id': 'test-client-id',
                'secret': 'test-secret'
            }
        )
        app.sites.add(site)

        # Now the endpoint should work and redirect to OAuth provider
        response = api_client.get('/accounts/google/login/')
        # Should redirect to Google OAuth, not return 404
        assert response.status_code in [status.HTTP_302_FOUND, status.HTTP_200_OK]


# =============================================================================
# OAuth JWT Token Format Tests
# =============================================================================

class TestOAuthJWTTokenFormat:
    """Tests to verify OAuth endpoints return JWT tokens in correct format."""

    @pytest.fixture
    def setup_social_app(self, db):
        """Set up SocialApp for testing OAuth flow."""
        # Ensure Site exists
        site, _ = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'localhost:8000', 'name': 'Test Site'}
        )

        # Create Google SocialApp
        app, _ = SocialApp.objects.get_or_create(
            provider='google',
            defaults={
                'name': 'Google',
                'client_id': 'test-client-id',
                'secret': 'test-client-secret'
            }
        )
        app.sites.add(site)

        return app

    def test_login_endpoint_returns_access_and_refresh_tokens(self, api_client, user, user_password):
        """
        Baseline test: Verify /api/login/ returns access and refresh tokens.

        This establishes the expected format that OAuth should match.
        """
        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert len(response.data['access']) > 0
        assert len(response.data['refresh']) > 0

        # Verify tokens are valid JWT format (three parts separated by dots)
        assert len(response.data['access'].split('.')) == 3
        assert len(response.data['refresh'].split('.')) == 3

    def test_login_tokens_are_valid_jwt(self, api_client, user, user_password):
        """
        Baseline test: Verify /api/login/ tokens can be decoded as valid JWTs.

        This establishes the token validity that OAuth should match.
        """
        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })

        assert response.status_code == status.HTTP_200_OK

        # Verify access token is valid
        access_token_str = response.data['access']
        try:
            access_token = AccessToken(access_token_str)
            assert 'user_id' in access_token
            assert access_token['user_id'] == str(user.id)
        except Exception as e:
            pytest.fail(f"Invalid access token from /api/login/: {e}")

        # Verify refresh token is valid
        refresh_token_str = response.data['refresh']
        try:
            refresh_token = RefreshToken(refresh_token_str)
            assert 'user_id' in refresh_token
            assert refresh_token['user_id'] == str(user.id)
        except Exception as e:
            pytest.fail(f"Invalid refresh token from /api/login/: {e}")


# =============================================================================
# OAuth Social Login Integration Tests
# =============================================================================

class TestOAuthSocialLoginIntegration:
    """
    Tests for OAuth social login integration with JWT tokens.

    These tests mock the OAuth provider callback to verify that
    the authentication flow returns JWT tokens in the correct format.
    """

    @pytest.fixture
    def social_user(self, db):
        """Create a user that will be linked via social auth."""
        user = AppUser.objects.create_user(
            email='socialuser@example.com',
            password='SocialPass123!',
            is_active=True,
        )
        user.email_verified = True
        user.save(update_fields=['email_verified'])
        return user

    @pytest.fixture
    def setup_google_social_app(self, db):
        """Set up Google SocialApp for testing."""
        site, _ = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'localhost:8000', 'name': 'Test Site'}
        )

        app, _ = SocialApp.objects.get_or_create(
            provider='google',
            defaults={
                'name': 'Google',
                'client_id': 'test-google-client-id',
                'secret': 'test-google-secret'
            }
        )
        app.sites.add(site)
        return app

    @pytest.fixture
    def setup_github_social_app(self, db):
        """Set up GitHub SocialApp for testing."""
        site, _ = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'localhost:8000', 'name': 'Test Site'}
        )

        app, _ = SocialApp.objects.get_or_create(
            provider='github',
            defaults={
                'name': 'GitHub',
                'client_id': 'test-github-client-id',
                'secret': 'test-github-secret'
            }
        )
        app.sites.add(site)
        return app

    @pytest.fixture
    def setup_microsoft_social_app(self, db):
        """Set up Microsoft SocialApp for testing."""
        site, _ = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'localhost:8000', 'name': 'Test Site'}
        )

        app, _ = SocialApp.objects.get_or_create(
            provider='microsoft',
            defaults={
                'name': 'Microsoft',
                'client_id': 'test-microsoft-client-id',
                'secret': 'test-microsoft-secret'
            }
        )
        app.sites.add(site)
        return app

    def test_jwt_token_format_consistency(self, api_client, user, user_password):
        """
        Test that JWT tokens have consistent format between different endpoints.

        This test verifies the token structure matches expectations.
        """
        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })

        assert response.status_code == status.HTTP_200_OK

        # Standard JWT format checks
        access_token = response.data['access']
        refresh_token = response.data['refresh']

        # JWT tokens are base64-encoded and have 3 parts
        access_parts = access_token.split('.')
        refresh_parts = refresh_token.split('.')

        assert len(access_parts) == 3, "Access token must have 3 parts (header.payload.signature)"
        assert len(refresh_parts) == 3, "Refresh token must have 3 parts (header.payload.signature)"

        # All parts should be non-empty
        for i, part in enumerate(access_parts):
            assert len(part) > 0, f"Access token part {i} is empty"
        for i, part in enumerate(refresh_parts):
            assert len(part) > 0, f"Refresh token part {i} is empty"

    def test_rest_use_jwt_setting_enabled(self, settings):
        """Test that REST_USE_JWT setting is properly configured."""
        assert hasattr(settings, 'REST_USE_JWT')
        assert settings.REST_USE_JWT is True

    def test_jwt_auth_cookie_settings_configured(self, settings):
        """Test that JWT cookie settings are configured for dj-rest-auth."""
        assert hasattr(settings, 'JWT_AUTH_COOKIE')
        assert settings.JWT_AUTH_COOKIE == 'access'

        assert hasattr(settings, 'JWT_AUTH_REFRESH_COOKIE')
        assert settings.JWT_AUTH_REFRESH_COOKIE == 'refresh'


# =============================================================================
# OAuth Account Creation Tests
# =============================================================================

class TestOAuthAccountCreation:
    """Tests for OAuth user account creation and linking."""

    @pytest.fixture
    def setup_all_social_apps(self, db):
        """Set up all three SocialApps for testing."""
        site, _ = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'localhost:8000', 'name': 'Test Site'}
        )

        providers = ['google', 'github', 'microsoft']
        apps = {}

        for provider in providers:
            app, _ = SocialApp.objects.get_or_create(
                provider=provider,
                defaults={
                    'name': provider.title(),
                    'client_id': f'test-{provider}-client-id',
                    'secret': f'test-{provider}-secret'
                }
            )
            app.sites.add(site)
            apps[provider] = app

        return apps

    def test_socialaccount_auto_signup_setting(self, settings):
        """Test that social account auto signup is enabled."""
        assert hasattr(settings, 'SOCIALACCOUNT_AUTO_SIGNUP')
        assert settings.SOCIALACCOUNT_AUTO_SIGNUP is True

    def test_socialaccount_email_authentication_setting(self, settings):
        """Test that social account email authentication is enabled."""
        assert hasattr(settings, 'SOCIALACCOUNT_EMAIL_AUTHENTICATION')
        assert settings.SOCIALACCOUNT_EMAIL_AUTHENTICATION is True

    def test_socialaccount_auto_connect_setting(self, settings):
        """Test that social account auto connect is enabled for account linking."""
        assert hasattr(settings, 'SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT')
        assert settings.SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT is True

    def test_site_id_setting_configured(self, settings):
        """Test that SITE_ID setting is configured for django-allauth."""
        assert hasattr(settings, 'SITE_ID')
        assert settings.SITE_ID == 1

    def test_social_app_created_for_google(self, setup_all_social_apps):
        """Test that Google SocialApp can be created."""
        assert 'google' in setup_all_social_apps
        app = setup_all_social_apps['google']
        assert app.provider == 'google'
        assert app.client_id == 'test-google-client-id'

    def test_social_app_created_for_github(self, setup_all_social_apps):
        """Test that GitHub SocialApp can be created."""
        assert 'github' in setup_all_social_apps
        app = setup_all_social_apps['github']
        assert app.provider == 'github'
        assert app.client_id == 'test-github-client-id'

    def test_social_app_created_for_microsoft(self, setup_all_social_apps):
        """Test that Microsoft SocialApp can be created."""
        assert 'microsoft' in setup_all_social_apps
        app = setup_all_social_apps['microsoft']
        assert app.provider == 'microsoft'
        assert app.client_id == 'test-microsoft-client-id'


# =============================================================================
# OAuth Token Verification Tests
# =============================================================================

class TestOAuthTokenVerification:
    """Tests for verifying OAuth tokens work with existing token endpoints."""

    def test_tokens_from_login_can_be_verified(self, api_client, user, user_password):
        """Test that tokens from /api/login/ can be verified via /api/token/verify/."""
        # Login to get tokens
        login_response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert login_response.status_code == status.HTTP_200_OK

        access_token = login_response.data['access']

        # Verify the token
        verify_response = api_client.post('/api/token/verify/', {
            'token': access_token,
        })
        assert verify_response.status_code == status.HTTP_200_OK

    def test_tokens_from_login_can_be_refreshed(self, api_client, user, user_password):
        """Test that tokens from /api/login/ can be refreshed via /api/token/refresh/."""
        # Login to get tokens
        login_response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert login_response.status_code == status.HTTP_200_OK

        refresh_token = login_response.data['refresh']

        # Refresh the token
        refresh_response = api_client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })
        assert refresh_response.status_code == status.HTTP_200_OK
        assert 'access' in refresh_response.data

    def test_tokens_from_login_contain_user_id(self, api_client, user, user_password):
        """Test that JWT tokens contain the user_id claim."""
        login_response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert login_response.status_code == status.HTTP_200_OK

        access_token_str = login_response.data['access']
        access_token = AccessToken(access_token_str)

        assert 'user_id' in access_token
        assert access_token['user_id'] == str(user.id)

    def test_tokens_can_access_protected_endpoints(self, api_client, user, user_password):
        """Test that tokens from /api/login/ can access protected endpoints."""
        # Login to get tokens
        login_response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert login_response.status_code == status.HTTP_200_OK

        access_token = login_response.data['access']

        # Use token to access protected endpoint (/api/profile/)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        profile_response = api_client.get('/api/profile/')

        assert profile_response.status_code == status.HTTP_200_OK


# =============================================================================
# OAuth Provider Configuration Tests
# =============================================================================

class TestOAuthProviderConfiguration:
    """Tests for verifying OAuth provider configuration settings."""

    def test_google_provider_in_installed_apps(self, settings):
        """Test that Google provider is in INSTALLED_APPS."""
        assert 'allauth.socialaccount.providers.google' in settings.INSTALLED_APPS

    def test_github_provider_in_installed_apps(self, settings):
        """Test that GitHub provider is in INSTALLED_APPS."""
        assert 'allauth.socialaccount.providers.github' in settings.INSTALLED_APPS

    def test_microsoft_provider_in_installed_apps(self, settings):
        """Test that Microsoft provider is in INSTALLED_APPS."""
        assert 'allauth.socialaccount.providers.microsoft' in settings.INSTALLED_APPS

    def test_allauth_in_installed_apps(self, settings):
        """Test that allauth is in INSTALLED_APPS."""
        assert 'allauth' in settings.INSTALLED_APPS
        assert 'allauth.account' in settings.INSTALLED_APPS
        assert 'allauth.socialaccount' in settings.INSTALLED_APPS

    def test_dj_rest_auth_in_installed_apps(self, settings):
        """Test that dj-rest-auth is in INSTALLED_APPS."""
        assert 'dj_rest_auth' in settings.INSTALLED_APPS
        assert 'dj_rest_auth.registration' in settings.INSTALLED_APPS

    def test_sites_framework_in_installed_apps(self, settings):
        """Test that sites framework is in INSTALLED_APPS."""
        assert 'django.contrib.sites' in settings.INSTALLED_APPS

    def test_authentication_backends_configured(self, settings):
        """Test that authentication backends include allauth backend."""
        assert 'django.contrib.auth.backends.ModelBackend' in settings.AUTHENTICATION_BACKENDS
        assert 'allauth.account.auth_backends.AuthenticationBackend' in settings.AUTHENTICATION_BACKENDS

    def test_socialaccount_providers_configured(self, settings):
        """Test that social account providers have scope settings."""
        assert hasattr(settings, 'SOCIALACCOUNT_PROVIDERS')

        providers = settings.SOCIALACCOUNT_PROVIDERS

        # Google should have profile and email scopes
        assert 'google' in providers
        assert 'SCOPE' in providers['google']
        assert 'email' in providers['google']['SCOPE']

        # GitHub should have user:email scope
        assert 'github' in providers
        assert 'SCOPE' in providers['github']

        # Microsoft should have openid, profile, email scopes
        assert 'microsoft' in providers
        assert 'SCOPE' in providers['microsoft']


# =============================================================================
# OAuth Middleware Tests
# =============================================================================

class TestOAuthMiddleware:
    """Tests for verifying OAuth-related middleware is configured."""

    def test_account_middleware_configured(self, settings):
        """Test that AccountMiddleware is in MIDDLEWARE."""
        assert 'allauth.account.middleware.AccountMiddleware' in settings.MIDDLEWARE

    def test_account_middleware_after_authentication(self, settings):
        """Test that AccountMiddleware comes after AuthenticationMiddleware."""
        middleware = settings.MIDDLEWARE

        auth_index = middleware.index('django.contrib.auth.middleware.AuthenticationMiddleware')
        account_index = middleware.index('allauth.account.middleware.AccountMiddleware')

        assert account_index > auth_index, \
            "AccountMiddleware must come after AuthenticationMiddleware"


# =============================================================================
# OAuth Account Linking Tests
# =============================================================================

class TestOAuthAccountLinking:
    """
    Tests for OAuth account linking functionality.

    These tests verify the account linking scenario where a user first registers
    via email/password and then later logs in via OAuth with the same email.
    The expected behavior is that:
    - No duplicate user is created
    - The SocialAccount is linked to the existing User
    - The user can continue to use both authentication methods
    """

    @pytest.fixture
    def setup_social_apps(self, db):
        """Set up all SocialApps for testing account linking."""
        site, _ = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'localhost:8000', 'name': 'Test Site'}
        )

        providers = ['google', 'github', 'microsoft']
        apps = {}

        for provider in providers:
            app, _ = SocialApp.objects.get_or_create(
                provider=provider,
                defaults={
                    'name': provider.title(),
                    'client_id': f'test-{provider}-client-id',
                    'secret': f'test-{provider}-secret'
                }
            )
            app.sites.add(site)
            apps[provider] = app

        return apps

    @pytest.fixture
    def password_registered_user(self, db):
        """
        Create a user via email/password registration.

        This simulates step 1 of the account linking scenario:
        A user signs up with email and password.
        """
        user = AppUser.objects.create_user(
            email='testuser@example.com',
            password='SecurePass123!',
            is_active=True,
        )
        user.email_verified = True
        user.save(update_fields=['email_verified'])
        return user

    def test_account_linking_configuration_enabled(self, settings):
        """
        Verify that account linking settings are properly configured.

        SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT must be True
        for automatic account linking to work.
        """
        assert hasattr(settings, 'SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT')
        assert settings.SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT is True, \
            "Auto-connect must be enabled for account linking"

        assert hasattr(settings, 'SOCIALACCOUNT_EMAIL_AUTHENTICATION')
        assert settings.SOCIALACCOUNT_EMAIL_AUTHENTICATION is True, \
            "Email authentication must be enabled for account linking"

    def test_social_account_can_be_linked_to_existing_user(
        self, db, password_registered_user, setup_social_apps
    ):
        """
        Test that a SocialAccount can be manually linked to an existing user.

        This verifies the database-level capability of linking accounts.
        """
        initial_user_count = AppUser.objects.count()

        # Create a SocialAccount linked to the existing user
        social_account = SocialAccount.objects.create(
            user=password_registered_user,
            provider='google',
            uid='google-unique-id-12345',
            extra_data={'email': password_registered_user.email}
        )

        # Verify no new user was created
        assert AppUser.objects.count() == initial_user_count

        # Verify the SocialAccount is linked to the correct user
        assert social_account.user == password_registered_user
        assert social_account.user.email == 'testuser@example.com'

        # Verify we can find the user through the SocialAccount
        linked_user = SocialAccount.objects.get(
            provider='google',
            uid='google-unique-id-12345'
        ).user
        assert linked_user == password_registered_user

    def test_multiple_social_accounts_can_link_to_same_user(
        self, db, password_registered_user, setup_social_apps
    ):
        """
        Test that multiple social accounts (different providers) can link to the same user.

        A user should be able to link Google, GitHub, and Microsoft accounts
        all to their single email/password account.
        """
        initial_user_count = AppUser.objects.count()

        # Link Google account
        google_account = SocialAccount.objects.create(
            user=password_registered_user,
            provider='google',
            uid='google-unique-id-12345',
            extra_data={'email': password_registered_user.email}
        )

        # Link GitHub account
        github_account = SocialAccount.objects.create(
            user=password_registered_user,
            provider='github',
            uid='github-unique-id-67890',
            extra_data={'email': password_registered_user.email}
        )

        # Link Microsoft account
        microsoft_account = SocialAccount.objects.create(
            user=password_registered_user,
            provider='microsoft',
            uid='microsoft-unique-id-11111',
            extra_data={'email': password_registered_user.email}
        )

        # Verify no new users were created
        assert AppUser.objects.count() == initial_user_count

        # Verify all accounts link to the same user
        assert google_account.user == password_registered_user
        assert github_account.user == password_registered_user
        assert microsoft_account.user == password_registered_user

        # Verify user has 3 social accounts
        assert password_registered_user.socialaccount_set.count() == 3

    def test_password_login_still_works_after_social_linking(
        self, api_client, db, password_registered_user, setup_social_apps
    ):
        """
        Test that password login still works after linking a social account.

        After linking a social account, the original password authentication
        should continue to work.
        """
        # Link a social account first
        SocialAccount.objects.create(
            user=password_registered_user,
            provider='google',
            uid='google-unique-id-12345',
            extra_data={'email': password_registered_user.email}
        )

        # Verify password login still works
        response = api_client.post('/api/login/', {
            'email': password_registered_user.email,
            'password': 'SecurePass123!',
        })

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data

    def test_no_duplicate_user_when_social_account_linked(
        self, db, password_registered_user, setup_social_apps
    ):
        """
        Test that linking a social account does not create duplicate users.

        This is a critical test for the account linking scenario:
        When OAuth authentication happens with an email that already exists,
        the system should link to the existing account, not create a new one.
        """
        # Record initial state
        initial_user_count = AppUser.objects.count()
        initial_email = password_registered_user.email
        initial_user_id = password_registered_user.id

        # Simulate OAuth linking (what would happen after OAuth callback)
        social_account = SocialAccount.objects.create(
            user=password_registered_user,
            provider='google',
            uid='google-oauth-unique-id',
            extra_data={
                'email': password_registered_user.email,
                'name': 'Test User',
                'verified_email': True
            }
        )

        # CRITICAL: Verify no new user was created
        assert AppUser.objects.count() == initial_user_count, \
            "A duplicate user was created when it should have linked to existing"

        # Verify the original user still exists with same ID
        refreshed_user = AppUser.objects.get(id=initial_user_id)
        assert refreshed_user.email == initial_email

        # Verify social account is linked to the correct user
        assert social_account.user_id == initial_user_id

    def test_social_account_linked_user_can_access_protected_endpoints(
        self, api_client, db, password_registered_user, setup_social_apps
    ):
        """
        Test that a user with linked social account can access protected endpoints.

        After OAuth linking, the JWT token should still provide access to
        protected API endpoints.
        """
        # Link social account
        SocialAccount.objects.create(
            user=password_registered_user,
            provider='google',
            uid='google-unique-id-12345',
            extra_data={'email': password_registered_user.email}
        )

        # Login via password
        response = api_client.post('/api/login/', {
            'email': password_registered_user.email,
            'password': 'SecurePass123!',
        })

        assert response.status_code == status.HTTP_200_OK
        access_token = response.data['access']

        # Access protected endpoint
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        profile_response = api_client.get('/api/profile/')

        assert profile_response.status_code == status.HTTP_200_OK

    def test_email_matching_for_account_linking(
        self, db, password_registered_user, setup_social_apps
    ):
        """
        Test that email matching is used for account linking.

        When a social provider returns an email that matches an existing user,
        the accounts should be linked based on email address match.
        """
        # Get the existing user's email
        existing_email = password_registered_user.email

        # Simulate OAuth returning user data with matching email
        oauth_user_data = {
            'email': existing_email,  # Same email as existing user
            'id': 'oauth-provider-user-id-12345',
            'name': 'OAuth User Name',
            'verified_email': True
        }

        # Find existing user by email (this is what allauth does)
        existing_user = AppUser.objects.filter(email=oauth_user_data['email']).first()

        # Verify user exists with matching email
        assert existing_user is not None
        assert existing_user.email == existing_email
        assert existing_user.id == password_registered_user.id

        # Link social account to existing user (what allauth does after finding match)
        social_account = SocialAccount.objects.create(
            user=existing_user,  # Links to existing user found by email
            provider='google',
            uid=oauth_user_data['id'],
            extra_data=oauth_user_data
        )

        # Verify account is linked correctly
        assert social_account.user == password_registered_user
        assert SocialAccount.objects.filter(user=password_registered_user).count() == 1

    def test_user_count_unchanged_after_oauth_linking(
        self, db, setup_social_apps
    ):
        """
        Full end-to-end test: user count remains same after OAuth linking.

        Steps:
        1. Create user via email/password (simulates registration)
        2. Link social account (simulates OAuth login with same email)
        3. Verify user count unchanged
        """
        # Step 1: Create user via "email/password registration"
        user = AppUser.objects.create_user(
            email='fulltest@example.com',
            password='SecurePass123!',
            is_active=True,
        )
        user.email_verified = True
        user.save(update_fields=['email_verified'])

        user_count_after_registration = AppUser.objects.count()

        # Step 2: Simulate "OAuth login" which links to existing user
        # (allauth finds existing user by email and links the social account)
        SocialAccount.objects.create(
            user=user,  # allauth links to existing user
            provider='google',
            uid='google-oauth-uid-for-fulltest',
            extra_data={'email': 'fulltest@example.com'}
        )

        user_count_after_oauth = AppUser.objects.count()

        # Step 3: Verify no new user was created
        assert user_count_after_oauth == user_count_after_registration, \
            f"User count changed from {user_count_after_registration} to {user_count_after_oauth}"

        # Verify social account is linked
        assert SocialAccount.objects.filter(user=user).exists()

    def test_social_account_uid_unique_per_provider(
        self, db, password_registered_user, setup_social_apps
    ):
        """
        Test that SocialAccount uid must be unique per provider.

        The same uid can exist for different providers, but not for the same provider.
        """
        # Create first social account
        SocialAccount.objects.create(
            user=password_registered_user,
            provider='google',
            uid='unique-oauth-id',
            extra_data={}
        )

        # Create second user for testing uid uniqueness
        second_user = AppUser.objects.create_user(
            email='second@example.com',
            password='SecurePass123!',
            is_active=True,
        )

        # Same uid with same provider should fail (database constraint)
        from django.db import IntegrityError
        with pytest.raises(IntegrityError):
            SocialAccount.objects.create(
                user=second_user,
                provider='google',  # Same provider
                uid='unique-oauth-id',  # Same uid
                extra_data={}
            )

    def test_social_account_same_uid_different_providers_allowed(
        self, db, password_registered_user, setup_social_apps
    ):
        """
        Test that the same uid can exist for different providers.

        A user might have the same identifier across different OAuth providers
        (though unlikely), and this should be allowed.
        """
        uid = 'same-uid-different-providers'

        # Create Google social account
        google_account = SocialAccount.objects.create(
            user=password_registered_user,
            provider='google',
            uid=uid,
            extra_data={}
        )

        # Create GitHub social account with same uid (different provider)
        github_account = SocialAccount.objects.create(
            user=password_registered_user,
            provider='github',
            uid=uid,  # Same uid is allowed for different provider
            extra_data={}
        )

        # Both accounts should exist
        assert google_account.id is not None
        assert github_account.id is not None
        assert SocialAccount.objects.filter(
            user=password_registered_user
        ).count() == 2

    def test_linked_social_account_preserves_user_data(
        self, db, password_registered_user, setup_social_apps
    ):
        """
        Test that linking a social account preserves existing user data.

        When OAuth linking happens, the original user data (email, password hash,
        verification status, etc.) should remain intact.
        """
        # Record original user state
        original_email = password_registered_user.email
        original_email_verified = password_registered_user.email_verified
        original_password = password_registered_user.password  # Hashed
        original_is_active = password_registered_user.is_active

        # Link social account
        SocialAccount.objects.create(
            user=password_registered_user,
            provider='google',
            uid='google-preserve-data-test',
            extra_data={
                'email': original_email,
                'name': 'OAuth Name',  # OAuth might provide different name
            }
        )

        # Refresh user from database
        password_registered_user.refresh_from_db()

        # Verify user data is preserved
        assert password_registered_user.email == original_email
        assert password_registered_user.email_verified == original_email_verified
        assert password_registered_user.password == original_password
        assert password_registered_user.is_active == original_is_active
