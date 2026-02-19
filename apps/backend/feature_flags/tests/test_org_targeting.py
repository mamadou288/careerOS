"""
Tests for organization-level feature flag targeting.

This module tests multi-tenant organization-level flag targeting to ensure:
- Flags can be targeted to specific organizations
- Users from different organizations see correct flag states
- Organization-level overrides take precedence over global settings
- Missing flags return False gracefully
- Edge cases are handled correctly

These tests verify the core feature of multi-tenant feature flags
where different organizations can have different feature states.
"""

import pytest
from unittest.mock import patch, MagicMock
from rest_framework import status

from feature_flags.utils import (
    org_flag_is_active,
    flag_is_active_for_user,
    get_all_flags_for_request,
    get_user_organization,
    _check_organization_override,
)


pytestmark = pytest.mark.django_db


# =============================================================================
# org_flag_is_active() Tests
# =============================================================================

class TestOrgFlagIsActive:
    """Tests for the org_flag_is_active() utility function."""

    def test_flag_active_for_targeted_organization(
        self, mock_request_org_a, org_feature_flag, org_a
    ):
        """Test that flag is active for the targeted organization."""
        # org_feature flag has note: org:{org_a.id}:enabled
        result = org_flag_is_active(mock_request_org_a, 'org_feature')
        assert result is True

    def test_flag_inactive_for_non_targeted_organization(
        self, mock_request_org_b, org_feature_flag, org_b
    ):
        """Test that flag is inactive for organizations not targeted."""
        # org_feature flag targets org_a, not org_b
        result = org_flag_is_active(mock_request_org_b, 'org_feature')
        assert result is False

    def test_global_enabled_flag_active_for_all_orgs(
        self, mock_request_org_a, mock_request_org_b, global_enabled_flag
    ):
        """Test that globally enabled flag is active for all organizations."""
        assert org_flag_is_active(mock_request_org_a, 'global_enabled') is True
        assert org_flag_is_active(mock_request_org_b, 'global_enabled') is True

    def test_global_disabled_flag_inactive_for_all_orgs(
        self, mock_request_org_a, mock_request_org_b, global_disabled_flag
    ):
        """Test that globally disabled flag is inactive for all organizations."""
        assert org_flag_is_active(mock_request_org_a, 'global_disabled') is False
        assert org_flag_is_active(mock_request_org_b, 'global_disabled') is False

    def test_nonexistent_flag_returns_false(self, mock_request_org_a):
        """Test that non-existent flag returns False gracefully."""
        result = org_flag_is_active(mock_request_org_a, 'nonexistent_flag')
        assert result is False

    def test_user_without_organization_falls_back_to_waffle(
        self, mock_request_no_org, global_enabled_flag, global_disabled_flag
    ):
        """Test that users without organization use waffle's default evaluation."""
        # Global enabled should be True
        assert org_flag_is_active(mock_request_no_org, 'global_enabled') is True
        # Global disabled should be False
        assert org_flag_is_active(mock_request_no_org, 'global_disabled') is False

    def test_organization_disabled_override(
        self, mock_request_org_a, waffle_flag_factory, org_a
    ):
        """Test that org:{id}:disabled in notes disables flag for that org."""
        # Create flag with disabled override for org_a
        flag = waffle_flag_factory(
            name='org_disabled_test',
            everyone=True,  # Globally enabled
            note=f'org:{org_a.id}:disabled',
        )

        # Should be disabled for org_a despite everyone=True
        result = org_flag_is_active(mock_request_org_a, 'org_disabled_test')
        assert result is False


class TestOrgFlagIsActiveEdgeCases:
    """Edge case tests for org_flag_is_active()."""

    def test_flag_with_multiple_org_targets(
        self, mock_request_org_a, mock_request_org_b, waffle_flag_factory, org_a, org_b
    ):
        """Test flag with multiple organization targets in notes."""
        flag = waffle_flag_factory(
            name='multi_org_flag',
            everyone=False,
            note=f'org:{org_a.id}:enabled org:{org_b.id}:enabled',
        )

        # Both orgs should have the flag enabled
        assert org_flag_is_active(mock_request_org_a, 'multi_org_flag') is True
        assert org_flag_is_active(mock_request_org_b, 'multi_org_flag') is True

    def test_flag_with_mixed_org_targets(
        self, mock_request_org_a, mock_request_org_b, waffle_flag_factory, org_a, org_b
    ):
        """Test flag with enabled for one org and disabled for another."""
        flag = waffle_flag_factory(
            name='mixed_org_flag',
            everyone=False,
            note=f'org:{org_a.id}:enabled org:{org_b.id}:disabled',
        )

        assert org_flag_is_active(mock_request_org_a, 'mixed_org_flag') is True
        assert org_flag_is_active(mock_request_org_b, 'mixed_org_flag') is False

    def test_exception_handling_returns_false(self, mock_request_org_a):
        """Test that exceptions during flag check return False safely."""
        with patch('feature_flags.utils.get_waffle_flag_model') as mock_flag:
            mock_flag.side_effect = Exception('Database error')
            result = org_flag_is_active(mock_request_org_a, 'any_flag')
            assert result is False


