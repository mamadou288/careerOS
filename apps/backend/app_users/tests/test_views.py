"""
Tests for user view and API endpoints.

This module tests the user-related API endpoints including:
- User registration (RegisterAPIView)
- User profile (UserProfileAPIView)
- User list (UserListAPIView)
- User detail (UserDetailAPIView)
- Role assignment and removal (UserRoleAssignAPIView, UserRoleRemoveAPIView)
"""

import pytest
from unittest.mock import patch, MagicMock
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from rest_framework import status

from app_users.models import AppUser, Profile, Role
from app_users.models.role_assignment import UserRoleAssignment
from app_users.models.permission import ResourcePermission, RolePermission
from organizations.models import Organization


pytestmark = pytest.mark.django_db


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def role(db):
    """Creates a basic role for testing."""
    return Role.objects.create(
        name='Test Role',
        code='TEST_ROLE',
        is_active=True,
    )


@pytest.fixture
def admin_role(db):
    """Creates an admin role with manage permissions."""
    return Role.objects.create(
        name='Admin',
        code='ADMIN',
        is_active=True,
    )


@pytest.fixture
def user_with_org_access(db, user, organization, role):
    """Creates a user with an active role assignment in an organization."""
    UserRoleAssignment.objects.create(
        user=user,
        role=role,
        organization=organization,
        is_active=True,
        start_date=timezone.now(),
    )
    return user


@pytest.fixture
def user_with_admin_access(db, user, organization, admin_role):
    """Creates a user with admin role in an organization."""
    # Create permission for managing users
    content_type = ContentType.objects.get_for_model(AppUser)
    permission = ResourcePermission.objects.create(
        name='Manage Users',
        codename='manage_appusers',
        permission_type='manage',
        content_type=content_type,
    )

    # Assign admin role to user
    assignment = UserRoleAssignment.objects.create(
        user=user,
        role=admin_role,
        organization=organization,
        is_active=True,
        start_date=timezone.now(),
    )

    # Grant permission to role in organization
    RolePermission.objects.create(
        role=admin_role,
        permission=permission,
        organization=organization,
        is_active=True,
    )

    return user


@pytest.fixture
def view_users_permission(db, role, organization):
    """Creates view permission for users and assigns it to the role."""
    content_type = ContentType.objects.get_for_model(AppUser)
    permission = ResourcePermission.objects.create(
        name='View Users',
        codename='view_appusers',
        permission_type='view',
        content_type=content_type,
    )
    RolePermission.objects.create(
        role=role,
        permission=permission,
        organization=organization,
        is_active=True,
    )
    return permission


@pytest.fixture
def other_user(db, user_password):
    """Creates another user for testing."""
    user = AppUser.objects.create_user(
        email='other@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def other_user_with_org_access(db, other_user, organization, role):
    """Creates another user with org access."""
    UserRoleAssignment.objects.create(
        user=other_user,
        role=role,
        organization=organization,
        is_active=True,
        start_date=timezone.now(),
    )
    return other_user


@pytest.fixture
def authenticated_client_with_org(api_client, user_with_org_access, organization):
    """Returns an authenticated client with organization context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user_with_org_access)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(organization.id),
    )
    return api_client


@pytest.fixture
def admin_client_with_org(api_client, user_with_admin_access, organization):
    """Returns an authenticated admin client with organization context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user_with_admin_access)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(organization.id),
    )
    return api_client


