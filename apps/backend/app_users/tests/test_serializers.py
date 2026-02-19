"""
Tests for app_users serializers.

This module tests the user-related serializers including:
- ProfileSerializer
- AppUserSerializer
- AppUserCreateSerializer
- PasswordResetSerializer
- PasswordResetConfirmSerializer
- PasswordChangeSerializer
"""

import pytest
from unittest.mock import Mock, patch
from datetime import timedelta
from django.utils import timezone

from rest_framework.test import APIRequestFactory

from app_users.models import AppUser, Profile, Invitation, Role
from app_users.models.role_assignment import UserRoleAssignment
from app_users.serializers.user_serializers import (
    ProfileSerializer,
    AppUserSerializer,
    AppUserCreateSerializer,
    PasswordResetSerializer,
    PasswordResetConfirmSerializer,
    PasswordChangeSerializer,
)
from app.settings import PASSWORD_MIN_LENGTH


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def request_factory():
    """Returns a DRF APIRequestFactory for creating mock requests."""
    return APIRequestFactory()


@pytest.fixture
def mock_request(request_factory, user):
    """Returns a mock request with an authenticated user."""
    request = request_factory.post('/')
    request.user = user
    request.data = {}
    return request


@pytest.fixture
def role(db):
    """Creates a test role."""
    return Role.objects.create(
        name='Test Role',
        code='TESTROLE',
        is_active=True,
    )


@pytest.fixture
def invitation(db, organization, role, user):
    """Creates a pending invitation."""
    return Invitation.objects.create(
        email='invited@example.com',
        organization=organization,
        role=role,
        status='pending',
        expires_at=timezone.now() + timedelta(days=7),
        created_by=user,
    )


@pytest.fixture
def expired_invitation(db, organization, role, user):
    """Creates an expired invitation."""
    invitation = Invitation(
        email='expired@example.com',
        organization=organization,
        role=role,
        status='pending',
        expires_at=timezone.now() - timedelta(days=1),
        created_by=user,
    )
    # Use update to bypass validation
    invitation.save()
    Invitation.objects.filter(pk=invitation.pk).update(
        expires_at=timezone.now() - timedelta(days=1)
    )
    invitation.refresh_from_db()
    return invitation


# =============================================================================
# ProfileSerializer Tests
# =============================================================================

class TestProfileSerializer:
    """Tests for the ProfileSerializer."""

    def test_serialize_profile(self, profile):
        """Test serializing a profile instance."""
        serializer = ProfileSerializer(profile)
        data = serializer.data

        assert data['id'] == str(profile.id)
        assert data['first_name'] == profile.first_name
        assert data['last_name'] == profile.last_name
        assert data['title'] == profile.title

    def test_serialize_profile_with_null_fields(self, db, user_factory):
        """Test serializing a profile with null optional fields."""
        user = user_factory()
        profile = Profile.objects.create(
            user=user,
            first_name=None,
            last_name=None,
            title=None,
        )
        serializer = ProfileSerializer(profile)
        data = serializer.data

        assert data['first_name'] is None
        assert data['last_name'] is None
        assert data['title'] is None

    def test_profile_serializer_fields(self):
        """Test that ProfileSerializer has the correct fields."""
        serializer = ProfileSerializer()
        assert set(serializer.fields.keys()) == {'id', 'first_name', 'last_name', 'title'}

    def test_deserialize_profile_data(self, user):
        """Test deserializing profile data."""
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'title': 'Engineer',
        }
        serializer = ProfileSerializer(data=data)
        assert serializer.is_valid()
        assert serializer.validated_data['first_name'] == 'John'
        assert serializer.validated_data['last_name'] == 'Doe'
        assert serializer.validated_data['title'] == 'Engineer'


# =============================================================================
# AppUserSerializer Tests
# =============================================================================

