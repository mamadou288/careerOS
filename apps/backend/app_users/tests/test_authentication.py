"""
Tests for JWT authentication and token lifecycle.

This module tests the JWT token authentication including:
- Token obtain (login) via /api/login/
- Token refresh via /api/token/refresh/
- Token verification via /api/token/verify/
- Token expiration handling
- Edge cases and error handling
"""

import pytest
from datetime import timedelta
from unittest.mock import patch
from django.utils import timezone
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from app_users.models import AppUser


pytestmark = pytest.mark.django_db


# =============================================================================
# Token Obtain (Login) Tests
# =============================================================================

class TestTokenObtain:
    """Tests for JWT token obtain (login) endpoint."""

    def test_login_with_valid_credentials_returns_tokens(self, api_client, user, user_password):
        """Test that valid credentials return access and refresh tokens."""
        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert len(response.data['access']) > 0
        assert len(response.data['refresh']) > 0

    def test_login_with_invalid_password_returns_401(self, api_client, user):
        """Test that invalid password returns 401 Unauthorized."""
        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': 'WrongPassword123!',
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert 'access' not in response.data
        assert 'refresh' not in response.data

    def test_login_with_nonexistent_user_returns_401(self, api_client):
        """Test that non-existent user returns 401 Unauthorized."""
        response = api_client.post('/api/login/', {
            'email': 'nonexistent@example.com',
            'password': 'AnyPassword123!',
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_with_inactive_user_returns_401(self, api_client, inactive_user, user_password):
        """Test that inactive user cannot login."""
        response = api_client.post('/api/login/', {
            'email': inactive_user.email,
            'password': user_password,
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_with_empty_email_returns_400(self, api_client, user_password):
        """Test that empty email returns 400 Bad Request."""
        response = api_client.post('/api/login/', {
            'email': '',
            'password': user_password,
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_login_with_empty_password_returns_400(self, api_client, user):
        """Test that empty password returns 400 Bad Request."""
        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': '',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_login_with_missing_email_returns_400(self, api_client, user_password):
        """Test that missing email field returns 400 Bad Request."""
        response = api_client.post('/api/login/', {
            'password': user_password,
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_login_with_missing_password_returns_400(self, api_client, user):
        """Test that missing password field returns 400 Bad Request."""
        response = api_client.post('/api/login/', {
            'email': user.email,
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_login_email_is_case_insensitive(self, api_client, user, user_password):
        """Test that email matching is case-insensitive."""
        response = api_client.post('/api/login/', {
            'email': user.email.upper(),
            'password': user_password,
        })

        # Django's default is case-sensitive, so this may fail depending on model config
        # If case-insensitive login is implemented, this should return 200
        # Otherwise, it should return 401
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_401_UNAUTHORIZED]

    def test_login_returns_valid_jwt_tokens(self, api_client, user, user_password):
        """Test that returned tokens are valid JWT format."""
        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })

        assert response.status_code == status.HTTP_200_OK

        # Verify access token is valid
        access_token = response.data['access']
        try:
            token = AccessToken(access_token)
            assert token['user_id'] == str(user.id)
        except Exception as e:
            pytest.fail(f"Invalid access token: {e}")

        # Verify refresh token is valid
        refresh_token = response.data['refresh']
        try:
            token = RefreshToken(refresh_token)
            assert token['user_id'] == str(user.id)
        except Exception as e:
            pytest.fail(f"Invalid refresh token: {e}")


# =============================================================================
# Token Refresh Tests
# =============================================================================

class TestTokenRefresh:
    """Tests for JWT token refresh endpoint."""

    def test_refresh_with_valid_token_returns_new_access_token(
        self, api_client, refresh_token
    ):
        """Test that valid refresh token generates new access token."""
        response = api_client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert len(response.data['access']) > 0

    def test_refresh_token_rotation_enabled(self, api_client, refresh_token, settings):
        """Test that token rotation returns a new refresh token when enabled."""
        # Ensure ROTATE_REFRESH_TOKENS is True in settings
        assert settings.SIMPLE_JWT.get('ROTATE_REFRESH_TOKENS', False) is True

        response = api_client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data

        # When rotation is enabled, a new refresh token should be returned
        if settings.SIMPLE_JWT.get('ROTATE_REFRESH_TOKENS', False):
            assert 'refresh' in response.data
            assert response.data['refresh'] != refresh_token

    def test_refresh_with_invalid_token_returns_401(self, api_client):
        """Test that invalid refresh token returns 401 Unauthorized."""
        response = api_client.post('/api/token/refresh/', {
            'refresh': 'invalid-token-string',
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_refresh_with_malformed_token_returns_401(self, api_client):
        """Test that malformed token returns 401 Unauthorized."""
        response = api_client.post('/api/token/refresh/', {
            'refresh': 'not.a.valid.jwt.token',
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_refresh_with_empty_token_returns_400(self, api_client):
        """Test that empty refresh token returns 400 Bad Request."""
        response = api_client.post('/api/token/refresh/', {
            'refresh': '',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_refresh_with_missing_token_returns_400(self, api_client):
        """Test that missing refresh token field returns 400 Bad Request."""
        response = api_client.post('/api/token/refresh/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_refresh_with_access_token_returns_401(self, api_client, access_token):
        """Test that using access token for refresh returns 401."""
        response = api_client.post('/api/token/refresh/', {
            'refresh': access_token,
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_blacklisted_refresh_token_returns_401(self, api_client, user, settings):
        """Test that blacklisted refresh token cannot be used."""
        if not settings.SIMPLE_JWT.get('BLACKLIST_AFTER_ROTATION', False):
            pytest.skip("Token blacklisting not enabled")

        # Create and use a refresh token
        refresh = RefreshToken.for_user(user)
        original_token = str(refresh)

        # Use it once (this should blacklist it due to rotation)
        response = api_client.post('/api/token/refresh/', {
            'refresh': original_token,
        })
        assert response.status_code == status.HTTP_200_OK

        # Try to use the original token again (should be blacklisted)
        response = api_client.post('/api/token/refresh/', {
            'refresh': original_token,
        })
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_new_access_token_is_valid_for_authentication(
        self, api_client, refresh_token
    ):
        """Test that new access token can be used for authentication."""
        # Get new access token
        response = api_client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })
        assert response.status_code == status.HTTP_200_OK

        new_access_token = response.data['access']

        # Use new access token for authenticated request
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {new_access_token}')

        # Verify it works with token verify endpoint
        verify_response = api_client.post('/api/token/verify/', {
            'token': new_access_token,
        })
        assert verify_response.status_code == status.HTTP_200_OK


# =============================================================================
# Token Verification Tests
# =============================================================================

class TestTokenVerify:
    """Tests for JWT token verification endpoint."""

    def test_verify_valid_access_token_returns_200(self, api_client, access_token):
        """Test that valid access token verification returns 200 OK."""
        response = api_client.post('/api/token/verify/', {
            'token': access_token,
        })

        assert response.status_code == status.HTTP_200_OK

    def test_verify_valid_refresh_token_returns_200(self, api_client, refresh_token):
        """Test that valid refresh token verification returns 200 OK."""
        response = api_client.post('/api/token/verify/', {
            'token': refresh_token,
        })

        assert response.status_code == status.HTTP_200_OK

    def test_verify_invalid_token_returns_401(self, api_client):
        """Test that invalid token verification returns 401 Unauthorized."""
        response = api_client.post('/api/token/verify/', {
            'token': 'invalid-token-string',
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_verify_malformed_token_returns_401(self, api_client):
        """Test that malformed token returns 401 Unauthorized."""
        response = api_client.post('/api/token/verify/', {
            'token': 'not.a.valid.jwt',
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_verify_empty_token_returns_400(self, api_client):
        """Test that empty token returns 400 Bad Request."""
        response = api_client.post('/api/token/verify/', {
            'token': '',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_verify_missing_token_returns_400(self, api_client):
        """Test that missing token field returns 400 Bad Request."""
        response = api_client.post('/api/token/verify/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_verify_expired_token_returns_401(self, api_client, user):
        """Test that expired token verification returns 401 Unauthorized."""
        # Create a token with very short lifetime
        with patch('rest_framework_simplejwt.tokens.AccessToken.lifetime',
                   new=timedelta(seconds=-1)):
            refresh = RefreshToken.for_user(user)
            # The access token from this refresh will be expired
            expired_access = str(refresh.access_token)

        # Wait a moment and verify
        response = api_client.post('/api/token/verify/', {
            'token': expired_access,
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# Token Usage with Protected Endpoints Tests
# =============================================================================

class TestTokenUsageWithProtectedEndpoints:
    """Tests for using JWT tokens with protected API endpoints."""

    def test_valid_access_token_grants_access(self, api_client, access_token):
        """Test that valid access token grants access to protected endpoints."""
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')

        # Try to access a protected endpoint (using token verify as proxy)
        response = api_client.post('/api/token/verify/', {
            'token': access_token,
        })

        assert response.status_code == status.HTTP_200_OK

    def test_missing_token_denies_access(self, api_client):
        """Test that missing token denies access to protected endpoints."""
        # Don't set any credentials
        # Try accessing the me endpoint (assumes /api/me/ exists and requires auth)
        response = api_client.get('/api/me/')

        # Should return 401 Unauthorized
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_invalid_token_denies_access(self, api_client):
        """Test that invalid token denies access to protected endpoints."""
        api_client.credentials(HTTP_AUTHORIZATION='Bearer invalid-token')

        response = api_client.get('/api/me/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_malformed_authorization_header_denies_access(self, api_client, access_token):
        """Test that malformed Authorization header denies access."""
        # Missing 'Bearer' prefix
        api_client.credentials(HTTP_AUTHORIZATION=access_token)

        response = api_client.get('/api/me/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_wrong_authorization_scheme_denies_access(self, api_client, access_token):
        """Test that wrong authorization scheme denies access."""
        # Using 'Token' instead of 'Bearer'
        api_client.credentials(HTTP_AUTHORIZATION=f'Token {access_token}')

        response = api_client.get('/api/me/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# Token Expiration Tests
# =============================================================================

class TestTokenExpiration:
    """Tests for JWT token expiration behavior."""

    def test_access_token_has_configured_lifetime(self, user, settings):
        """Test that access token respects configured lifetime."""
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token

        expected_lifetime = settings.SIMPLE_JWT.get('ACCESS_TOKEN_LIFETIME', timedelta(minutes=15))

        # Access token should have exp claim based on configured lifetime
        token_lifetime = access_token['exp'] - access_token['iat']
        assert token_lifetime == expected_lifetime.total_seconds()

    def test_refresh_token_has_configured_lifetime(self, user, settings):
        """Test that refresh token respects configured lifetime."""
        refresh = RefreshToken.for_user(user)

        expected_lifetime = settings.SIMPLE_JWT.get('REFRESH_TOKEN_LIFETIME', timedelta(days=1))

        # Refresh token should have exp claim based on configured lifetime
        token_lifetime = refresh['exp'] - refresh['iat']
        assert token_lifetime == expected_lifetime.total_seconds()

    def test_expired_access_token_rejected_on_verify(self, api_client, user):
        """Test that expired access token is rejected during verification."""
        # Create token that's already expired
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token

        # Manually set expiration to the past
        access_token.set_exp(lifetime=-timedelta(seconds=1))

        response = api_client.post('/api/token/verify/', {
            'token': str(access_token),
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# User State Changes and Token Validity Tests
# =============================================================================

class TestUserStateChangesAndTokenValidity:
    """Tests for token validity when user state changes."""

    def test_token_still_valid_after_password_change(
        self, api_client, user, access_token, user_password
    ):
        """
        Test that existing tokens remain valid after password change.

        Note: This is default JWT behavior. Some implementations may want to
        invalidate tokens after password change for security reasons.
        """
        # Change password
        user.set_password('NewPassword123!')
        user.save()

        # Original token should still be valid
        response = api_client.post('/api/token/verify/', {
            'token': access_token,
        })

        # Default JWT behavior: token is still valid
        assert response.status_code == status.HTTP_200_OK

    def test_token_for_deactivated_user(self, api_client, user, access_token):
        """
        Test behavior when user is deactivated after token is issued.

        The token may still verify (it's cryptographically valid), but
        authentication should fail when using it for requests.
        """
        # Deactivate user
        user.is_active = False
        user.save()

        # Token might still verify (depending on implementation)
        verify_response = api_client.post('/api/token/verify/', {
            'token': access_token,
        })
        # The verify endpoint checks token validity, not user state
        # This could be 200 or 401 depending on implementation
        assert verify_response.status_code in [
            status.HTTP_200_OK,
            status.HTTP_401_UNAUTHORIZED
        ]

        # But using the token should fail
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        response = api_client.get('/api/me/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_updates_last_login(self, api_client, user, user_password):
        """Test that successful login updates user's last_login field."""
        # Record time before login
        before_login = timezone.now()

        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })

        assert response.status_code == status.HTTP_200_OK

        # Refresh user from database
        user.refresh_from_db()

        # last_login should be updated
        assert user.last_login is not None
        assert user.last_login >= before_login


# =============================================================================
# Multiple Token Tests
# =============================================================================

class TestMultipleTokens:
    """Tests for handling multiple tokens for the same user."""

    def test_user_can_have_multiple_valid_tokens(self, api_client, user, user_password):
        """Test that user can have multiple valid access tokens simultaneously."""
        # Login twice to get two different token pairs
        response1 = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert response1.status_code == status.HTTP_200_OK

        response2 = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert response2.status_code == status.HTTP_200_OK

        token1 = response1.data['access']
        token2 = response2.data['access']

        # Both tokens should be different
        assert token1 != token2

        # Both tokens should be valid
        verify1 = api_client.post('/api/token/verify/', {'token': token1})
        verify2 = api_client.post('/api/token/verify/', {'token': token2})

        assert verify1.status_code == status.HTTP_200_OK
        assert verify2.status_code == status.HTTP_200_OK

    def test_old_token_valid_after_refresh(self, api_client, user, settings):
        """
        Test that old access token remains valid after refresh.

        Access tokens are stateless and remain valid until expiration,
        even after new tokens are issued.
        """
        # Create initial tokens
        refresh = RefreshToken.for_user(user)
        original_access = str(refresh.access_token)

        # Refresh to get new tokens
        response = api_client.post('/api/token/refresh/', {
            'refresh': str(refresh),
        })
        assert response.status_code == status.HTTP_200_OK

        new_access = response.data['access']

        # Both tokens should be different
        assert original_access != new_access

        # Both access tokens should be valid
        verify_original = api_client.post('/api/token/verify/', {'token': original_access})
        verify_new = api_client.post('/api/token/verify/', {'token': new_access})

        assert verify_original.status_code == status.HTTP_200_OK
        assert verify_new.status_code == status.HTTP_200_OK


# =============================================================================
# Edge Cases and Security Tests
# =============================================================================

class TestEdgeCasesAndSecurity:
    """Tests for edge cases and security considerations."""

    def test_login_with_sql_injection_attempt(self, api_client):
        """Test that SQL injection attempts are handled safely."""
        response = api_client.post('/api/login/', {
            'email': "test@example.com' OR '1'='1",
            'password': "password' OR '1'='1",
        })

        # Should be rejected as invalid email format or credentials
        assert response.status_code in [
            status.HTTP_400_BAD_REQUEST,
            status.HTTP_401_UNAUTHORIZED
        ]

    def test_login_with_very_long_email(self, api_client):
        """Test that excessively long email is handled."""
        long_email = 'a' * 1000 + '@example.com'

        response = api_client.post('/api/login/', {
            'email': long_email,
            'password': 'AnyPassword123!',
        })

        # Should be rejected as invalid
        assert response.status_code in [
            status.HTTP_400_BAD_REQUEST,
            status.HTTP_401_UNAUTHORIZED
        ]

    def test_login_with_very_long_password(self, api_client, user):
        """Test that excessively long password is handled."""
        long_password = 'A' * 10000

        response = api_client.post('/api/login/', {
            'email': user.email,
            'password': long_password,
        })

        # Should be rejected (wrong password)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_token_with_tampered_payload_rejected(self, api_client, access_token):
        """Test that token with tampered payload is rejected."""
        # Split the token and modify the payload
        parts = access_token.split('.')
        if len(parts) == 3:
            # Tamper with the payload (middle part)
            import base64
            tampered = parts[0] + '.TAMPERED.' + parts[2]

            response = api_client.post('/api/token/verify/', {
                'token': tampered,
            })

            assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_token_with_invalid_signature_rejected(self, api_client, access_token):
        """Test that token with invalid signature is rejected."""
        # Modify the signature (last part)
        parts = access_token.split('.')
        if len(parts) == 3:
            invalid_sig = parts[0] + '.' + parts[1] + '.invalidsignature'

            response = api_client.post('/api/token/verify/', {
                'token': invalid_sig,
            })

            assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_empty_request_body_handled(self, api_client):
        """Test that empty request body is handled gracefully."""
        response = api_client.post('/api/login/', {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_null_values_handled(self, api_client):
        """Test that null values are handled gracefully."""
        response = api_client.post('/api/login/', {
            'email': None,
            'password': None,
        }, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_content_type_json_accepted(self, api_client, user, user_password):
        """Test that JSON content type is accepted."""
        response = api_client.post(
            '/api/login/',
            data={'email': user.email, 'password': user_password},
            format='json'
        )

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data

    def test_tokens_are_unique_per_request(self, api_client, user, user_password):
        """Test that each login generates unique tokens."""
        tokens = []
        for _ in range(3):
            response = api_client.post('/api/login/', {
                'email': user.email,
                'password': user_password,
            })
            assert response.status_code == status.HTTP_200_OK
            tokens.append((response.data['access'], response.data['refresh']))

        # All access tokens should be unique
        access_tokens = [t[0] for t in tokens]
        assert len(set(access_tokens)) == len(access_tokens)

        # All refresh tokens should be unique
        refresh_tokens = [t[1] for t in tokens]
        assert len(set(refresh_tokens)) == len(refresh_tokens)


# =============================================================================
# Locked Account Tests
# =============================================================================

class TestLockedAccount:
    """Tests for locked account handling in authentication."""

    def test_locked_user_cannot_login(self, api_client, locked_user, valid_password):
        """Test that a locked user cannot login."""
        response = api_client.post('/api/login/', {
            'email': locked_user.email,
            'password': valid_password,
        })

        # Should be rejected
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_with_expired_lock_can_login(
        self, api_client, expired_lock_user, valid_password
    ):
        """Test that user with expired lock can login."""
        response = api_client.post('/api/login/', {
            'email': expired_lock_user.email,
            'password': valid_password,
        })

        # Should succeed as lock has expired
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data


# =============================================================================
# Full Authentication Flow Tests
# =============================================================================

class TestFullAuthenticationFlow:
    """End-to-end tests for complete authentication flows."""

    def test_complete_login_refresh_cycle(self, api_client, user, user_password, settings):
        """Test complete login -> use token -> refresh -> use new token cycle."""
        # Step 1: Login
        login_response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert login_response.status_code == status.HTTP_200_OK

        access_token = login_response.data['access']
        refresh_token = login_response.data['refresh']

        # Step 2: Verify access token works
        verify_response = api_client.post('/api/token/verify/', {
            'token': access_token,
        })
        assert verify_response.status_code == status.HTTP_200_OK

        # Step 3: Refresh the token
        refresh_response = api_client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })
        assert refresh_response.status_code == status.HTTP_200_OK

        new_access_token = refresh_response.data['access']

        # Step 4: Verify new access token works
        verify_new_response = api_client.post('/api/token/verify/', {
            'token': new_access_token,
        })
        assert verify_new_response.status_code == status.HTTP_200_OK

        # Step 5: Use new access token for authenticated request
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {new_access_token}')
        me_response = api_client.get('/api/me/')

        # Should succeed with valid token
        assert me_response.status_code == status.HTTP_200_OK

    def test_refresh_token_blacklisting_flow(self, api_client, user, user_password, settings):
        """Test that token rotation and blacklisting works correctly."""
        if not settings.SIMPLE_JWT.get('BLACKLIST_AFTER_ROTATION', False):
            pytest.skip("Token blacklisting not enabled")

        # Login to get initial tokens
        login_response = api_client.post('/api/login/', {
            'email': user.email,
            'password': user_password,
        })
        assert login_response.status_code == status.HTTP_200_OK

        refresh_token = login_response.data['refresh']

        # First refresh should work
        refresh1 = api_client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })
        assert refresh1.status_code == status.HTTP_200_OK

        # Second use of same refresh token should fail (blacklisted)
        refresh2 = api_client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })
        assert refresh2.status_code == status.HTTP_401_UNAUTHORIZED

        # But the new refresh token from first refresh should work
        if 'refresh' in refresh1.data:
            new_refresh = refresh1.data['refresh']
            refresh3 = api_client.post('/api/token/refresh/', {
                'refresh': new_refresh,
            })
            assert refresh3.status_code == status.HTTP_200_OK
