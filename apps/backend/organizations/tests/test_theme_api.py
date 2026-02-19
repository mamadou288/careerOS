"""
Tests for Theme API CRUD operations.

This module tests the Theme API endpoints including:
- CRUD operations (Create, Read, Update, Delete)
- Organization filtering and multi-tenant isolation
- Color validation and normalization
- Logo upload handling
- Permission and authentication requirements
- Edge cases and error handling
"""

import pytest
from unittest.mock import patch, MagicMock
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from app_users.models import AppUser, Role
from app_users.models.role_assignment import UserRoleAssignment
from app_users.models.permission import ResourcePermission, RolePermission
from django.contrib.contenttypes.models import ContentType
from organizations.models import Organization, Theme


pytestmark = pytest.mark.django_db


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def org_a(db):
    """Creates Organization A for API testing."""
    return Organization.objects.create(
        name='Organization A',
        code='ORGA',
        is_active=True,
        language='EN',
    )


@pytest.fixture
def org_b(db):
    """Creates Organization B for API testing."""
    return Organization.objects.create(
        name='Organization B',
        code='ORGB',
        is_active=True,
        language='FR',
    )


@pytest.fixture
def user_a(db, user_password):
    """Creates a user belonging to Organization A."""
    user = AppUser.objects.create_user(
        email='user_a@orga.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def user_b(db, user_password):
    """Creates a user belonging to Organization B."""
    user = AppUser.objects.create_user(
        email='user_b@orgb.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def role(db):
    """Creates a basic role for testing."""
    return Role.objects.create(
        name='Member',
        code='MEMBER',
        is_active=True,
    )


@pytest.fixture
def theme_permission_role(db, org_a):
    """Creates a role with full theme permissions for Organization A."""
    role = Role.objects.create(
        name='Theme Manager',
        code='THEME_MANAGER',
        is_active=True,
    )

    content_type = ContentType.objects.get_for_model(Theme)

    for perm_type, perm_name in [
        ('view', 'View Themes'),
        ('create', 'Create Themes'),
        ('edit', 'Edit Themes'),
        ('delete', 'Delete Themes'),
    ]:
        permission = ResourcePermission.objects.create(
            name=perm_name,
            codename=f'{perm_type}_themes',
            permission_type=perm_type,
            content_type=content_type,
        )
        RolePermission.objects.create(
            role=role,
            permission=permission,
            organization=org_a,
            is_active=True,
        )

    return role


@pytest.fixture
def user_a_with_theme_permissions(db, user_a, org_a, theme_permission_role):
    """Creates user A with theme permissions in Organization A."""
    UserRoleAssignment.objects.create(
        user=user_a,
        role=theme_permission_role,
        organization=org_a,
        is_active=True,
        start_date=timezone.now(),
    )
    return user_a


@pytest.fixture
def user_a_with_org_access(db, user_a, org_a, role):
    """Creates user A with an active role assignment in Organization A."""
    UserRoleAssignment.objects.create(
        user=user_a,
        role=role,
        organization=org_a,
        is_active=True,
        start_date=timezone.now(),
    )
    return user_a


@pytest.fixture
def user_b_with_org_access(db, user_b, org_b, role):
    """Creates user B with an active role assignment in Organization B."""
    UserRoleAssignment.objects.create(
        user=user_b,
        role=role,
        organization=org_b,
        is_active=True,
        start_date=timezone.now(),
    )
    return user_b


@pytest.fixture
def client_for_org_a(api_client, user_a_with_org_access, org_a):
    """Returns an authenticated client with Organization A context."""
    refresh = RefreshToken.for_user(user_a_with_org_access)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_a.id),
    )
    return api_client


@pytest.fixture
def client_for_org_b(api_client, user_b_with_org_access, org_b):
    """Returns an authenticated client with Organization B context."""
    from rest_framework.test import APIClient
    client = APIClient()
    refresh = RefreshToken.for_user(user_b_with_org_access)
    client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_b.id),
    )
    return client


@pytest.fixture
def superuser_client_org_a(api_client, superuser, org_a):
    """Returns a superuser client with Organization A context."""
    refresh = RefreshToken.for_user(superuser)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_a.id),
    )
    return api_client