class TestAppUserSerializer:
    """Tests for the AppUserSerializer."""

    def test_serialize_user(self, user):
        """Test serializing a user instance."""
        serializer = AppUserSerializer(user)
        data = serializer.data

        assert data['id'] == str(user.id)
        assert data['email'] == user.email
        assert data['is_active'] == user.is_active
        assert data['email_verified'] == user.email_verified
        assert 'profile' in data
        assert 'user_roles' in data

    def test_serialize_user_with_profile(self, user, profile):
        """Test serializing a user with an associated profile."""
        serializer = AppUserSerializer(user)
        data = serializer.data

        assert data['profile'] is not None
        assert data['profile']['first_name'] == profile.first_name
        assert data['profile']['last_name'] == profile.last_name
        assert data['profile']['title'] == profile.title

    def test_serialize_user_without_profile(self, user):
        """Test serializing a user without a profile."""
        serializer = AppUserSerializer(user)
        data = serializer.data

        # Profile should be None if user doesn't have one
        assert data['profile'] is None

    def test_user_serializer_read_only_fields(self):
        """Test that read-only fields are not writable."""
        serializer = AppUserSerializer()
        read_only_fields = serializer.Meta.read_only_fields
        assert 'id' in read_only_fields
        assert 'last_active' in read_only_fields
        assert 'email_verified' in read_only_fields

    def test_serialize_user_with_roles(self, db, user, organization, role):
        """Test serializing a user with role assignments."""
        UserRoleAssignment.objects.create(
            user=user,
            role=role,
            organization=organization,
            is_active=True,
        )
        serializer = AppUserSerializer(user, context={'organization': organization})
        data = serializer.data

        assert 'user_roles' in data
        assert len(data['user_roles']) == 1
        assert data['user_roles'][0]['role']['name'] == role.name

    def test_serialize_user_roles_filtered_by_organization(
        self, db, user, organization, other_organization, role
    ):
        """Test that user_roles are filtered by organization context."""
        # Create roles in both organizations
        UserRoleAssignment.objects.create(
            user=user,
            role=role,
            organization=organization,
            is_active=True,
        )
        other_role = Role.objects.create(name='Other Role', code='OTHERROLE', is_active=True)
        UserRoleAssignment.objects.create(
            user=user,
            role=other_role,
            organization=other_organization,
            is_active=True,
        )

        # Serialize with organization context
        serializer = AppUserSerializer(user, context={'organization': organization})
        data = serializer.data

        assert len(data['user_roles']) == 1
        assert data['user_roles'][0]['role']['name'] == role.name

    def test_serialize_user_roles_without_organization_context(
        self, db, user, organization, role
    ):
        """Test that all user_roles are returned without organization context."""
        UserRoleAssignment.objects.create(
            user=user,
            role=role,
            organization=organization,
            is_active=True,
        )

        # Serialize without organization context
        serializer = AppUserSerializer(user)
        data = serializer.data

        # Should return all role assignments
        assert len(data['user_roles']) >= 1

    def test_serialize_user_excludes_inactive_roles(self, db, user, organization, role):
        """Test that inactive role assignments are excluded."""
        UserRoleAssignment.objects.create(
            user=user,
            role=role,
            organization=organization,
            is_active=False,  # Inactive assignment
        )
        serializer = AppUserSerializer(user, context={'organization': organization})
        data = serializer.data

        assert len(data['user_roles']) == 0

    def test_user_serializer_fields(self):
        """Test that AppUserSerializer has the correct fields."""
        serializer = AppUserSerializer()
        expected_fields = {
            'id', 'email', 'is_active', 'email_verified',
            'last_active', 'profile', 'user_roles'
        }
        assert set(serializer.fields.keys()) == expected_fields


# =============================================================================
# AppUserCreateSerializer Tests
# =============================================================================

