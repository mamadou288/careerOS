"""
Tests for app_users models.

This module tests the AppUser, Profile, and AppUserManager models,
covering field validation, methods, and business logic.
"""

import uuid
import pytest
from datetime import timedelta
from django.utils import timezone
from django.core.exceptions import ValidationError

from app_users.models import AppUser, Profile
from app.settings import (
    MAX_LOGIN_ATTEMPTS,
    ACCOUNT_LOCKOUT_MINUTES,
    PASSWORD_EXPIRY_DAYS,
    TOKEN_EXPIRY_HOURS,
    PASSWORD_MIN_LENGTH,
)


# =============================================================================
# AppUserManager Tests
# =============================================================================

class TestAppUserManager:
    """Tests for the AppUserManager custom manager."""

    def test_create_user_with_email(self, db, valid_password):
        """Test creating a user with a valid email and password."""
        user = AppUser.objects.create_user(
            email='newuser@example.com',
            password=valid_password
        )
        assert user.email == 'newuser@example.com'
        assert user.check_password(valid_password)
        assert not user.is_staff
        assert not user.is_superuser
        assert user.is_active

    def test_create_user_normalizes_email(self, db, valid_password):
        """Test that email is normalized (lowercase domain)."""
        user = AppUser.objects.create_user(
            email='User@EXAMPLE.COM',
            password=valid_password
        )
        assert user.email == 'User@example.com'

    def test_create_user_without_email_raises_error(self, db, valid_password):
        """Test that creating a user without email raises ValueError."""
        with pytest.raises(ValueError, match="Email field must be set"):
            AppUser.objects.create_user(email='', password=valid_password)

    def test_create_superuser(self, db, valid_password):
        """Test creating a superuser with correct flags."""
        user = AppUser.objects.create_superuser(
            email='admin@example.com',
            password=valid_password
        )
        assert user.email == 'admin@example.com'
        assert user.is_staff
        assert user.is_superuser
        assert user.is_active

    def test_create_superuser_without_is_staff_raises_error(self, db, valid_password):
        """Test that superuser must have is_staff=True."""
        with pytest.raises(ValueError, match="is_staff=True"):
            AppUser.objects.create_superuser(
                email='admin@example.com',
                password=valid_password,
                is_staff=False
            )

    def test_create_superuser_without_is_superuser_raises_error(self, db, valid_password):
        """Test that superuser must have is_superuser=True."""
        with pytest.raises(ValueError, match="is_superuser=True"):
            AppUser.objects.create_superuser(
                email='admin@example.com',
                password=valid_password,
                is_superuser=False
            )


class TestAppUserManagerPasswordValidation:
    """Tests for password validation in AppUserManager."""

    def test_password_too_short_raises_error(self, db):
        """Test that passwords shorter than minimum length are rejected."""
        with pytest.raises(ValidationError, match=f"at least {PASSWORD_MIN_LENGTH} characters"):
            AppUser.objects.create_user(
                email='test@example.com',
                password='Ab1!'
            )

    def test_password_without_uppercase_raises_error(self, db):
        """Test that passwords without uppercase letters are rejected."""
        with pytest.raises(ValidationError, match="uppercase letter"):
            AppUser.objects.create_user(
                email='test@example.com',
                password='validpass123!'
            )

    def test_password_without_lowercase_raises_error(self, db):
        """Test that passwords without lowercase letters are rejected."""
        with pytest.raises(ValidationError, match="lowercase letter"):
            AppUser.objects.create_user(
                email='test@example.com',
                password='VALIDPASS123!'
            )

    def test_password_without_digit_raises_error(self, db):
        """Test that passwords without digits are rejected."""
        with pytest.raises(ValidationError, match="number"):
            AppUser.objects.create_user(
                email='test@example.com',
                password='ValidPass!!!'
            )

    def test_password_without_special_char_raises_error(self, db):
        """Test that passwords without special characters are rejected."""
        with pytest.raises(ValidationError, match="special character"):
            AppUser.objects.create_user(
                email='test@example.com',
                password='ValidPass123'
            )

    def test_valid_password_passes_validation(self, db, valid_password):
        """Test that valid passwords pass all validation checks."""
        user = AppUser.objects.create_user(
            email='test@example.com',
            password=valid_password
        )
        assert user.check_password(valid_password)


# =============================================================================
# AppUser Model Tests
# =============================================================================