@pytest.fixture
def superuser_client_org_b(api_client, superuser, org_b):
    """Returns a superuser client with Organization B context."""
    from rest_framework.test import APIClient
    client = APIClient()
    refresh = RefreshToken.for_user(superuser)
    client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(org_b.id),
    )
    return client


@pytest.fixture
def theme_in_org_a(db, org_a):
    """Creates a theme for Organization A."""
    return Theme.objects.create(
        organization=org_a,
        primary_color='#FF5733',
        secondary_color='#33C4FF',
        font_family='Roboto',
        is_active=True,
    )


@pytest.fixture
def theme_in_org_b(db, org_b):
    """Creates a theme for Organization B."""
    return Theme.objects.create(
        organization=org_b,
        primary_color='#00FF00',
        secondary_color='#0000FF',
        font_family='Open Sans',
        is_active=True,
    )


@pytest.fixture
def theme_data():
    """Returns valid theme data for creating/updating themes."""
    return {
        'primary_color': '#FF5733',
        'secondary_color': '#33C4FF',
        'font_family': 'Inter',
        'heading_font_family': 'Montserrat',
        'is_active': True,
    }


@pytest.fixture
def mock_logo_file():
    """Creates a mock logo file for upload testing."""
    return SimpleUploadedFile(
        name='test_logo.png',
        content=b'\x89PNG\r\n\x1a\n' + b'\x00' * 100,  # PNG header + data
        content_type='image/png'
    )


# =============================================================================
# API Endpoint Constants
# =============================================================================

THEMES_URL = '/api/organizations/themes/'


def theme_detail_url(theme_id):
    """Generate URL for theme detail endpoint."""
    return f'{THEMES_URL}{theme_id}/'


# =============================================================================
# List Theme Tests
# =============================================================================

class TestThemeListAPI:
    """Tests for GET /api/organizations/themes/ endpoint."""

    def test_list_themes_returns_org_themes_only(
        self, superuser_client_org_a, theme_in_org_a, theme_in_org_b
    ):
        """Test that list endpoint only returns themes for current organization."""
        response = superuser_client_org_a.get(THEMES_URL)

        assert response.status_code == status.HTTP_200_OK
        theme_ids = [item['id'] for item in response.data]
        assert str(theme_in_org_a.id) in theme_ids
        assert str(theme_in_org_b.id) not in theme_ids

    def test_list_themes_empty_for_org_without_theme(
        self, superuser_client_org_a, theme_in_org_b
    ):
        """Test that list returns empty when organization has no theme."""
        response = superuser_client_org_a.get(THEMES_URL)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 0

    def test_list_themes_unauthenticated(self, api_client):
        """Test that unauthenticated requests are rejected."""
        response = api_client.get(THEMES_URL)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_themes_without_org_context(self, authenticated_client):
        """Test that requests without organization context are rejected."""
        response = authenticated_client.get(THEMES_URL)
        assert response.status_code == status.HTTP_403_FORBIDDEN


# =============================================================================
# Create Theme Tests
# =============================================================================