class TestAppUserCreateSerializer:
    """Tests for the AppUserCreateSerializer."""

    def test_create_serializer_fields(self):
        """Test that AppUserCreateSerializer has the correct fields."""
        serializer = AppUserCreateSerializer()
        expected_fields = {'id', 'email', 'password', 'is_active', 'profile'}
        assert set(serializer.fields.keys()) == expected_fields

    def test_password_is_write_only(self):
        """Test that password field is write-only."""
        serializer = AppUserCreateSerializer()
        assert serializer.fields['password'].write_only is True

    def test_validate_email_rejects_duplicate(self, db, user, mock_request):
        """Test that duplicate emails are rejected."""
        data = {
            'email': user.email,
            'password': 'ValidPass123!',
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert not serializer.is_valid()
        assert 'email' in serializer.errors
        assert 'already exists' in str(serializer.errors['email'][0])

    def test_validate_email_normalizes_case(self, db, user, mock_request):
        """Test that email validation works case-insensitively."""
        data = {
            'email': user.email.upper(),  # Same email in uppercase
            'password': 'ValidPass123!',
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert not serializer.is_valid()
        assert 'email' in serializer.errors

    @patch('app_users.serializers.user_serializers.settings')
    def test_validate_email_requires_invitation_when_enabled(
        self, mock_settings, db, mock_request
    ):
        """Test that invitation is required when REQUIRE_INVITATION_TO_REGISTER is True."""
        mock_settings.REQUIRE_INVITATION_TO_REGISTER = True
        mock_request.data = {}

        data = {
            'email': 'newuser@example.com',
            'password': 'ValidPass123!',
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert not serializer.is_valid()
        assert 'email' in serializer.errors
        assert 'invitation' in str(serializer.errors['email'][0]).lower()

    @patch('app_users.serializers.user_serializers.settings')
    def test_validate_email_accepts_valid_invitation(
        self, mock_settings, db, mock_request, invitation
    ):
        """Test that valid invitation allows registration."""
        mock_settings.REQUIRE_INVITATION_TO_REGISTER = True
        mock_request.data = {}

        data = {
            'email': invitation.email,
            'password': 'ValidPass123!',
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    @patch('app_users.serializers.user_serializers.settings')
    def test_validate_email_rejects_expired_invitation(
        self, mock_settings, db, mock_request, expired_invitation
    ):
        """Test that expired invitation is rejected."""
        mock_settings.REQUIRE_INVITATION_TO_REGISTER = True
        mock_request.data = {}

        data = {
            'email': expired_invitation.email,
            'password': 'ValidPass123!',
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert not serializer.is_valid()
        assert 'email' in serializer.errors
        assert 'expired' in str(serializer.errors['email'][0]).lower() or \
               'invitation' in str(serializer.errors['email'][0]).lower()

    @patch('app_users.serializers.user_serializers.settings')
    def test_create_user_without_invitation_required(
        self, mock_settings, db, mock_request
    ):
        """Test user creation when invitation is not required."""
        mock_settings.REQUIRE_INVITATION_TO_REGISTER = False
        mock_settings.PASSWORD_MIN_LENGTH = PASSWORD_MIN_LENGTH

        data = {
            'email': 'newuser@example.com',
            'password': 'ValidPass123!',
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        user = serializer.save()
        assert user.email == 'newuser@example.com'
        assert user.check_password('ValidPass123!')
        assert not user.email_verified  # Not verified until confirmation

    @patch('app_users.serializers.user_serializers.settings')
    def test_create_user_with_profile(self, mock_settings, db, mock_request):
        """Test user creation with profile data."""
        mock_settings.REQUIRE_INVITATION_TO_REGISTER = False
        mock_settings.PASSWORD_MIN_LENGTH = PASSWORD_MIN_LENGTH

        data = {
            'email': 'newuser@example.com',
            'password': 'ValidPass123!',
            'profile': {
                'first_name': 'John',
                'last_name': 'Doe',
                'title': 'Developer',
            }
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        user = serializer.save()
        assert user.email == 'newuser@example.com'
        assert hasattr(user, 'profile')
        assert user.profile.first_name == 'John'
        assert user.profile.last_name == 'Doe'
        assert user.profile.title == 'Developer'

    @patch('app_users.serializers.user_serializers.settings')
    def test_create_user_accepts_invitation(
        self, mock_settings, db, mock_request, invitation
    ):
        """Test that creating a user accepts the invitation."""
        mock_settings.REQUIRE_INVITATION_TO_REGISTER = True
        mock_request.data = {}

        data = {
            'email': invitation.email,
            'password': 'ValidPass123!',
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        user = serializer.save()

        # Refresh invitation from database
        invitation.refresh_from_db()
        assert invitation.status == 'accepted'
        assert user.email_verified  # Email auto-verified via invitation

    @patch('app_users.serializers.user_serializers.settings')
    def test_create_user_finds_fallback_invitation(
        self, mock_settings, db, mock_request, invitation
    ):
        """Test that user creation finds invitation even when not in context."""
        mock_settings.REQUIRE_INVITATION_TO_REGISTER = False  # Don't require in validation
        mock_settings.PASSWORD_MIN_LENGTH = PASSWORD_MIN_LENGTH
        mock_request.data = {}

        # Create user with the invited email, without invitation in context
        data = {
            'email': invitation.email,
            'password': 'ValidPass123!',
        }
        serializer = AppUserCreateSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        user = serializer.save()

        # Should find and accept the invitation as fallback
        invitation.refresh_from_db()
        assert invitation.status == 'accepted'
        assert user.email_verified


# =============================================================================
# PasswordResetSerializer Tests
# =============================================================================

class TestPasswordResetSerializer:
    """Tests for the PasswordResetSerializer."""

    def test_password_reset_serializer_fields(self):
        """Test that PasswordResetSerializer has the correct fields."""
        serializer = PasswordResetSerializer()
        assert set(serializer.fields.keys()) == {'email'}

    def test_validate_email_format(self):
        """Test that only valid email formats are accepted."""
        data = {'email': 'invalid-email'}
        serializer = PasswordResetSerializer(data=data)
        assert not serializer.is_valid()
        assert 'email' in serializer.errors

    def test_valid_email_passes_validation(self):
        """Test that valid email format passes validation."""
        data = {'email': 'valid@example.com'}
        serializer = PasswordResetSerializer(data=data)
        assert serializer.is_valid()

    def test_email_is_required(self):
        """Test that email field is required."""
        serializer = PasswordResetSerializer(data={})
        assert not serializer.is_valid()
        assert 'email' in serializer.errors


# =============================================================================
# PasswordResetConfirmSerializer Tests
# =============================================================================

class TestPasswordResetConfirmSerializer:
    """Tests for the PasswordResetConfirmSerializer."""

    def test_password_reset_confirm_serializer_fields(self):
        """Test that PasswordResetConfirmSerializer has the correct fields."""
        serializer = PasswordResetConfirmSerializer()
        assert set(serializer.fields.keys()) == {'uid', 'token', 'password'}

    def test_password_is_write_only(self):
        """Test that password field is write-only."""
        serializer = PasswordResetConfirmSerializer()
        assert serializer.fields['password'].write_only is True

    def test_validate_password_minimum_length(self):
        """Test that password must meet minimum length requirement."""
        data = {
            'uid': 'valid-uid',
            'token': 'valid-token',
            'password': 'short',
        }
        serializer = PasswordResetConfirmSerializer(data=data)
        assert not serializer.is_valid()
        assert 'password' in serializer.errors

    def test_validate_password_meets_length_requirement(self):
        """Test that password meeting length requirement passes validation."""
        data = {
            'uid': 'valid-uid',
            'token': 'valid-token',
            'password': 'ValidPass123!',
        }
        serializer = PasswordResetConfirmSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_all_fields_required(self):
        """Test that all fields are required."""
        serializer = PasswordResetConfirmSerializer(data={})
        assert not serializer.is_valid()
        assert 'uid' in serializer.errors
        assert 'token' in serializer.errors
        assert 'password' in serializer.errors


# =============================================================================
# PasswordChangeSerializer Tests
# =============================================================================

class TestPasswordChangeSerializer:
    """Tests for the PasswordChangeSerializer."""

    def test_password_change_serializer_fields(self):
        """Test that PasswordChangeSerializer has the correct fields."""
        serializer = PasswordChangeSerializer()
        assert set(serializer.fields.keys()) == {'current_password', 'new_password'}

    def test_passwords_are_write_only(self):
        """Test that password fields are write-only."""
        serializer = PasswordChangeSerializer()
        assert serializer.fields['current_password'].write_only is True
        assert serializer.fields['new_password'].write_only is True

    def test_validate_current_password_correct(self, user, mock_request, valid_password):
        """Test that correct current password passes validation."""
        data = {
            'current_password': valid_password,
            'new_password': 'NewValidPass123!',
        }
        serializer = PasswordChangeSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_validate_current_password_incorrect(self, user, mock_request):
        """Test that incorrect current password fails validation."""
        data = {
            'current_password': 'WrongPassword123!',
            'new_password': 'NewValidPass123!',
        }
        serializer = PasswordChangeSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert not serializer.is_valid()
        assert 'current_password' in serializer.errors
        assert 'incorrect' in str(serializer.errors['current_password'][0]).lower()

    def test_validate_new_password_minimum_length(self, user, mock_request, valid_password):
        """Test that new password must meet minimum length requirement."""
        data = {
            'current_password': valid_password,
            'new_password': 'short',
        }
        serializer = PasswordChangeSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert not serializer.is_valid()
        assert 'new_password' in serializer.errors

    def test_validate_new_password_different_from_current(
        self, user, mock_request, valid_password
    ):
        """Test that new password must be different from current password."""
        data = {
            'current_password': valid_password,
            'new_password': valid_password,  # Same as current
        }
        serializer = PasswordChangeSerializer(
            data=data,
            context={'request': mock_request}
        )
        assert not serializer.is_valid()
        assert 'new_password' in serializer.errors
        assert 'different' in str(serializer.errors['new_password'][0]).lower()

    def test_all_fields_required(self):
        """Test that all fields are required."""
        serializer = PasswordChangeSerializer(data={})
        assert not serializer.is_valid()
        assert 'current_password' in serializer.errors
        assert 'new_password' in serializer.errors


# =============================================================================
# Edge Cases and Integration Tests
# =============================================================================

class TestSerializerEdgeCases:
    """Tests for edge cases and error handling in serializers."""

    def test_app_user_serializer_handles_missing_profile_gracefully(self, db, user_factory):
        """Test that AppUserSerializer handles users without profiles."""
        user = user_factory()
        # Ensure no profile exists
        Profile.objects.filter(user=user).delete()

        serializer = AppUserSerializer(user)
        data = serializer.data

        assert data['profile'] is None

    def test_serializer_handles_special_characters_in_email(self, db, mock_request):
        """Test that serializer handles special characters in email."""
        with patch('app_users.serializers.user_serializers.settings') as mock_settings:
            mock_settings.REQUIRE_INVITATION_TO_REGISTER = False
            mock_settings.PASSWORD_MIN_LENGTH = PASSWORD_MIN_LENGTH

            data = {
                'email': 'user+tag@example.com',
                'password': 'ValidPass123!',
            }
            serializer = AppUserCreateSerializer(
                data=data,
                context={'request': mock_request}
            )
            assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_profile_serializer_allows_empty_strings(self):
        """Test that ProfileSerializer allows empty string values."""
        data = {
            'first_name': '',
            'last_name': '',
            'title': '',
        }
        serializer = ProfileSerializer(data=data)
        assert serializer.is_valid()

    def test_multiple_users_serialization(self, db, user_factory, profile_factory):
        """Test serializing multiple users."""
        users = []
        for i in range(3):
            user = user_factory(email=f'user{i}@example.com')
            profile_factory(
                user=user,
                first_name=f'User{i}',
                last_name='Test',
            )
            users.append(user)

        serializer = AppUserSerializer(users, many=True)
        data = serializer.data

        assert len(data) == 3
        for i, user_data in enumerate(data):
            assert user_data['email'] == f'user{i}@example.com'
            assert user_data['profile']['first_name'] == f'User{i}'
