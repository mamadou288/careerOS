"""
Root-level pytest fixtures for Django backend testing.

This module provides core test fixtures including:
- Database access configuration
- API client (authenticated and unauthenticated)
- User and organization fixtures
- JWT token authentication helpers

Usage:
    Fixtures are automatically discovered by pytest.
    Use `db` fixture to enable database access in tests.
    Use `api_client` for unauthenticated API requests.
    Use `authenticated_client` for authenticated API requests.
"""

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken


# =============================================================================
# Database Configuration
# =============================================================================

@pytest.fixture
def db_access(db):
    """
    Explicit database access fixture.
    Use this when you need database access but want to be explicit about it.
    """
    pass


# =============================================================================
# API Client Fixtures
# =============================================================================

@pytest.fixture
def api_client():
    """
    Returns an unauthenticated DRF APIClient instance.

    Use this for testing endpoints that don't require authentication
    or for testing authentication/authorization behavior.

    Example:
        def test_public_endpoint(api_client):
            response = api_client.get('/api/public/')
            assert response.status_code == 200
    """
    return APIClient()


@pytest.fixture
def authenticated_client(api_client, user):
    """
    Returns an APIClient authenticated with JWT token for the test user.

    This fixture depends on the `user` fixture and automatically
    sets the Authorization header with a valid JWT access token.

    Example:
        def test_protected_endpoint(authenticated_client):
            response = authenticated_client.get('/api/protected/')
            assert response.status_code == 200
    """
    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def authenticated_client_factory(api_client):
    """
    Factory fixture that creates authenticated API clients for any user.

    Use this when you need to authenticate as different users in the same test.

    Example:
        def test_user_isolation(authenticated_client_factory, user, other_user):
            client1 = authenticated_client_factory(user)
            client2 = authenticated_client_factory(other_user)
            # Test isolation between users
    """
    def make_authenticated_client(user):
        client = APIClient()
        refresh = RefreshToken.for_user(user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        return client
    return make_authenticated_client


# =============================================================================
# User Fixtures
# =============================================================================

@pytest.fixture
def user_password():
    """
    Returns a valid password that meets complexity requirements.

    Password requirements:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """
    return 'TestPass123!'


@pytest.fixture
def user(db, user_password):
    """
    Creates and returns a basic active user for testing.

    The user is created with:
    - Valid email
    - Strong password meeting all requirements
    - is_active=True
    - email_verified=True (for testing authenticated flows)

    Example:
        def test_user_profile(user):
            assert user.is_active
            assert user.email == 'testuser@example.com'
    """
    from app_users.models import AppUser

    user = AppUser.objects.create_user(
        email='testuser@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def inactive_user(db, user_password):
    """
    Creates and returns an inactive user for testing authentication rejection.

    Use this to test that inactive users cannot:
    - Log in
    - Access protected endpoints
    - Perform authenticated actions
    """
    from app_users.models import AppUser

    return AppUser.objects.create_user(
        email='inactive@example.com',
        password=user_password,
        is_active=False,
    )


@pytest.fixture
def unverified_user(db, user_password):
    """
    Creates and returns a user with unverified email.

    Use this to test email verification flows and
    restrictions on unverified accounts.
    """
    from app_users.models import AppUser

    user = AppUser.objects.create_user(
        email='unverified@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = False
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def superuser(db, user_password):
    """
    Creates and returns a superuser for testing admin functionality.

    Superusers have:
    - is_staff=True
    - is_superuser=True
    - All permissions
    """
    from app_users.models import AppUser

    return AppUser.objects.create_superuser(
        email='admin@example.com',
        password=user_password,
    )


@pytest.fixture
def user_with_profile(user):
    """
    Creates a user with an associated profile.

    Use this when testing functionality that requires
    user profile data (first_name, last_name, title).
    """
    from app_users.models import Profile

    Profile.objects.create(
        user=user,
        first_name='Test',
        last_name='User',
        title='Developer',
    )
    return user


# =============================================================================
# Organization Fixtures
# =============================================================================

@pytest.fixture
def organization(db):
    """
    Creates and returns a basic organization for testing.

    The organization is created with:
    - Unique name and code
    - is_active=True
    - Default language setting

    Example:
        def test_org_data(organization):
            assert organization.is_active
            assert organization.code == 'TESTORG'
    """
    from organizations.models import Organization

    return Organization.objects.create(
        name='Test Organization',
        code='TESTORG',
        is_active=True,
    )


@pytest.fixture
def other_organization(db):
    """
    Creates a second organization for testing multi-tenancy isolation.

    Use this alongside `organization` fixture to test:
    - Cross-tenant data isolation
    - Access control between organizations
    """
    from organizations.models import Organization

    return Organization.objects.create(
        name='Other Organization',
        code='OTHERORG',
        is_active=True,
    )


@pytest.fixture
def inactive_organization(db):
    """
    Creates an inactive organization for testing.

    Use this to test behavior when organization is deactivated:
    - User access should be restricted
    - Data should be inaccessible
    """
    from organizations.models import Organization

    return Organization.objects.create(
        name='Inactive Organization',
        code='INACTIVEORG',
        is_active=False,
    )


# =============================================================================
# JWT Token Fixtures
# =============================================================================

@pytest.fixture
def access_token(user):
    """
    Returns a valid JWT access token for the test user.

    Use this when you need just the token string,
    not a configured API client.
    """
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token)


@pytest.fixture
def refresh_token(user):
    """
    Returns a valid JWT refresh token for the test user.

    Use this for testing token refresh functionality.
    """
    refresh = RefreshToken.for_user(user)
    return str(refresh)


@pytest.fixture
def token_pair(user):
    """
    Returns both access and refresh tokens for the test user.

    Returns:
        dict: {'access': <access_token>, 'refresh': <refresh_token>}
    """
    refresh = RefreshToken.for_user(user)
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
    }


# =============================================================================
# Email Backend Fixtures
# =============================================================================

@pytest.fixture(autouse=True)
def email_backend_setup(settings):
    """
    Configures email backend to use in-memory storage for all tests.

    This fixture runs automatically for all tests (autouse=True)
    to prevent actual emails from being sent during testing.
    """
    settings.EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'


@pytest.fixture
def mailbox():
    """
    Returns the in-memory email outbox for testing sent emails.

    Example:
        def test_email_sent(mailbox, user):
            # Trigger email sending
            send_welcome_email(user)

            # Check email was sent
            assert len(mailbox) == 1
            assert mailbox[0].to == [user.email]
    """
    from django.core import mail
    return mail.outbox


# =============================================================================
# Storage/S3 Mock Fixtures
# =============================================================================

@pytest.fixture(autouse=True)
def use_local_storage(settings):
    """
    Configures file storage to use local filesystem for all tests.

    This fixture runs automatically to prevent actual S3 calls
    during testing. Uses Django's FileSystemStorage.
    """
    import tempfile
    import os

    # Create a temporary directory for test media files
    temp_media = tempfile.mkdtemp()
    settings.MEDIA_ROOT = temp_media
    settings.MEDIA_URL = '/media/'

    settings.STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }

    yield

    # Cleanup temporary files after test
    import shutil
    if os.path.exists(temp_media):
        shutil.rmtree(temp_media)


# =============================================================================
# Request Context Fixtures
# =============================================================================

@pytest.fixture
def request_factory():
    """
    Returns a DRF APIRequestFactory for creating mock requests.

    Use this when you need to test views directly without
    going through the URL router.

    Example:
        def test_view_directly(request_factory, user):
            request = request_factory.get('/api/endpoint/')
            request.user = user
            response = MyView.as_view()(request)
            assert response.status_code == 200
    """
    from rest_framework.test import APIRequestFactory
    return APIRequestFactory()


@pytest.fixture
def mock_request(request_factory, user):
    """
    Returns a mock GET request with an authenticated user.

    Useful for testing serializers and views that require
    request context.
    """
    request = request_factory.get('/')
    request.user = user
    return request