class TestAppUserModel:
    """Tests for the AppUser model fields and basic functionality."""

    def test_user_has_uuid_primary_key(self, user):
        """Test that user has a UUID primary key."""
        assert isinstance(user.id, uuid.UUID)

    def test_user_str_returns_email(self, user):
        """Test that __str__ returns the email."""
        assert str(user) == user.email

    def test_user_email_is_unique(self, db, valid_password, user):
        """Test that duplicate emails are rejected."""
        with pytest.raises(Exception):  # IntegrityError or ValidationError
            AppUser.objects.create_user(
                email=user.email,
                password=valid_password
            )

    def test_user_defaults(self, user):
        """Test default values for user fields."""
        assert user.failed_login_attempts == 0
        assert user.last_failed_login is None
        assert user.account_locked_until is None
        assert user.force_password_change is False

    def test_user_timestamps_auto_set(self, user):
        """Test that created_at and updated_at are set automatically."""
        assert user.created_at is not None
        assert user.updated_at is not None
        assert user.password_changed_at is not None

    def test_user_save_calls_full_clean(self, db, valid_password):
        """Test that save() calls full_clean() for validation."""
        user = AppUser(email='invalid-email', password=valid_password)
        with pytest.raises(ValidationError):
            user.save()


class TestAppUserLoginTracking:
    """Tests for login attempt tracking and account locking."""

    def test_record_failed_login_increments_counter(self, user):
        """Test that recording a failed login increments the counter."""
        initial_attempts = user.failed_login_attempts
        user.record_failed_login()
        assert user.failed_login_attempts == initial_attempts + 1
        assert user.last_failed_login is not None

    def test_record_failed_login_locks_account_after_max_attempts(self, user):
        """Test that account is locked after MAX_LOGIN_ATTEMPTS failures."""
        for _ in range(MAX_LOGIN_ATTEMPTS):
            user.record_failed_login()

        assert user.failed_login_attempts == MAX_LOGIN_ATTEMPTS
        assert user.account_locked_until is not None
        assert user.is_account_locked()

    def test_reset_failed_login_attempts_clears_all(self, locked_user):
        """Test that resetting clears attempts and unlock the account."""
        locked_user.reset_failed_login_attempts()

        assert locked_user.failed_login_attempts == 0
        assert locked_user.last_failed_login is None
        assert locked_user.account_locked_until is None
        assert not locked_user.is_account_locked()

    def test_is_account_locked_returns_true_when_locked(self, locked_user):
        """Test that is_account_locked returns True for locked accounts."""
        assert locked_user.is_account_locked()

    def test_is_account_locked_returns_false_when_lock_expired(self, expired_lock_user):
        """Test that is_account_locked returns False when lock has expired."""
        assert not expired_lock_user.is_account_locked()

    def test_is_account_locked_returns_false_for_unlocked_user(self, user):
        """Test that is_account_locked returns False for normal users."""
        assert not user.is_account_locked()


class TestAppUserPassword:
    """Tests for password-related functionality."""

    def test_set_password_updates_password_changed_at(self, user, valid_password):
        """Test that set_password updates password_changed_at timestamp."""
        old_timestamp = user.password_changed_at
        new_password = 'NewValid123!'
        user.set_password(new_password)
        user.save()
        assert user.password_changed_at >= old_timestamp

    def test_set_password_clears_force_password_change(self, user_forced_password_change):
        """Test that set_password clears the force_password_change flag."""
        assert user_forced_password_change.force_password_change is True
        user_forced_password_change.set_password('NewValid123!')
        assert user_forced_password_change.force_password_change is False

    def test_set_password_validates_password(self, user):
        """Test that set_password validates password complexity."""
        with pytest.raises(ValidationError):
            user.set_password('weak')

    def test_requires_password_change_when_force_flag_set(self, user_forced_password_change):
        """Test requires_password_change returns True when force flag is set."""
        assert user_forced_password_change.requires_password_change()

    def test_requires_password_change_when_password_expired(self, user_with_expired_password):
        """Test requires_password_change returns True when password is expired."""
        assert user_with_expired_password.requires_password_change()

    def test_requires_password_change_returns_false_for_fresh_password(self, user):
        """Test requires_password_change returns False for recent password."""
        assert not user.requires_password_change()