# =============================================================================
# _check_organization_override() Tests
# =============================================================================

class TestCheckOrganizationOverride:
    """Tests for the _check_organization_override() helper function."""

    def test_returns_true_for_enabled_org_note(
        self, org_feature_flag, org_a
    ):
        """Test that org:{id}:enabled returns True."""
        result = _check_organization_override(org_feature_flag, org_a)
        assert result is True

    def test_returns_false_for_disabled_org_note(
        self, waffle_flag_factory, org_a
    ):
        """Test that org:{id}:disabled returns False."""
        flag = waffle_flag_factory(
            name='test_disabled',
            note=f'org:{org_a.id}:disabled',
        )
        result = _check_organization_override(flag, org_a)
        assert result is False

    def test_returns_none_for_no_org_override(
        self, waffle_flag_factory, org_b
    ):
        """Test that None is returned when no org override exists."""
        flag = waffle_flag_factory(
            name='test_no_override',
            note='some other notes',
        )
        result = _check_organization_override(flag, org_b)
        assert result is None

    def test_returns_none_for_empty_notes(
        self, waffle_flag_factory, org_a
    ):
        """Test that None is returned for empty notes."""
        flag = waffle_flag_factory(
            name='test_empty_notes',
            note='',
        )
        result = _check_organization_override(flag, org_a)
        assert result is None


# =============================================================================
# get_user_organization() Tests
# =============================================================================

class TestGetUserOrganization:
    """Tests for the get_user_organization() helper function."""

    def test_returns_org_from_request_attribute(self, mock_request_org_a, org_a):
        """Test that organization is returned from request.organization attribute."""
        result = get_user_organization(mock_request_org_a)
        assert result == org_a

    def test_returns_org_from_user_membership(
        self, mock_request_factory, user_org_a, org_a
    ):
        """Test fallback to user's organization membership."""
        request = mock_request_factory.get('/')
        request.user = user_org_a
        # Don't set request.organization to test fallback

        result = get_user_organization(request)
        assert result == org_a

    def test_returns_none_for_unauthenticated(self, mock_request_factory):
        """Test that None is returned for unauthenticated users."""
        from django.contrib.auth.models import AnonymousUser
        request = mock_request_factory.get('/')
        request.user = AnonymousUser()

        result = get_user_organization(request)
        assert result is None

    def test_returns_none_for_user_without_membership(
        self, mock_request_no_org
    ):
        """Test that None is returned when user has no active membership."""
        result = get_user_organization(mock_request_no_org)
        assert result is None


# =============================================================================
# flag_is_active_for_user() Tests
# =============================================================================

class TestFlagIsActiveForUser:
    """Tests for the flag_is_active_for_user() utility function."""

    def test_user_in_flag_users_returns_true(
        self, user_org_a, waffle_flag_factory
    ):
        """Test that user explicitly in flag's users list sees flag as active."""
        flag = waffle_flag_factory(
            name='user_targeted',
            everyone=False,
        )
        flag.users.add(user_org_a)

        result = flag_is_active_for_user(user_org_a, 'user_targeted')
        assert result is True

    def test_user_not_in_flag_users_returns_false(
        self, user_org_b, waffle_flag_factory
    ):
        """Test that user not in flag's users list sees flag as inactive."""
        flag = waffle_flag_factory(
            name='user_targeted_2',
            everyone=False,
        )
        # Don't add user_org_b to flag's users

        result = flag_is_active_for_user(user_org_b, 'user_targeted_2')
        assert result is False

    def test_everyone_true_returns_true(
        self, user_org_a, global_enabled_flag
    ):
        """Test that everyone=True returns True for any user."""
        result = flag_is_active_for_user(user_org_a, 'global_enabled')
        assert result is True

    def test_everyone_false_returns_false(
        self, user_org_a, global_disabled_flag
    ):
        """Test that everyone=False returns False for users not targeted."""
        result = flag_is_active_for_user(user_org_a, 'global_disabled')
        assert result is False

    def test_nonexistent_flag_returns_false(self, user_org_a):
        """Test that non-existent flag returns False."""
        result = flag_is_active_for_user(user_org_a, 'nonexistent_user_flag')
        assert result is False


# =============================================================================
# get_all_flags_for_request() Tests
# =============================================================================

