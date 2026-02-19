"""
Pytest fixtures for app_users tests.

This module provides fixtures specific to app_users model testing,
building on top of the root-level conftest fixtures.
"""

import uuid
import pytest
from datetime import timedelta
from django.utils import timezone

from app_users.models import AppUser, Profile


# =============================================================================
# Password Fixtures
# =============================================================================

@pytest.fixture
def valid_password():
    """
    Returns a valid password that meets all complexity requirements.

    Requirements:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """
    return 'ValidPass123!'


@pytest.fixture
def weak_passwords():
    """
    Returns a dictionary of weak passwords for testing validation.

    Each key describes what's wrong with the password.
    """
    return {
        'too_short': 'Ab1!',
        'no_uppercase': 'validpass123!',
        'no_lowercase': 'VALIDPASS123!',
        'no_digit': 'ValidPass!!!',
        'no_special': 'ValidPass123',
    }


# =============================================================================
# User Factory Fixtures
# =============================================================================

@pytest.fixture
def user_factory(db, valid_password):
    """
    Factory fixture for creating users with customizable attributes.

    Example:
        def test_multiple_users(user_factory):
            user1 = user_factory(email='user1@example.com')
            user2 = user_factory(email='user2@example.com')
    """
    created_users = []

    def create_user(
        email=None,
        password=None,
        is_active=True,
        is_staff=False,
        is_superuser=False,
        email_verified=False,
        **extra_fields
    ):
        if email is None:
            email = f'user_{uuid.uuid4().hex[:8]}@example.com'
        if password is None:
            password = valid_password

        user = AppUser.objects.create_user(
            email=email,
            password=password,
            is_active=is_active,
            is_staff=is_staff,
            is_superuser=is_superuser,
            **extra_fields
        )
        user.email_verified = email_verified
        user.save(update_fields=['email_verified'])
        created_users.append(user)
        return user

    yield create_user

    # Cleanup
    for u in created_users:
        try:
            u.delete()
        except Exception:
            pass


@pytest.fixture
def locked_user(db, valid_password):
    """
    Creates a user whose account is currently locked.

    The account is locked for 30 minutes from now.
    """
    user = AppUser.objects.create_user(
        email='locked@example.com',
        password=valid_password,
        is_active=True,
    )
    user.failed_login_attempts = 5
    user.account_locked_until = timezone.now() + timedelta(minutes=30)
    user.save(update_fields=['failed_login_attempts', 'account_locked_until'])
    return user


@pytest.fixture
def expired_lock_user(db, valid_password):
    """
    Creates a user whose account lock has expired.

    The lock expired 1 minute ago.
    """
    user = AppUser.objects.create_user(
        email='expired_lock@example.com',
        password=valid_password,
        is_active=True,
    )
    user.failed_login_attempts = 5
    user.account_locked_until = timezone.now() - timedelta(minutes=1)
    user.save(update_fields=['failed_login_attempts', 'account_locked_until'])
    return user


@pytest.fixture
def user_with_expired_password(db, valid_password):
    """
    Creates a user whose password has expired (older than PASSWORD_EXPIRY_DAYS).
    """
    user = AppUser.objects.create_user(
        email='expired_password@example.com',
        password=valid_password,
        is_active=True,
    )
    user.password_changed_at = timezone.now() - timedelta(days=100)
    user.save(update_fields=['password_changed_at'])
    return user


@pytest.fixture
def user_forced_password_change(db, valid_password):
    """
    Creates a user who is forced to change their password.
    """
    user = AppUser.objects.create_user(
        email='forced_change@example.com',
        password=valid_password,
        is_active=True,
    )
    user.force_password_change = True
    user.save(update_fields=['force_password_change'])
    return user


# =============================================================================
# Profile Fixtures
# =============================================================================

@pytest.fixture
def profile_factory(db, user_factory):
    """
    Factory fixture for creating profiles with customizable attributes.

    Example:
        def test_profiles(profile_factory):
            profile = profile_factory(first_name='John', last_name='Doe')
    """
    created_profiles = []

    def create_profile(
        user=None,
        first_name='Test',
        last_name='User',
        title=None,
        **extra_fields
    ):
        if user is None:
            user = user_factory()

        profile = Profile.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            title=title,
            **extra_fields
        )
        created_profiles.append(profile)
        return profile

    yield create_profile

    # Cleanup
    for p in created_profiles:
        try:
            p.delete()
        except Exception:
            pass


@pytest.fixture
def profile(db, user, profile_factory):
    """
    Creates a profile for the default test user.
    """
    return profile_factory(
        user=user,
        first_name='Test',
        last_name='User',
        title='Developer'
    )


# =============================================================================
# Token Fixtures
# =============================================================================

@pytest.fixture
def user_with_reset_token(db, valid_password):
    """
    Creates a user with a valid password reset token.
    """
    user = AppUser.objects.create_user(
        email='reset_token@example.com',
        password=valid_password,
        is_active=True,
    )
    user.generate_password_reset_token()
    return user


@pytest.fixture
def user_with_expired_reset_token(db, valid_password):
    """
    Creates a user with an expired password reset token.
    """
    user = AppUser.objects.create_user(
        email='expired_reset@example.com',
        password=valid_password,
        is_active=True,
    )
    user.password_reset_token = uuid.uuid4()
    user.password_reset_token_created = timezone.now() - timedelta(hours=25)
    user.save(update_fields=['password_reset_token', 'password_reset_token_created'])
    return user


@pytest.fixture
def user_with_verification_token(db, valid_password):
    """
    Creates a user with an email verification token.
    """
    user = AppUser.objects.create_user(
        email='verify_token@example.com',
        password=valid_password,
        is_active=True,
    )
    user.generate_email_verification_token()
    return user