class TestAppUserPasswordReset:
    """Tests for password reset token functionality."""

    def test_generate_password_reset_token_creates_token(self, user):
        """Test that generate_password_reset_token creates a UUID token."""
        token = user.generate_password_reset_token()
        assert token is not None
        assert isinstance(token, uuid.UUID)
        assert user.password_reset_token == token
        assert user.password_reset_token_created is not None

    def test_validate_password_reset_token_valid_token(self, user_with_reset_token):
        """Test that valid reset token passes validation."""
        token = user_with_reset_token.password_reset_token
        # Should not raise an exception
        user_with_reset_token.validate_password_reset_token(token)

    def test_validate_password_reset_token_invalid_token(self, user_with_reset_token):
        """Test that invalid reset token raises ValidationError."""
        with pytest.raises(ValidationError, match="Invalid reset token"):
            user_with_reset_token.validate_password_reset_token(uuid.uuid4())

    def test_validate_password_reset_token_expired_token(self, user_with_expired_reset_token):
        """Test that expired reset token raises ValidationError."""
        token = user_with_expired_reset_token.password_reset_token
        with pytest.raises(ValidationError, match="expired"):
            user_with_expired_reset_token.validate_password_reset_token(token)

    def test_is_token_expired_returns_true_for_expired_token(self, user):
        """Test is_token_expired returns True for expired tokens."""
        old_time = timezone.now() - timedelta(hours=TOKEN_EXPIRY_HOURS + 1)
        assert user.is_token_expired(old_time)

    def test_is_token_expired_returns_false_for_valid_token(self, user):
        """Test is_token_expired returns False for valid tokens."""
        recent_time = timezone.now() - timedelta(hours=1)
        assert not user.is_token_expired(recent_time)

    def test_is_token_expired_returns_true_for_none(self, user):
        """Test is_token_expired returns True for None."""
        assert user.is_token_expired(None)


class TestAppUserEmailVerification:
    """Tests for email verification functionality."""

    def test_generate_email_verification_token_creates_token(self, user):
        """Test that generate_email_verification_token creates a UUID token."""
        token = user.generate_email_verification_token()
        assert token is not None
        assert isinstance(token, uuid.UUID)
        assert user.email_verification_token == token
        assert user.email_verification_sent_at is not None

    def test_generate_verification_token_creates_uid_and_token(self, user):
        """Test that generate_verification_token creates UID and Django token."""
        uid, token = user.generate_verification_token()
        assert uid is not None
        assert token is not None

    def test_verify_email_with_valid_token(self, user):
        """Test verify_email returns True and sets email_verified for valid token."""
        uid, token = user.generate_verification_token()
        result = user.verify_email(token)
        assert result is True
        assert user.email_verified is True

    def test_verify_email_with_invalid_token(self, user):
        """Test verify_email returns False for invalid token."""
        result = user.verify_email('invalid-token')
        assert result is False
        assert user.email_verified is False


class TestAppUserAccountManagement:
    """Tests for account deactivation and reactivation."""

    def test_deactivate_sets_is_active_false(self, user):
        """Test that deactivate() sets is_active to False."""
        user.deactivate()
        assert user.is_active is False
        assert user.deactivated_at is not None

    def test_deactivate_records_who_deactivated(self, user, superuser):
        """Test that deactivate() records who performed the deactivation."""
        user.deactivate(deactivated_by=superuser)
        assert user.deactivated_by == superuser

    def test_reactivate_sets_is_active_true(self, user):
        """Test that reactivate() sets is_active to True."""
        user.deactivate()
        user.reactivate()
        assert user.is_active is True
        assert user.deactivated_at is None
        assert user.deactivated_by is None

    def test_reactivate_clears_login_attempts(self, locked_user):
        """Test that reactivate() clears failed login attempts."""
        locked_user.reactivate()
        assert locked_user.failed_login_attempts == 0
        assert locked_user.account_locked_until is None

    def test_update_last_active_updates_timestamp(self, user):
        """Test that update_last_active() updates the timestamp."""
        old_timestamp = user.last_active
        user.update_last_active()
        assert user.last_active >= old_timestamp


class TestAppUserGetFullName:
    """Tests for get_full_name method."""

    def test_get_full_name_with_profile(self, user, profile):
        """Test get_full_name returns profile name when profile exists."""
        full_name = user.get_full_name()
        assert full_name == 'Test User'

    def test_get_full_name_with_first_name_only(self, db, user_factory, profile_factory):
        """Test get_full_name with only first_name set."""
        user = user_factory()
        profile_factory(user=user, first_name='John', last_name=None)
        assert user.get_full_name() == 'John'

    def test_get_full_name_without_profile_returns_email(self, user):
        """Test get_full_name returns email when no profile exists."""
        assert user.get_full_name() == user.email