class TestGetAllFlagsForRequest:
    """Tests for the get_all_flags_for_request() utility function."""

    def test_returns_dict_of_flag_states(
        self, mock_request_org_a, global_enabled_flag, global_disabled_flag
    ):
        """Test that function returns dictionary of flag states."""
        result = get_all_flags_for_request(mock_request_org_a)

        assert isinstance(result, dict)
        assert 'global_enabled' in result
        assert result['global_enabled'] is True
        assert 'global_disabled' in result
        assert result['global_disabled'] is False

    def test_org_targeting_reflected_in_results(
        self, mock_request_org_a, mock_request_org_b, org_feature_flag
    ):
        """Test that organization targeting is reflected in all flags result."""
        result_a = get_all_flags_for_request(mock_request_org_a)
        result_b = get_all_flags_for_request(mock_request_org_b)

        # org_feature targets org_a
        assert result_a.get('org_feature') is True
        assert result_b.get('org_feature') is False

    def test_excludes_superuser_only_flags(
        self, mock_request_org_a, waffle_flag_factory
    ):
        """Test that superuser-only flags are excluded from results."""
        superuser_flag = waffle_flag_factory(
            name='superuser_only',
            superusers=True,
            everyone=True,
        )

        result = get_all_flags_for_request(mock_request_org_a)
        # superuser_only should not appear (filtered by superusers=False query)
        assert 'superuser_only' not in result


# =============================================================================
# API Integration Tests
# =============================================================================

class TestFeatureFlagsAPIOrganizationTargeting:
    """API integration tests for organization-level feature flag targeting."""

    def test_api_returns_org_targeted_flag_active_for_org_a(
        self, client_org_a, org_feature_flag
    ):
        """Test that API returns is_active: true for org A user."""
        response = client_org_a.get('/api/feature-flags/')

        assert response.status_code == status.HTTP_200_OK

        flags_dict = {f['name']: f['is_active'] for f in response.data}
        assert flags_dict.get('org_feature') is True

    def test_api_returns_org_targeted_flag_inactive_for_org_b(
        self, client_org_b, org_feature_flag
    ):
        """Test that API returns is_active: false for org B user."""
        response = client_org_b.get('/api/feature-flags/')

        assert response.status_code == status.HTTP_200_OK

        flags_dict = {f['name']: f['is_active'] for f in response.data}
        assert flags_dict.get('org_feature') is False

    def test_individual_flag_check_respects_org_targeting(
        self, client_org_a, client_org_b, org_feature_flag
    ):
        """Test that individual flag check endpoint respects org targeting."""
        # Org A should see flag as active
        response_a = client_org_a.get('/api/feature-flags/org_feature/')
        assert response_a.status_code == status.HTTP_200_OK
        assert response_a.data['is_active'] is True

        # Org B should see flag as inactive
        response_b = client_org_b.get('/api/feature-flags/org_feature/')
        assert response_b.status_code == status.HTTP_200_OK
        assert response_b.data['is_active'] is False

    def test_api_handles_nonexistent_flag_gracefully(
        self, client_org_a
    ):
        """Test that API returns is_active: false for non-existent flags."""
        response = client_org_a.get('/api/feature-flags/nonexistent_flag_api/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'nonexistent_flag_api'
        assert response.data['is_active'] is False


# =============================================================================
# End-to-End Organization Targeting Flow
# =============================================================================

class TestE2EOrganizationTargeting:
    """End-to-end tests for organization-level feature flag targeting workflow."""

    def test_complete_org_targeting_flow(
        self, client_org_a, client_org_b, waffle_flag_factory, org_a, org_b
    ):
        """
        Test complete organization targeting workflow:
        1. Create flag targeting org A
        2. Verify org A user sees flag as active
        3. Verify org B user sees flag as inactive
        4. Update flag to target org B instead
        5. Verify states are reversed
        """
        # Step 1: Create flag targeting org A
        flag = waffle_flag_factory(
            name='e2e_org_feature',
            everyone=False,
            note=f'org:{org_a.id}:enabled',
        )

        # Step 2: Org A should see it active
        response_a = client_org_a.get('/api/feature-flags/e2e_org_feature/')
        assert response_a.data['is_active'] is True

        # Step 3: Org B should see it inactive
        response_b = client_org_b.get('/api/feature-flags/e2e_org_feature/')
        assert response_b.data['is_active'] is False

        # Step 4: Update flag to target org B instead
        flag.note = f'org:{org_b.id}:enabled'
        flag.save()

        # Step 5: Verify states are reversed
        response_a_after = client_org_a.get('/api/feature-flags/e2e_org_feature/')
        response_b_after = client_org_b.get('/api/feature-flags/e2e_org_feature/')

        assert response_a_after.data['is_active'] is False
        assert response_b_after.data['is_active'] is True

    def test_global_override_behavior(
        self, client_org_a, client_org_b, waffle_flag_factory, org_a
    ):
        """
        Test that organization-specific disable overrides global enable.
        """
        # Create globally enabled flag with org A disabled
        flag = waffle_flag_factory(
            name='global_with_org_disable',
            everyone=True,  # Globally enabled
            note=f'org:{org_a.id}:disabled',
        )

        # Org A should see it disabled (org override takes precedence)
        response_a = client_org_a.get('/api/feature-flags/global_with_org_disable/')
        assert response_a.data['is_active'] is False

        # Org B should see it enabled (global setting applies)
        response_b = client_org_b.get('/api/feature-flags/global_with_org_disable/')
        assert response_b.data['is_active'] is True

    def test_unauthenticated_access_denied(self, api_client, org_feature_flag):
        """Test that unauthenticated users cannot access feature flags API."""
        response = api_client.get('/api/feature-flags/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
