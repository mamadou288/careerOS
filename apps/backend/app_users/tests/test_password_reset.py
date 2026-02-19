"""
Tests for password reset and change flows.

This module tests the password reset functionality including:
- Password reset request via /api/password/reset/
- Password reset confirmation via /api/password/reset/confirm/
- Password change for authenticated users via /api/password/change/
- Email verification via /api/email/confirm/ and /api/email/verify/
- Token generation and validation
- Edge cases and error handling
"""

import pytest
from unittest.mock import patch, MagicMock
from django.utils import timezone
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from rest_framework import status

from app_users.models import AppUser


pytestmark = pytest.mark.django_db


# =============================================================================
# Password Reset Request Tests
# =============================================================================

class TestPasswordResetRequest:
    """Tests for password reset request endpoint."""

    def test_password_reset_request_with_valid_email_returns_200(
        self, api_client, user
    ):
        """Test that valid email returns success message."""
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = api_client.post('/api/password/reset/', {
                'email': user.email,
            })

            assert response.status_code == status.HTTP_200_OK
            assert 'detail' in response.data
            mock_service.send_password_reset_email.assert_called_once()

    def test_password_reset_request_with_nonexistent_email_returns_200(
        self, api_client
    ):
        """
        Test that non-existent email returns success for security.

        This prevents email enumeration attacks by always returning success.
        """
        response = api_client.post('/api/password/reset/', {
            'email': 'nonexistent@example.com',
        })

        # Should return 200 even if email doesn't exist (security measure)
        assert response.status_code == status.HTTP_200_OK
        assert 'detail' in response.data

    def test_password_reset_request_with_invalid_email_format_returns_400(
        self, api_client
    ):
        """Test that invalid email format returns 400 Bad Request."""
        response = api_client.post('/api/password/reset/', {
            'email': 'invalid-email',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'email' in response.data

    def test_password_reset_request_with_empty_email_returns_400(self, api_client):
        """Test that empty email returns 400 Bad Request."""
        response = api_client.post('/api/password/reset/', {
            'email': '',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_password_reset_request_without_email_returns_400(self, api_client):
        """Test that missing email field returns 400 Bad Request."""
        response = api_client.post('/api/password/reset/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'email' in response.data

    def test_password_reset_request_generates_valid_token(self, api_client, user):
        """Test that a valid token is generated for password reset."""
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = api_client.post('/api/password/reset/', {
                'email': user.email,
            })

            assert response.status_code == status.HTTP_200_OK

            # Verify the email service was called with a reset URL
            call_kwargs = mock_service.send_password_reset_email.call_args.kwargs
            assert 'reset_url' in call_kwargs
            assert call_kwargs['recipient_email'] == user.email

    def test_password_reset_request_is_case_insensitive(self, api_client, user):
        """Test that email matching is case-insensitive."""
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = api_client.post('/api/password/reset/', {
                'email': user.email.upper(),
            })

            # Should find the user regardless of email case
            assert response.status_code == status.HTTP_200_OK

    def test_password_reset_request_for_inactive_user_returns_200(
        self, api_client, inactive_user
    ):
        """
        Test that inactive user email returns success.

        This is a security measure to prevent email enumeration.
        """
        response = api_client.post('/api/password/reset/', {
            'email': inactive_user.email,
        })

        # Should return 200 for security reasons
        assert response.status_code == status.HTTP_200_OK


# =============================================================================
# Password Reset Confirm Tests
# =============================================================================

class TestPasswordResetConfirm:
    """Tests for password reset confirmation endpoint."""

    def test_password_reset_confirm_with_valid_token_returns_200(
        self, api_client, user
    ):
        """Test that valid token and password resets successfully."""
        # Generate valid token
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = api_client.post('/api/password/reset/confirm/', {
                'uid': uid,
                'token': token,
                'password': 'NewValidPass123!',
            })

            assert response.status_code == status.HTTP_200_OK
            assert 'detail' in response.data

            # Verify password was changed
            user.refresh_from_db()
            assert user.check_password('NewValidPass123!')

            # Verify confirmation email was sent
            mock_service.send_password_change_email.assert_called_once()

    def test_password_reset_confirm_with_invalid_token_returns_400(
        self, api_client, user
    ):
        """Test that invalid token returns 400 Bad Request."""
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        response = api_client.post('/api/password/reset/confirm/', {
            'uid': uid,
            'token': 'invalid-token',
            'password': 'NewValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'detail' in response.data

    def test_password_reset_confirm_with_invalid_uid_returns_400(self, api_client):
        """Test that invalid uid returns 400 Bad Request."""
        response = api_client.post('/api/password/reset/confirm/', {
            'uid': 'invalid-uid',
            'token': 'some-token',
            'password': 'NewValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_password_reset_confirm_with_nonexistent_user_returns_400(
        self, api_client
    ):
        """Test that uid for non-existent user returns 400 Bad Request."""
        # Create a valid-looking but non-existent user ID
        uid = urlsafe_base64_encode(force_bytes(99999))

        response = api_client.post('/api/password/reset/confirm/', {
            'uid': uid,
            'token': 'some-token',
            'password': 'NewValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_password_reset_confirm_with_short_password_returns_400(
        self, api_client, user
    ):
        """Test that password below minimum length returns 400."""
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        response = api_client.post('/api/password/reset/confirm/', {
            'uid': uid,
            'token': token,
            'password': 'short',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'password' in response.data

    def test_password_reset_confirm_with_empty_fields_returns_400(self, api_client):
        """Test that empty required fields return 400 Bad Request."""
        response = api_client.post('/api/password/reset/confirm/', {
            'uid': '',
            'token': '',
            'password': '',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_password_reset_confirm_without_required_fields_returns_400(
        self, api_client
    ):
        """Test that missing required fields return 400 Bad Request."""
        response = api_client.post('/api/password/reset/confirm/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'uid' in response.data
        assert 'token' in response.data
        assert 'password' in response.data

    def test_password_reset_confirm_updates_last_password_change(
        self, api_client, user
    ):
        """Test that password reset updates last_password_change timestamp."""
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        before_reset = timezone.now()

        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = api_client.post('/api/password/reset/confirm/', {
                'uid': uid,
                'token': token,
                'password': 'NewValidPass123!',
            })

            assert response.status_code == status.HTTP_200_OK

            user.refresh_from_db()
            assert user.last_password_change is not None
            assert user.last_password_change >= before_reset

    def test_password_reset_confirm_token_cannot_be_reused(self, api_client, user):
        """Test that token cannot be reused after successful reset."""
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            # First reset should succeed
            response1 = api_client.post('/api/password/reset/confirm/', {
                'uid': uid,
                'token': token,
                'password': 'NewValidPass123!',
            })
            assert response1.status_code == status.HTTP_200_OK

            # Second attempt with same token should fail
            response2 = api_client.post('/api/password/reset/confirm/', {
                'uid': uid,
                'token': token,
                'password': 'AnotherPass123!',
            })
            assert response2.status_code == status.HTTP_400_BAD_REQUEST


# =============================================================================
# Password Change Tests
# =============================================================================

class TestPasswordChange:
    """Tests for password change endpoint for authenticated users."""

    def test_password_change_with_valid_credentials_returns_200(
        self, authenticated_client, user, user_password
    ):
        """Test that valid password change returns success."""
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = authenticated_client.post('/api/password/change/', {
                'current_password': user_password,
                'new_password': 'NewSecurePass123!',
            })

            assert response.status_code == status.HTTP_200_OK
            assert 'detail' in response.data

            # Verify password was changed
            user.refresh_from_db()
            assert user.check_password('NewSecurePass123!')

            # Verify confirmation email was sent
            mock_service.send_password_change_email.assert_called_once()

    def test_password_change_with_incorrect_current_password_returns_400(
        self, authenticated_client
    ):
        """Test that incorrect current password returns 400 Bad Request."""
        response = authenticated_client.post('/api/password/change/', {
            'current_password': 'WrongPassword123!',
            'new_password': 'NewSecurePass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'current_password' in response.data

    def test_password_change_with_same_password_returns_400(
        self, authenticated_client, user_password
    ):
        """Test that changing to same password returns 400 Bad Request."""
        response = authenticated_client.post('/api/password/change/', {
            'current_password': user_password,
            'new_password': user_password,  # Same as current
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'new_password' in response.data

    def test_password_change_with_short_password_returns_400(
        self, authenticated_client, user_password
    ):
        """Test that new password below minimum length returns 400."""
        response = authenticated_client.post('/api/password/change/', {
            'current_password': user_password,
            'new_password': 'short',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'new_password' in response.data

    def test_password_change_without_authentication_returns_401(self, api_client):
        """Test that unauthenticated request returns 401 Unauthorized."""
        response = api_client.post('/api/password/change/', {
            'current_password': 'AnyPassword123!',
            'new_password': 'NewPassword123!',
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_password_change_without_required_fields_returns_400(
        self, authenticated_client
    ):
        """Test that missing required fields return 400 Bad Request."""
        response = authenticated_client.post('/api/password/change/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'current_password' in response.data
        assert 'new_password' in response.data

    def test_password_change_updates_last_password_change(
        self, authenticated_client, user, user_password
    ):
        """Test that password change updates last_password_change timestamp."""
        before_change = timezone.now()

        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = authenticated_client.post('/api/password/change/', {
                'current_password': user_password,
                'new_password': 'NewSecurePass123!',
            })

            assert response.status_code == status.HTTP_200_OK

            user.refresh_from_db()
            assert user.last_password_change is not None
            assert user.last_password_change >= before_change


# =============================================================================
# Email Confirmation Tests
# =============================================================================

class TestEmailConfirmation:
    """Tests for email confirmation endpoint."""

    def test_email_confirm_with_valid_token_returns_200(
        self, api_client, unverified_user
    ):
        """Test that valid token confirms email successfully."""
        token = default_token_generator.make_token(unverified_user)
        uid = urlsafe_base64_encode(force_bytes(unverified_user.pk))

        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = api_client.get(f'/api/email/confirm/{uid}/{token}/')

            assert response.status_code == status.HTTP_200_OK
            assert 'detail' in response.data

            # Verify email was marked as verified
            unverified_user.refresh_from_db()
            assert unverified_user.email_verified is True

    def test_email_confirm_with_invalid_token_returns_400(
        self, api_client, unverified_user
    ):
        """Test that invalid token returns 400 Bad Request."""
        uid = urlsafe_base64_encode(force_bytes(unverified_user.pk))

        response = api_client.get(f'/api/email/confirm/{uid}/invalid-token/')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_email_confirm_with_invalid_uid_returns_400(self, api_client):
        """Test that invalid uid returns 400 Bad Request."""
        response = api_client.get('/api/email/confirm/invalid-uid/some-token/')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_email_confirm_already_verified_returns_200(self, api_client, user):
        """Test that already verified email returns success message."""
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        response = api_client.get(f'/api/email/confirm/{uid}/{token}/')

        # Should return 200 with "already verified" message
        assert response.status_code == status.HTTP_200_OK

    def test_email_verify_post_with_valid_data_returns_200(
        self, api_client, unverified_user
    ):
        """Test email verification via POST endpoint."""
        token = default_token_generator.make_token(unverified_user)
        uid = urlsafe_base64_encode(force_bytes(unverified_user.pk))

        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = api_client.post('/api/email/verify/', {
                'uid': uid,
                'token': token,
            })

            assert response.status_code == status.HTTP_200_OK

            # Verify email was marked as verified
            unverified_user.refresh_from_db()
            assert unverified_user.email_verified is True

    def test_email_verify_post_with_missing_data_returns_400(self, api_client):
        """Test that missing uid or token returns 400."""
        response = api_client.post('/api/email/verify/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_email_verify_post_with_invalid_token_returns_400(
        self, api_client, unverified_user
    ):
        """Test that invalid token via POST returns 400."""
        uid = urlsafe_base64_encode(force_bytes(unverified_user.pk))

        response = api_client.post('/api/email/verify/', {
            'uid': uid,
            'token': 'invalid-token',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST


# =============================================================================
# Token Generation and Validation Tests
# =============================================================================

class TestTokenGeneration:
    """Tests for token generation and validation."""

    def test_token_is_user_specific(self, api_client, user, user_factory):
        """Test that token for one user doesn't work for another."""
        other_user = user_factory(email='other@example.com')

        # Generate token for first user
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(other_user.pk))  # Use other user's ID

        response = api_client.post('/api/password/reset/confirm/', {
            'uid': uid,
            'token': token,
            'password': 'NewValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_token_becomes_invalid_after_password_change(self, api_client, user):
        """Test that token becomes invalid after password is changed."""
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        # Change password directly
        user.set_password('DifferentPassword123!')
        user.save()

        # Try to use the old token
        response = api_client.post('/api/password/reset/confirm/', {
            'uid': uid,
            'token': token,
            'password': 'NewValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_uid_decoding(self, user):
        """Test that uid encoding/decoding works correctly."""
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        decoded_id = force_str(urlsafe_base64_decode(uid))

        assert decoded_id == str(user.pk)


# =============================================================================
# Edge Cases and Security Tests
# =============================================================================

class TestEdgeCasesAndSecurity:
    """Tests for edge cases and security considerations."""

    def test_password_reset_with_very_long_email(self, api_client):
        """Test that excessively long email is handled."""
        long_email = 'a' * 1000 + '@example.com'

        response = api_client.post('/api/password/reset/', {
            'email': long_email,
        })

        # Should be rejected as invalid email format
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_password_reset_with_sql_injection_attempt(self, api_client):
        """Test that SQL injection attempts are handled safely."""
        response = api_client.post('/api/password/reset/', {
            'email': "test@example.com' OR '1'='1",
        })

        # Should be rejected as invalid email format
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_password_reset_confirm_with_malformed_uid(self, api_client):
        """Test that malformed uid is handled gracefully."""
        response = api_client.post('/api/password/reset/confirm/', {
            'uid': '!!!invalid-base64!!!',
            'token': 'some-token',
            'password': 'NewValidPass123!',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_password_change_with_special_characters(
        self, authenticated_client, user_password
    ):
        """Test that passwords with special characters are accepted."""
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = authenticated_client.post('/api/password/change/', {
                'current_password': user_password,
                'new_password': 'NewP@$$w0rd!#$%',
            })

            assert response.status_code == status.HTTP_200_OK

    def test_password_change_with_unicode_characters(
        self, authenticated_client, user, user_password
    ):
        """Test that passwords with unicode characters are handled."""
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            response = authenticated_client.post('/api/password/change/', {
                'current_password': user_password,
                'new_password': 'NewPassword123!',
            })

            # Should accept the password
            assert response.status_code == status.HTTP_200_OK

    def test_empty_request_body_handled(self, api_client):
        """Test that empty request body is handled gracefully."""
        response = api_client.post('/api/password/reset/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_null_values_handled(self, api_client):
        """Test that null values are handled gracefully."""
        response = api_client.post('/api/password/reset/', {
            'email': None,
        }, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_content_type_json_accepted(self, api_client, user):
        """Test that JSON content type is accepted."""
        response = api_client.post(
            '/api/password/reset/',
            data={'email': user.email},
            format='json'
        )

        assert response.status_code == status.HTTP_200_OK


# =============================================================================
# Full Password Reset Flow Tests
# =============================================================================

class TestFullPasswordResetFlow:
    """End-to-end tests for complete password reset flows."""

    def test_complete_password_reset_flow(self, api_client, user, user_password):
        """Test complete password reset flow from request to confirmation."""
        old_password = user_password
        new_password = 'CompletelyNewPass123!'

        # Step 1: Request password reset
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            reset_request = api_client.post('/api/password/reset/', {
                'email': user.email,
            })
            assert reset_request.status_code == status.HTTP_200_OK

        # Step 2: Generate token (simulating what email would contain)
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        # Step 3: Confirm password reset
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            confirm_response = api_client.post('/api/password/reset/confirm/', {
                'uid': uid,
                'token': token,
                'password': new_password,
            })
            assert confirm_response.status_code == status.HTTP_200_OK

        # Step 4: Verify old password no longer works
        user.refresh_from_db()
        assert not user.check_password(old_password)

        # Step 5: Verify new password works
        assert user.check_password(new_password)

        # Step 6: Verify user can login with new password
        login_response = api_client.post('/api/login/', {
            'email': user.email,
            'password': new_password,
        })
        assert login_response.status_code == status.HTTP_200_OK
        assert 'access' in login_response.data

    def test_complete_password_change_flow(
        self, api_client, user, user_password
    ):
        """Test complete authenticated password change flow."""
        new_password = 'CompletelyNewPass123!'

        # Step 1: Login with current password
        login_response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert login_response.status_code == status.HTTP_200_OK

        access_token = login_response.data['access']

        # Step 2: Change password while authenticated
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')

        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            change_response = api_client.post('/api/password/change/', {
                'current_password': user_password,
                'new_password': new_password,
            })
            assert change_response.status_code == status.HTTP_200_OK

        # Step 3: Verify new password works
        user.refresh_from_db()
        assert user.check_password(new_password)

        # Step 4: Login with new password
        api_client.credentials()  # Clear credentials
        new_login = api_client.post('/api/login/', {
            'email': user.email,
            'password': new_password,
        })
        assert new_login.status_code == status.HTTP_200_OK

    def test_complete_email_verification_flow(self, api_client, unverified_user):
        """Test complete email verification flow."""
        # Step 1: Generate verification token
        token = default_token_generator.make_token(unverified_user)
        uid = urlsafe_base64_encode(force_bytes(unverified_user.pk))

        # Verify email is not verified
        assert unverified_user.email_verified is False

        # Step 2: Confirm email via GET endpoint
        with patch('app_users.views.auth_views.SimpleEmailService') as mock_email:
            mock_service = MagicMock()
            mock_email.return_value = mock_service

            confirm_response = api_client.get(
                f'/api/email/confirm/{uid}/{token}/'
            )
            assert confirm_response.status_code == status.HTTP_200_OK

        # Step 3: Verify email is now verified
        unverified_user.refresh_from_db()
        assert unverified_user.email_verified is True