class TestAppUserEmailNormalization:
    """Tests for email normalization and validation."""

    def test_normalize_email_address_lowercases_email(self):
        """Test that normalize_email_address lowercases the email."""
        normalized = AppUser.normalize_email_address('User@EXAMPLE.COM')
        assert normalized == 'user@example.com'

    def test_normalize_email_address_strips_whitespace(self):
        """Test that normalize_email_address strips whitespace."""
        normalized = AppUser.normalize_email_address('  user@example.com  ')
        assert normalized == 'user@example.com'

    def test_normalize_email_address_handles_none(self):
        """Test that normalize_email_address handles None."""
        assert AppUser.normalize_email_address(None) is None

    def test_validate_reset_email_returns_user_for_valid_email(self, user):
        """Test validate_reset_email returns user for valid email."""
        result = AppUser.validate_reset_email(user.email)
        assert result == user

    def test_validate_reset_email_returns_none_for_unknown_email(self, db):
        """Test validate_reset_email returns None for unknown email."""
        result = AppUser.validate_reset_email('unknown@example.com')
        assert result is None

    def test_validate_reset_email_raises_for_inactive_user(self, inactive_user):
        """Test validate_reset_email raises for inactive users."""
        with pytest.raises(ValidationError, match="inactive"):
            AppUser.validate_reset_email(inactive_user.email)


# =============================================================================
# Profile Model Tests
# =============================================================================

class TestProfileModel:
    """Tests for the Profile model."""

    def test_profile_has_uuid_primary_key(self, profile):
        """Test that profile has a UUID primary key."""
        assert isinstance(profile.id, uuid.UUID)

    def test_profile_str_returns_full_name(self, profile):
        """Test that __str__ returns the full name."""
        assert str(profile) == 'Test User'

    def test_profile_str_returns_email_without_name(self, db, user_factory, profile_factory):
        """Test that __str__ returns email when name is not set."""
        user = user_factory()
        profile = profile_factory(user=user, first_name=None, last_name=None)
        assert str(profile) == user.email

    def test_profile_linked_to_user(self, user, profile):
        """Test that profile is correctly linked to user."""
        assert profile.user == user
        assert user.profile == profile

    def test_profile_get_full_name(self, profile):
        """Test get_full_name returns first and last name."""
        assert profile.get_full_name() == 'Test User'

    def test_profile_get_full_name_without_names(self, db, user_factory, profile_factory):
        """Test get_full_name returns email when names are not set."""
        user = user_factory()
        profile = profile_factory(user=user, first_name=None, last_name=None)
        assert profile.get_full_name() == user.email

    def test_profile_get_display_name_with_title(self, profile):
        """Test get_display_name returns title and last name when set."""
        assert profile.get_display_name() == 'Developer User'

    def test_profile_get_display_name_without_title(self, db, user_factory, profile_factory):
        """Test get_display_name falls back to full name without title."""
        user = user_factory()
        profile = profile_factory(user=user, first_name='John', last_name='Doe', title=None)
        assert profile.get_display_name() == 'John Doe'

    def test_profile_timestamps_auto_set(self, profile):
        """Test that created_at and updated_at are set automatically."""
        assert profile.created_at is not None
        assert profile.updated_at is not None

    def test_profile_cascade_delete_with_user(self, user, profile):
        """Test that profile is deleted when user is deleted."""
        profile_id = profile.id
        user.delete()
        assert not Profile.objects.filter(id=profile_id).exists()

    def test_profile_save_calls_full_clean(self, db, user_factory):
        """Test that save() calls full_clean() for validation."""
        user = user_factory()
        # Profile with overly long first_name should fail validation
        profile = Profile(
            user=user,
            first_name='x' * 100,  # max_length is 50
        )
        with pytest.raises(ValidationError):
            profile.save()


class TestProfileFieldLimits:
    """Tests for Profile field constraints."""

    def test_first_name_max_length(self, db, user_factory, profile_factory):
        """Test first_name maximum length."""
        user = user_factory()
        profile = profile_factory(user=user, first_name='A' * 50)
        assert len(profile.first_name) == 50

    def test_last_name_max_length(self, db, user_factory, profile_factory):
        """Test last_name maximum length."""
        user = user_factory()
        profile = profile_factory(user=user, last_name='B' * 50)
        assert len(profile.last_name) == 50

    def test_title_max_length(self, db, user_factory, profile_factory):
        """Test title maximum length."""
        user = user_factory()
        profile = profile_factory(user=user, title='C' * 100)
        assert len(profile.title) == 100

    def test_profile_allows_blank_fields(self, db, user_factory, profile_factory):
        """Test that profile allows blank optional fields."""
        user = user_factory()
        profile = profile_factory(user=user, first_name='', last_name='', title='')
        assert profile.id is not None

    def test_profile_allows_null_fields(self, db, user_factory, profile_factory):
        """Test that profile allows null optional fields."""
        user = user_factory()
        profile = profile_factory(user=user, first_name=None, last_name=None, title=None)
        assert profile.id is not None