class TestThemeCreateAPI:
    """Tests for POST /api/organizations/themes/ endpoint."""

    def test_create_theme_success(self, superuser_client_org_a, org_a, theme_data):
        """Test successful theme creation."""
        response = superuser_client_org_a.post(THEMES_URL, theme_data, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        assert Theme.objects.filter(organization=org_a).exists()
        theme = Theme.objects.get(organization=org_a)
        assert theme.primary_color == theme_data['primary_color'].upper()
        assert theme.secondary_color == theme_data['secondary_color'].upper()
        assert theme.font_family == theme_data['font_family']

    def test_create_theme_normalizes_colors_to_uppercase(
        self, superuser_client_org_a, org_a
    ):
        """Test that color values are normalized to uppercase."""
        data = {
            'primary_color': '#ff5733',
            'secondary_color': '#33c4ff',
        }
        response = superuser_client_org_a.post(THEMES_URL, data, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        theme = Theme.objects.get(organization=org_a)
        assert theme.primary_color == '#FF5733'
        assert theme.secondary_color == '#33C4FF'

    def test_create_theme_fails_when_org_already_has_theme(
        self, superuser_client_org_a, theme_in_org_a, theme_data
    ):
        """Test that creating a second theme for same org fails."""
        response = superuser_client_org_a.post(THEMES_URL, theme_data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'already has a theme' in str(response.data).lower()

    def test_create_theme_with_logo_upload(
        self, superuser_client_org_a, org_a, mock_logo_file
    ):
        """Test theme creation with logo file upload."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33C4FF',
            'logo': mock_logo_file,
        }
        response = superuser_client_org_a.post(
            THEMES_URL, data, format='multipart'
        )

        assert response.status_code == status.HTTP_201_CREATED
        theme = Theme.objects.get(organization=org_a)
        assert theme.logo is not None

    def test_create_theme_invalid_primary_color(self, superuser_client_org_a):
        """Test that invalid primary color is rejected."""
        data = {
            'primary_color': 'invalid',
            'secondary_color': '#33C4FF',
        }
        response = superuser_client_org_a.post(THEMES_URL, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'primary_color' in response.data

    def test_create_theme_invalid_secondary_color(self, superuser_client_org_a):
        """Test that invalid secondary color is rejected."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': 'notacolor',
        }
        response = superuser_client_org_a.post(THEMES_URL, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'secondary_color' in response.data

    def test_create_theme_invalid_optional_color(self, superuser_client_org_a):
        """Test that invalid optional colors are rejected."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33C4FF',
            'accent_color': 'bad-color',
        }
        response = superuser_client_org_a.post(THEMES_URL, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'accent_color' in response.data

    def test_create_theme_unauthenticated(self, api_client, theme_data):
        """Test that unauthenticated requests are rejected."""
        response = api_client.post(THEMES_URL, theme_data, format='json')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_theme_without_org_context(self, authenticated_client, theme_data):
        """Test that requests without organization context are rejected."""
        response = authenticated_client.post(THEMES_URL, theme_data, format='json')
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_create_theme_with_all_optional_fields(
        self, superuser_client_org_a, org_a
    ):
        """Test theme creation with all optional fields."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33C4FF',
            'accent_color': '#FFFF00',
            'background_color': '#FFFFFF',
            'text_color': '#000000',
            'font_family': 'Inter',
            'heading_font_family': 'Montserrat',
            'is_active': True,
        }
        response = superuser_client_org_a.post(THEMES_URL, data, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        theme = Theme.objects.get(organization=org_a)
        assert theme.accent_color == '#FFFF00'
        assert theme.background_color == '#FFFFFF'
        assert theme.text_color == '#000000'
        assert theme.heading_font_family == 'Montserrat'


# =============================================================================
# Retrieve Theme Tests
# =============================================================================

class TestThemeRetrieveAPI:
    """Tests for GET /api/organizations/themes/{id}/ endpoint."""

    def test_retrieve_theme_success(self, superuser_client_org_a, theme_in_org_a):
        """Test successful theme retrieval."""
        url = theme_detail_url(theme_in_org_a.id)
        response = superuser_client_org_a.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == str(theme_in_org_a.id)
        assert response.data['primary_color'] == theme_in_org_a.primary_color
        assert response.data['secondary_color'] == theme_in_org_a.secondary_color

    def test_retrieve_theme_includes_logo_url(
        self, superuser_client_org_a, org_a, mock_logo_file
    ):
        """Test that retrieved theme includes logo URL."""
        theme = Theme.objects.create(
            organization=org_a,
            primary_color='#FF5733',
            secondary_color='#33C4FF',
            logo=mock_logo_file,
        )
        url = theme_detail_url(theme.id)
        response = superuser_client_org_a.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert 'logo_url' in response.data
        # Logo URL should be present when logo exists
        assert response.data['logo_url'] is not None

    def test_retrieve_theme_from_other_org_fails(
        self, superuser_client_org_a, theme_in_org_b
    ):
        """Test that retrieving theme from another org returns 404."""
        url = theme_detail_url(theme_in_org_b.id)
        response = superuser_client_org_a.get(url)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_retrieve_nonexistent_theme(self, superuser_client_org_a):
        """Test that retrieving non-existent theme returns 404."""
        import uuid
        url = theme_detail_url(uuid.uuid4())
        response = superuser_client_org_a.get(url)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_retrieve_theme_unauthenticated(self, api_client, theme_in_org_a):
        """Test that unauthenticated requests are rejected."""
        url = theme_detail_url(theme_in_org_a.id)
        response = api_client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# Update Theme Tests
# =============================================================================

class TestThemeUpdateAPI:
    """Tests for PUT /api/organizations/themes/{id}/ endpoint."""

    def test_update_theme_success(self, superuser_client_org_a, theme_in_org_a):
        """Test successful full theme update."""
        url = theme_detail_url(theme_in_org_a.id)
        data = {
            'primary_color': '#000000',
            'secondary_color': '#FFFFFF',
            'font_family': 'Arial',
        }
        response = superuser_client_org_a.put(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        theme_in_org_a.refresh_from_db()
        assert theme_in_org_a.primary_color == '#000000'
        assert theme_in_org_a.secondary_color == '#FFFFFF'
        assert theme_in_org_a.font_family == 'Arial'

    def test_partial_update_theme_success(
        self, superuser_client_org_a, theme_in_org_a
    ):
        """Test successful partial theme update (PATCH)."""
        url = theme_detail_url(theme_in_org_a.id)
        original_secondary = theme_in_org_a.secondary_color
        data = {'primary_color': '#111111'}
        response = superuser_client_org_a.patch(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        theme_in_org_a.refresh_from_db()
        assert theme_in_org_a.primary_color == '#111111'
        assert theme_in_org_a.secondary_color == original_secondary

    def test_update_theme_normalizes_colors(
        self, superuser_client_org_a, theme_in_org_a
    ):
        """Test that updated colors are normalized to uppercase."""
        url = theme_detail_url(theme_in_org_a.id)
        data = {
            'primary_color': '#abcdef',
            'secondary_color': '#fedcba',
        }
        response = superuser_client_org_a.put(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        theme_in_org_a.refresh_from_db()
        assert theme_in_org_a.primary_color == '#ABCDEF'
        assert theme_in_org_a.secondary_color == '#FEDCBA'

    def test_update_theme_with_logo(
        self, superuser_client_org_a, theme_in_org_a, mock_logo_file
    ):
        """Test updating theme with new logo."""
        url = theme_detail_url(theme_in_org_a.id)
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33C4FF',
            'logo': mock_logo_file,
        }
        response = superuser_client_org_a.patch(url, data, format='multipart')

        assert response.status_code == status.HTTP_200_OK
        theme_in_org_a.refresh_from_db()
        assert theme_in_org_a.logo is not None

    def test_update_theme_from_other_org_fails(
        self, superuser_client_org_a, theme_in_org_b
    ):
        """Test that updating theme from another org returns 404."""
        url = theme_detail_url(theme_in_org_b.id)
        data = {'primary_color': '#000000', 'secondary_color': '#FFFFFF'}
        response = superuser_client_org_a.put(url, data, format='json')

        assert response.status_code == status.HTTP_404_NOT_FOUND
        # Verify theme was not modified
        theme_in_org_b.refresh_from_db()
        assert theme_in_org_b.primary_color != '#000000'

    def test_update_theme_invalid_color(
        self, superuser_client_org_a, theme_in_org_a
    ):
        """Test that invalid colors are rejected in update."""
        url = theme_detail_url(theme_in_org_a.id)
        data = {
            'primary_color': 'not-a-color',
            'secondary_color': '#FFFFFF',
        }
        response = superuser_client_org_a.put(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'primary_color' in response.data

    def test_update_theme_unauthenticated(self, api_client, theme_in_org_a):
        """Test that unauthenticated update requests are rejected."""
        url = theme_detail_url(theme_in_org_a.id)
        response = api_client.put(
            url, {'primary_color': '#000000', 'secondary_color': '#FFFFFF'},
            format='json'
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# Delete Theme Tests
# =============================================================================

class TestThemeDeleteAPI:
    """Tests for DELETE /api/organizations/themes/{id}/ endpoint."""

    def test_delete_theme_success(self, superuser_client_org_a, theme_in_org_a):
        """Test successful theme deletion."""
        url = theme_detail_url(theme_in_org_a.id)
        response = superuser_client_org_a.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Theme.objects.filter(id=theme_in_org_a.id).exists()

    def test_delete_theme_from_other_org_fails(
        self, superuser_client_org_a, theme_in_org_b
    ):
        """Test that deleting theme from another org returns 404."""
        url = theme_detail_url(theme_in_org_b.id)
        response = superuser_client_org_a.delete(url)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        # Verify theme was not deleted
        assert Theme.objects.filter(id=theme_in_org_b.id).exists()

    def test_delete_nonexistent_theme(self, superuser_client_org_a):
        """Test that deleting non-existent theme returns 404."""
        import uuid
        url = theme_detail_url(uuid.uuid4())
        response = superuser_client_org_a.delete(url)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_theme_unauthenticated(self, api_client, theme_in_org_a):
        """Test that unauthenticated delete requests are rejected."""
        url = theme_detail_url(theme_in_org_a.id)
        response = api_client.delete(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# Organization Isolation Tests
# =============================================================================

class TestThemeOrganizationIsolation:
    """Tests for multi-tenant data isolation in Theme API."""

    def test_user_cannot_list_themes_from_other_org(
        self, superuser_client_org_a, superuser_client_org_b,
        theme_in_org_a, theme_in_org_b
    ):
        """Test that users only see themes from their own organization."""
        # Org A sees only org A theme
        response_a = superuser_client_org_a.get(THEMES_URL)
        assert response_a.status_code == status.HTTP_200_OK
        theme_ids_a = [item['id'] for item in response_a.data]
        assert str(theme_in_org_a.id) in theme_ids_a
        assert str(theme_in_org_b.id) not in theme_ids_a

        # Org B sees only org B theme
        response_b = superuser_client_org_b.get(THEMES_URL)
        assert response_b.status_code == status.HTTP_200_OK
        theme_ids_b = [item['id'] for item in response_b.data]
        assert str(theme_in_org_b.id) in theme_ids_b
        assert str(theme_in_org_a.id) not in theme_ids_b

    def test_cannot_create_theme_for_other_org(
        self, superuser_client_org_a, org_b, theme_data
    ):
        """Test that theme creation always uses the current org context."""
        # Even if we try to pass org_b, the theme should be created for org_a
        response = superuser_client_org_a.post(THEMES_URL, theme_data, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        # Theme should be created for org_a (from context), not org_b
        assert not Theme.objects.filter(organization=org_b).exists()

    def test_theme_isolation_after_context_switch(
        self, api_client, superuser, org_a, org_b, theme_in_org_a, theme_in_org_b
    ):
        """Test that switching org context changes visible themes."""
        refresh = RefreshToken.for_user(superuser)

        # With org A context
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID=str(org_a.id),
        )
        response_a = api_client.get(THEMES_URL)
        assert response_a.status_code == status.HTTP_200_OK
        theme_ids_a = [item['id'] for item in response_a.data]
        assert str(theme_in_org_a.id) in theme_ids_a
        assert str(theme_in_org_b.id) not in theme_ids_a

        # Switch to org B context
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID=str(org_b.id),
        )
        response_b = api_client.get(THEMES_URL)
        assert response_b.status_code == status.HTTP_200_OK
        theme_ids_b = [item['id'] for item in response_b.data]
        assert str(theme_in_org_b.id) in theme_ids_b
        assert str(theme_in_org_a.id) not in theme_ids_b


# =============================================================================
# Edge Cases and Security Tests
# =============================================================================

class TestThemeAPIEdgeCases:
    """Tests for edge cases in Theme API."""

    def test_accessing_with_nonexistent_organization_context(
        self, db, authenticated_client, theme_in_org_a
    ):
        """Test that accessing with nonexistent org ID is handled."""
        import uuid
        from rest_framework.test import APIClient
        from rest_framework_simplejwt.tokens import RefreshToken
        from app_users.models import AppUser

        user = AppUser.objects.create_user(
            email='edgecase@test.com',
            password='TestPass123!',
            is_active=True,
        )
        user.email_verified = True
        user.save()

        client = APIClient()
        refresh = RefreshToken.for_user(user)
        fake_org_id = uuid.uuid4()
        client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID=str(fake_org_id),
        )

        response = client.get(THEMES_URL)
        # Should be forbidden - user has no access to this org
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_empty_organization_id_header(self, db, user, api_client):
        """Test that empty organization ID header is handled."""
        refresh = RefreshToken.for_user(user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID='',
        )

        response = api_client.get(THEMES_URL)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_invalid_uuid_organization_id(self, db, user, api_client):
        """Test that invalid UUID for organization ID is handled."""
        refresh = RefreshToken.for_user(user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_ORGANIZATION_ID='not-a-valid-uuid',
        )

        response = api_client.get(THEMES_URL)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_sql_injection_in_color_field(self, superuser_client_org_a):
        """Test that SQL injection attempts in color fields are safe."""
        malicious_data = {
            'primary_color': "'; DROP TABLE themes; --",
            'secondary_color': '#FFFFFF',
        }
        response = superuser_client_org_a.post(
            THEMES_URL, malicious_data, format='json'
        )

        # Should fail validation, not crash
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'primary_color' in response.data


# =============================================================================
# Complete CRUD Flow Tests
# =============================================================================

class TestThemeCRUDFlow:
    """End-to-end tests for complete CRUD operations."""

    def test_complete_crud_lifecycle(self, superuser_client_org_a, org_a):
        """Test complete theme lifecycle: create, read, update, delete."""
        # CREATE
        create_data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33C4FF',
            'font_family': 'Inter',
        }
        create_response = superuser_client_org_a.post(
            THEMES_URL, create_data, format='json'
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        theme_id = create_response.data['id']

        # READ
        detail_url = theme_detail_url(theme_id)
        read_response = superuser_client_org_a.get(detail_url)
        assert read_response.status_code == status.HTTP_200_OK
        assert read_response.data['primary_color'] == '#FF5733'

        # UPDATE
        update_data = {
            'primary_color': '#000000',
            'secondary_color': '#FFFFFF',
            'font_family': 'Roboto',
        }
        update_response = superuser_client_org_a.put(
            detail_url, update_data, format='json'
        )
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.data['primary_color'] == '#000000'
        assert update_response.data['font_family'] == 'Roboto'

        # DELETE
        delete_response = superuser_client_org_a.delete(detail_url)
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT

        # Verify deleted
        verify_response = superuser_client_org_a.get(detail_url)
        assert verify_response.status_code == status.HTTP_404_NOT_FOUND

    def test_recreate_theme_after_deletion(self, superuser_client_org_a, org_a):
        """Test that theme can be recreated after deletion."""
        # Create initial theme
        theme_data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33C4FF',
        }
        response1 = superuser_client_org_a.post(THEMES_URL, theme_data, format='json')
        assert response1.status_code == status.HTTP_201_CREATED
        theme_id = response1.data['id']

        # Delete theme
        superuser_client_org_a.delete(theme_detail_url(theme_id))

        # Should be able to create a new theme
        new_theme_data = {
            'primary_color': '#000000',
            'secondary_color': '#FFFFFF',
        }
        response2 = superuser_client_org_a.post(
            THEMES_URL, new_theme_data, format='json'
        )
        assert response2.status_code == status.HTTP_201_CREATED
        assert response2.data['primary_color'] == '#000000'


# =============================================================================
# Response Format Tests
# =============================================================================

class TestThemeAPIResponseFormat:
    """Tests for API response format and structure."""

    def test_list_response_format(self, superuser_client_org_a, theme_in_org_a):
        """Test that list response has correct format."""
        response = superuser_client_org_a.get(THEMES_URL)

        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data, list)
        if len(response.data) > 0:
            theme_data = response.data[0]
            assert 'id' in theme_data
            assert 'organization' in theme_data
            assert 'primary_color' in theme_data
            assert 'secondary_color' in theme_data
            assert 'logo_url' in theme_data
            assert 'created_at' in theme_data
            assert 'updated_at' in theme_data

    def test_detail_response_includes_all_fields(
        self, superuser_client_org_a, theme_in_org_a
    ):
        """Test that detail response includes all expected fields."""
        url = theme_detail_url(theme_in_org_a.id)
        response = superuser_client_org_a.get(url)

        assert response.status_code == status.HTTP_200_OK
        expected_fields = [
            'id', 'organization', 'organization_name',
            'logo', 'logo_url',
            'primary_color', 'secondary_color',
            'accent_color', 'background_color', 'text_color',
            'font_family', 'heading_font_family',
            'is_active', 'created_at', 'updated_at'
        ]
        for field in expected_fields:
            assert field in response.data, f"Missing field: {field}"

    def test_create_response_includes_id(self, superuser_client_org_a, theme_data):
        """Test that create response includes the new theme's ID."""
        response = superuser_client_org_a.post(THEMES_URL, theme_data, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        assert 'id' in response.data
        # Verify ID is a valid UUID
        import uuid
        uuid.UUID(response.data['id'])