@pytest.fixture
def superuser_client(api_client, superuser, organization):
    """Returns a superuser client with organization context."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(superuser)
    api_client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
        HTTP_X_ORGANIZATION_ID=str(organization.id),
    )
    return api_client


# =============================================================================
# Register API Tests
# =============================================================================

class TestRegisterAPIView:
    """Tests for user registration endpoint."""

    @patch('app_users.views.user_views.SimpleEmailService')
    def test_register_with_valid_data_without_invitation(
        self, mock_email_service, api_client, settings
    ):
        """Test successful registration when invitations are not required."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False
        settings.REQUIRE_EMAIL_VERIFICATION = True

        mock_service = MagicMock()
        mock_email_service.return_value = mock_service

        response = api_client.post('/api/register/', {
            'email': 'newuser@example.com',
            'password': 'ValidPass123!',
        })

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['message'] == 'User registered successfully.'
        assert 'user' in response.data
        assert response.data['user']['email'] == 'newuser@example.com'
        assert response.data['email_verification_required'] is True

        # Verify user was created
        assert AppUser.objects.filter(email='newuser@example.com').exists()

    @patch('app_users.views.user_views.SimpleEmailService')
    def test_register_sends_verification_email(
        self, mock_email_service, api_client, settings
    ):
        """Test that verification email is sent on registration."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False
        settings.REQUIRE_EMAIL_VERIFICATION = True

        mock_service = MagicMock()
        mock_email_service.return_value = mock_service

        response = api_client.post('/api/register/', {
            'email': 'verify@example.com',
            'password': 'ValidPass123!',
        })

        assert response.status_code == status.HTTP_201_CREATED
        mock_service.send_verification_email.assert_called_once()

    def test_register_with_existing_email_returns_400(self, api_client, user, settings):
        """Test that registering with existing email fails."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        response = api_client.post('/api/register/', {
            'email': user.email,
            'password': 'ValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'email' in response.data

    def test_register_with_missing_email_returns_400(self, api_client, settings):
        """Test that registration without email fails."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        response = api_client.post('/api/register/', {
            'password': 'ValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_with_missing_password_returns_400(self, api_client, settings):
        """Test that registration without password fails."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        response = api_client.post('/api/register/', {
            'email': 'newuser@example.com',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_with_invalid_email_returns_400(self, api_client, settings):
        """Test that registration with invalid email fails."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        response = api_client.post('/api/register/', {
            'email': 'invalid-email',
            'password': 'ValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @patch('app_users.views.user_views.SimpleEmailService')
    def test_register_with_profile_data(
        self, mock_email_service, api_client, settings
    ):
        """Test registration with profile data included."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False
        settings.REQUIRE_EMAIL_VERIFICATION = False

        mock_service = MagicMock()
        mock_email_service.return_value = mock_service

        response = api_client.post('/api/register/', {
            'email': 'withprofile@example.com',
            'password': 'ValidPass123!',
            'profile': {
                'first_name': 'John',
                'last_name': 'Doe',
            }
        }, format='json')

        assert response.status_code == status.HTTP_201_CREATED

        # Verify profile was created
        user = AppUser.objects.get(email='withprofile@example.com')
        assert hasattr(user, 'profile')
        assert user.profile.first_name == 'John'
        assert user.profile.last_name == 'Doe'

    def test_register_requires_invitation_when_enabled(
        self, api_client, settings
    ):
        """Test that registration fails without invitation when required."""
        settings.REQUIRE_INVITATION_TO_REGISTER = True

        response = api_client.post('/api/register/', {
            'email': 'noinvite@example.com',
            'password': 'ValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'invitation' in str(response.data).lower()

    def test_register_is_publicly_accessible(self, api_client, settings):
        """Test that register endpoint doesn't require authentication."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        # No authentication headers set
        response = api_client.post('/api/register/', {
            'email': 'public@example.com',
            'password': 'ValidPass123!',
        })

        # Should not return 401 Unauthorized
        assert response.status_code != status.HTTP_401_UNAUTHORIZED


# =============================================================================
# User Profile API Tests
# =============================================================================

class TestUserProfileAPIView:
    """Tests for user profile endpoint."""

    def test_get_profile_returns_current_user_data(self, authenticated_client, user):
        """Test that profile endpoint returns current user's data."""
        response = authenticated_client.get('/api/profile/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == user.email
        assert 'id' in response.data

    def test_get_profile_unauthenticated_returns_401(self, api_client):
        """Test that unauthenticated request returns 401."""
        response = api_client.get('/api/profile/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_profile_includes_user_roles_with_organization(
        self, authenticated_client_with_org, user_with_org_access, organization, role
    ):
        """Test that profile includes user roles for the organization."""
        response = authenticated_client_with_org.get('/api/profile/')

        assert response.status_code == status.HTTP_200_OK
        assert 'user_roles' in response.data

    def test_get_profile_includes_profile_data(self, authenticated_client, user_with_profile):
        """Test that profile includes profile nested data."""
        # Use client for user_with_profile
        from rest_framework_simplejwt.tokens import RefreshToken
        from rest_framework.test import APIClient
        client = APIClient()
        refresh = RefreshToken.for_user(user_with_profile)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        response = client.get('/api/profile/')

        assert response.status_code == status.HTTP_200_OK
        assert 'profile' in response.data
        assert response.data['profile']['first_name'] == 'Test'

    def test_get_profile_with_invalid_token_returns_401(self, api_client):
        """Test that invalid token returns 401."""
        api_client.credentials(HTTP_AUTHORIZATION='Bearer invalid-token')

        response = api_client.get('/api/profile/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# User List API Tests
# =============================================================================

class TestUserListAPIView:
    """Tests for user list endpoint."""

    def test_list_users_requires_authentication(self, api_client):
        """Test that user list requires authentication."""
        response = api_client.get('/api/users/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_users_requires_organization_context(self, authenticated_client):
        """Test that user list requires organization context."""
        response = authenticated_client.get('/api/users/')

        # Without organization context, should return 403 (permission denied)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_list_users_with_permission_returns_users(
        self, admin_client_with_org, user_with_admin_access,
        other_user_with_org_access, organization
    ):
        """Test that admin can list users in their organization."""
        response = admin_client_with_org.get('/api/users/')

        assert response.status_code == status.HTTP_200_OK
        # Should return users with role assignments in the organization
        emails = [u['email'] for u in response.data]
        assert user_with_admin_access.email in emails

    def test_list_users_only_shows_users_in_organization(
        self, superuser_client, user_with_org_access, other_user, organization
    ):
        """Test that only users with role assignments in the org are shown."""
        # other_user has no role assignment in the organization
        response = superuser_client.get('/api/users/')

        assert response.status_code == status.HTTP_200_OK
        emails = [u['email'] for u in response.data]
        # user_with_org_access should be in the list
        assert user_with_org_access.email in emails
        # other_user without org access should not be in the list
        assert other_user.email not in emails

    def test_superuser_can_list_users(self, superuser_client, user_with_org_access):
        """Test that superuser can list users."""
        response = superuser_client.get('/api/users/')

        assert response.status_code == status.HTTP_200_OK

    def test_list_users_without_permission_returns_403(
        self, authenticated_client_with_org
    ):
        """Test that user without view permission cannot list users."""
        # authenticated_client_with_org has role but no view_users permission
        response = authenticated_client_with_org.get('/api/users/')

        assert response.status_code == status.HTTP_403_FORBIDDEN


# =============================================================================
# User Detail API Tests
# =============================================================================

class TestUserDetailAPIView:
    """Tests for user detail endpoint."""

    def test_get_user_detail_requires_authentication(self, api_client, user):
        """Test that user detail requires authentication."""
        response = api_client.get(f'/api/users/{user.id}/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_user_detail_requires_organization(self, authenticated_client, user):
        """Test that user detail requires organization context."""
        response = authenticated_client.get(f'/api/users/{user.id}/')

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_get_user_detail(
        self, superuser_client, user_with_org_access
    ):
        """Test that superuser can get user detail."""
        response = superuser_client.get(f'/api/users/{user_with_org_access.id}/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == user_with_org_access.email

    def test_admin_can_get_user_detail(
        self, admin_client_with_org, other_user_with_org_access
    ):
        """Test that admin can get user detail."""
        response = admin_client_with_org.get(
            f'/api/users/{other_user_with_org_access.id}/'
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == other_user_with_org_access.email

    def test_get_nonexistent_user_returns_404(self, superuser_client):
        """Test that getting nonexistent user returns 404."""
        import uuid
        fake_id = uuid.uuid4()

        response = superuser_client.get(f'/api/users/{fake_id}/')

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_user_with_permission(
        self, superuser_client, user_with_org_access
    ):
        """Test that superuser can update user."""
        response = superuser_client.patch(
            f'/api/users/{user_with_org_access.id}/',
            {'is_active': False},
            format='json'
        )

        assert response.status_code == status.HTTP_200_OK

        # Verify the update
        user_with_org_access.refresh_from_db()
        assert user_with_org_access.is_active is False

    def test_delete_user_with_permission(
        self, superuser_client, other_user_with_org_access
    ):
        """Test that superuser can delete user."""
        user_id = other_user_with_org_access.id

        response = superuser_client.delete(f'/api/users/{user_id}/')

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify user was deleted
        assert not AppUser.objects.filter(id=user_id).exists()

    def test_update_user_without_permission_returns_403(
        self, authenticated_client_with_org, other_user_with_org_access
    ):
        """Test that user without edit permission cannot update."""
        response = authenticated_client_with_org.patch(
            f'/api/users/{other_user_with_org_access.id}/',
            {'is_active': False},
            format='json'
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_user_not_in_organization_returns_404(
        self, superuser_client, other_user, organization
    ):
        """Test that user not in organization returns 404."""
        # other_user has no role assignment in the organization
        response = superuser_client.get(f'/api/users/{other_user.id}/')

        assert response.status_code == status.HTTP_404_NOT_FOUND


# =============================================================================
# User Role Assignment API Tests
# =============================================================================

class TestUserRoleAssignAPIView:
    """Tests for user role assignment endpoint."""

    def test_assign_role_requires_authentication(self, api_client, user, role, organization):
        """Test that role assignment requires authentication."""
        response = api_client.post(
            f'/api/users/{user.id}/assign-role/',
            {'role_id': str(role.id), 'organization_id': str(organization.id)},
            format='json'
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_assign_role_requires_organization_context(
        self, authenticated_client, user, role, organization
    ):
        """Test that role assignment requires organization context."""
        response = authenticated_client.post(
            f'/api/users/{user.id}/assign-role/',
            {'role_id': str(role.id), 'organization_id': str(organization.id)},
            format='json'
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_can_assign_role(
        self, superuser_client, user_with_org_access, admin_role, organization
    ):
        """Test that superuser can assign a role to a user."""
        response = superuser_client.post(
            f'/api/users/{user_with_org_access.id}/assign-role/',
            {
                'role_id': str(admin_role.id),
                'organization_id': str(organization.id)
            },
            format='json'
        )

        assert response.status_code == status.HTTP_201_CREATED

        # Verify role assignment
        assert UserRoleAssignment.objects.filter(
            user=user_with_org_access,
            role=admin_role,
            organization=organization,
        ).exists()

    def test_assign_role_with_dates(
        self, superuser_client, user_with_org_access, admin_role, organization
    ):
        """Test role assignment with start and end dates."""
        start_date = timezone.now()
        end_date = timezone.now() + timezone.timedelta(days=30)

        response = superuser_client.post(
            f'/api/users/{user_with_org_access.id}/assign-role/',
            {
                'role_id': str(admin_role.id),
                'organization_id': str(organization.id),
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
            },
            format='json'
        )

        assert response.status_code == status.HTTP_201_CREATED

        assignment = UserRoleAssignment.objects.get(
            user=user_with_org_access,
            role=admin_role,
            organization=organization,
        )
        assert assignment.end_date is not None

    def test_assign_nonexistent_role_returns_404(
        self, superuser_client, user_with_org_access, organization
    ):
        """Test that assigning nonexistent role returns 404."""
        import uuid
        fake_role_id = uuid.uuid4()

        response = superuser_client.post(
            f'/api/users/{user_with_org_access.id}/assign-role/',
            {
                'role_id': str(fake_role_id),
                'organization_id': str(organization.id)
            },
            format='json'
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_assign_role_without_role_id_returns_400(
        self, superuser_client, user_with_org_access, organization
    ):
        """Test that missing role_id returns 400."""
        response = superuser_client.post(
            f'/api/users/{user_with_org_access.id}/assign-role/',
            {'organization_id': str(organization.id)},
            format='json'
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_assign_role_wrong_organization_returns_400(
        self, superuser_client, user_with_org_access, role, organization, other_organization
    ):
        """Test that organization mismatch returns 400."""
        response = superuser_client.post(
            f'/api/users/{user_with_org_access.id}/assign-role/',
            {
                'role_id': str(role.id),
                'organization_id': str(other_organization.id)  # Different from context
            },
            format='json'
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST


# =============================================================================
# User Role Remove API Tests
# =============================================================================

class TestUserRoleRemoveAPIView:
    """Tests for user role removal endpoint."""

    def test_remove_role_requires_authentication(
        self, api_client, user_with_org_access, role, organization
    ):
        """Test that role removal requires authentication."""
        response = api_client.post(
            f'/api/users/{user_with_org_access.id}/remove-role/',
            {'role_id': str(role.id), 'organization_id': str(organization.id)},
            format='json'
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_superuser_can_remove_role(
        self, superuser_client, user_with_org_access, role, organization
    ):
        """Test that superuser can remove a role from a user."""
        # Verify role assignment exists
        assert UserRoleAssignment.objects.filter(
            user=user_with_org_access,
            role=role,
            organization=organization,
        ).exists()

        response = superuser_client.post(
            f'/api/users/{user_with_org_access.id}/remove-role/',
            {
                'role_id': str(role.id),
                'organization_id': str(organization.id)
            },
            format='json'
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify role was removed
        assert not UserRoleAssignment.objects.filter(
            user=user_with_org_access,
            role=role,
            organization=organization,
            is_active=True,
        ).exists()

    def test_remove_nonexistent_role_returns_404(
        self, superuser_client, user_with_org_access, organization
    ):
        """Test that removing nonexistent role returns 404."""
        import uuid
        fake_role_id = uuid.uuid4()

        response = superuser_client.post(
            f'/api/users/{user_with_org_access.id}/remove-role/',
            {
                'role_id': str(fake_role_id),
                'organization_id': str(organization.id)
            },
            format='json'
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_remove_role_without_role_id_returns_400(
        self, superuser_client, user_with_org_access, organization
    ):
        """Test that missing role_id returns 400."""
        response = superuser_client.post(
            f'/api/users/{user_with_org_access.id}/remove-role/',
            {'organization_id': str(organization.id)},
            format='json'
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_remove_role_requires_organization_context(
        self, authenticated_client, user_with_org_access, role, organization
    ):
        """Test that role removal requires organization context."""
        response = authenticated_client.post(
            f'/api/users/{user_with_org_access.id}/remove-role/',
            {
                'role_id': str(role.id),
                'organization_id': str(organization.id)
            },
            format='json'
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN


# =============================================================================
# Edge Cases and Security Tests
# =============================================================================

class TestUserViewsEdgeCases:
    """Tests for edge cases and security scenarios."""

    def test_sql_injection_in_email_handled(self, api_client, settings):
        """Test that SQL injection attempts are handled safely."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        response = api_client.post('/api/register/', {
            'email': "test'; DROP TABLE users;--@example.com",
            'password': 'ValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_very_long_email_handled(self, api_client, settings):
        """Test that very long email is handled."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        long_email = 'a' * 500 + '@example.com'
        response = api_client.post('/api/register/', {
            'email': long_email,
            'password': 'ValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_invalid_uuid_in_url_returns_error(self, superuser_client):
        """Test that invalid UUID in URL is handled."""
        response = superuser_client.get('/api/users/not-a-uuid/')

        # Should return 404 since URL pattern won't match
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_empty_request_body_handled(self, api_client, settings):
        """Test that empty request body is handled."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        response = api_client.post('/api/register/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_null_values_handled(self, api_client, settings):
        """Test that null values are handled."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        response = api_client.post('/api/register/', {
            'email': None,
            'password': None,
        }, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_content_type_json_accepted(self, api_client, settings):
        """Test that JSON content type is accepted."""
        settings.REQUIRE_INVITATION_TO_REGISTER = False

        response = api_client.post(
            '/api/register/',
            data={'email': 'json@example.com', 'password': 'ValidPass123!'},
            format='json'
        )

        # Should not fail due to content type
        assert response.status_code in [status.HTTP_201_CREATED, status.HTTP_400_BAD_REQUEST]


# =============================================================================
# Organization Isolation Tests
# =============================================================================

class TestOrganizationIsolation:
    """Tests for multi-tenant organization isolation."""

    def test_users_from_other_org_not_visible(
        self, db, superuser_client, user_with_org_access,
        other_organization, other_user, role
    ):
        """Test that users from other organizations are not visible."""
        # Assign other_user to other_organization
        UserRoleAssignment.objects.create(
            user=other_user,
            role=role,
            organization=other_organization,
            is_active=True,
            start_date=timezone.now(),
        )

        # List users in first organization
        response = superuser_client.get('/api/users/')

        assert response.status_code == status.HTTP_200_OK
        emails = [u['email'] for u in response.data]
        # other_user should not be in the list (different org)
        assert other_user.email not in emails

    def test_cannot_access_user_from_other_org(
        self, db, superuser_client, other_user, role, other_organization
    ):
        """Test that user from other organization cannot be accessed."""
        # Assign other_user to other_organization only
        UserRoleAssignment.objects.create(
            user=other_user,
            role=role,
            organization=other_organization,
            is_active=True,
            start_date=timezone.now(),
        )

        response = superuser_client.get(f'/api/users/{other_user.id}/')

        assert response.status_code == status.HTTP_404_NOT_FOUND


# =============================================================================
# Expired Role Assignment Tests
# =============================================================================

class TestExpiredRoleAssignments:
    """Tests for handling expired role assignments."""

    def test_user_with_expired_role_not_in_list(
        self, db, superuser_client, other_user, role, organization
    ):
        """Test that user with expired role assignment is not listed."""
        # Create expired role assignment
        UserRoleAssignment.objects.create(
            user=other_user,
            role=role,
            organization=organization,
            is_active=True,
            start_date=timezone.now() - timezone.timedelta(days=30),
            end_date=timezone.now() - timezone.timedelta(days=1),  # Expired
        )

        response = superuser_client.get('/api/users/')

        assert response.status_code == status.HTTP_200_OK
        emails = [u['email'] for u in response.data]
        assert other_user.email not in emails

    def test_user_with_future_start_date_not_in_list(
        self, db, superuser_client, other_user, role, organization
    ):
        """Test that user with future start date is not listed."""
        # Create role assignment with future start date
        UserRoleAssignment.objects.create(
            user=other_user,
            role=role,
            organization=organization,
            is_active=True,
            start_date=timezone.now() + timezone.timedelta(days=1),  # Future
        )

        response = superuser_client.get('/api/users/')

        assert response.status_code == status.HTTP_200_OK
        emails = [u['email'] for u in response.data]
        assert other_user.email not in emails

    def test_inactive_role_assignment_not_in_list(
        self, db, superuser_client, other_user, role, organization
    ):
        """Test that user with inactive role assignment is not listed."""
        # Create inactive role assignment
        UserRoleAssignment.objects.create(
            user=other_user,
            role=role,
            organization=organization,
            is_active=False,  # Inactive
            start_date=timezone.now(),
        )

        response = superuser_client.get('/api/users/')

        assert response.status_code == status.HTTP_200_OK
        emails = [u['email'] for u in response.data]
        assert other_user.email not in emails
