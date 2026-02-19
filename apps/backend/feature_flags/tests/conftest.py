"""
Pytest fixtures for feature_flags app tests.

This module provides fixtures specific to feature flag testing, including:
- Organization fixtures for multi-tenant testing
- User fixtures with organization memberships
- Feature flag fixtures
- API client fixtures with organization context
"""

import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from app_users.models import AppUser, Role
from app_users.models.role_assignment import UserRoleAssignment
from organizations.models import Organization


# =============================================================================
# Password Fixture
# =============================================================================

@pytest.fixture
def user_password():
    """Returns a valid password for test users."""
    return 'TestPass123!'


# =============================================================================
# Organization Fixtures
# =============================================================================

@pytest.fixture
def org_a(db):
    """Creates Organization A for feature flag testing."""
    return Organization.objects.create(
        name='Organization Alpha',
        code='ORGALPHA',
        is_active=True,
        language='EN',
    )


@pytest.fixture
def org_b(db):
    """Creates Organization B for feature flag testing."""
    return Organization.objects.create(
        name='Organization Beta',
        code='ORGBETA',
        is_active=True,
        language='FR',
    )


# =============================================================================
# Role Fixture
# =============================================================================

@pytest.fixture
def member_role(db):
    """Creates a basic member role for testing."""
    return Role.objects.create(
        name='Member',
        code='MEMBER',
        is_active=True,
    )


# =============================================================================
# User Fixtures
# =============================================================================

@pytest.fixture
def user_org_a(db, user_password, org_a, member_role):
    """Creates a user with active membership in Organization A."""
    user = AppUser.objects.create_user(
        email='user_org_a@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])

    # Create active role assignment in org_a
    UserRoleAssignment.objects.create(
        user=user,
        role=member_role,
        organization=org_a,
        is_active=True,
        start_date=timezone.now(),
    )

    return user


@pytest.fixture
def user_org_b(db, user_password, org_b, member_role):
    """Creates a user with active membership in Organization B."""
    user = AppUser.objects.create_user(
        email='user_org_b@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])

    # Create active role assignment in org_b
    UserRoleAssignment.objects.create(
        user=user,
        role=member_role,
        organization=org_b,
        is_active=True,
        start_date=timezone.now(),
    )

    return user


@pytest.fixture
def user_no_org(db, user_password):
    """Creates a user with no organization membership."""
    user = AppUser.objects.create_user(
        email='user_no_org@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


# =============================================================================
# API Client Fixtures
# =============================================================================

@pytest.fixture
def api_client():
    """Returns an unauthenticated DRF APIClient instance."""
    return APIClient()


@pytest.fixture
def client_org_a(api_client, user_org_a, org_a):
    """Returns an authenticated client with Organization A context."""
    refresh = RefreshToken.for_user(user_org_a)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_a.id),
    )
    return api_client


@pytest.fixture
def client_org_b(user_org_b, org_b):
    """Returns an authenticated client with Organization B context."""
    client = APIClient()
    refresh = RefreshToken.for_user(user_org_b)
    client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_b.id),
    )
    return client


@pytest.fixture
def client_no_org(api_client, user_no_org):
    """Returns an authenticated client with no organization context."""
    refresh = RefreshToken.for_user(user_no_org)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
    )
    return api_client


# =============================================================================
# Feature Flag Fixtures
# =============================================================================

@pytest.fixture
def waffle_flag_factory(db):
    """
    Factory fixture for creating waffle flags with custom attributes.

    Example:
        def test_flag(waffle_flag_factory):
            flag = waffle_flag_factory(name='test_flag', everyone=True)
    """
    from waffle import get_waffle_flag_model
    Flag = get_waffle_flag_model()

    created_flags = []

    def create_flag(
        name='test_flag',
        everyone=None,
        percent=None,
        superusers=False,
        staff=False,
        authenticated=False,
        note='',
        **kwargs
    ):
        flag = Flag.objects.create(
            name=name,
            everyone=everyone,
            percent=percent,
            superusers=superusers,
            staff=staff,
            authenticated=authenticated,
            note=note,
            **kwargs
        )
        created_flags.append(flag)
        return flag

    yield create_flag

    # Cleanup
    for flag in created_flags:
        try:
            flag.delete()
        except Exception:
            pass


@pytest.fixture
def org_feature_flag(waffle_flag_factory, org_a):
    """Creates a feature flag targeting Organization A via notes."""
    return waffle_flag_factory(
        name='org_feature',
        everyone=False,
        note=f'org:{org_a.id}:enabled',
    )


@pytest.fixture
def global_enabled_flag(waffle_flag_factory):
    """Creates a globally enabled feature flag."""
    return waffle_flag_factory(
        name='global_enabled',
        everyone=True,
    )


@pytest.fixture
def global_disabled_flag(waffle_flag_factory):
    """Creates a globally disabled feature flag."""
    return waffle_flag_factory(
        name='global_disabled',
        everyone=False,
    )


# =============================================================================
# Mock Request Fixtures
# =============================================================================

@pytest.fixture
def mock_request_factory():
    """Returns a factory for creating mock request objects."""
    from rest_framework.test import APIRequestFactory
    return APIRequestFactory()


@pytest.fixture
def mock_request_org_a(mock_request_factory, user_org_a, org_a):
    """Returns a mock request with user from Organization A."""
    request = mock_request_factory.get('/')
    request.user = user_org_a
    request.organization = org_a
    return request


@pytest.fixture
def mock_request_org_b(mock_request_factory, user_org_b, org_b):
    """Returns a mock request with user from Organization B."""
    request = mock_request_factory.get('/')
    request.user = user_org_b
    request.organization = org_b
    return request


@pytest.fixture
def mock_request_no_org(mock_request_factory, user_no_org):
    """Returns a mock request with user having no organization."""
    request = mock_request_factory.get('/')
    request.user = user_no_org
    return request
