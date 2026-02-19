"""
Integration tests for the Audit Log REST API endpoint.

This module tests the audit log API functionality including:
- API endpoint access and response format
- Admin-only permission enforcement
- Filtering, searching, and ordering capabilities
- Pagination of results
"""

import pytest
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from auditlog.models import LogEntry
from auditlog.context import set_actor

from app_users.models import AppUser, Profile


pytestmark = pytest.mark.django_db


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def admin_user(db, user_password):
    """
    Creates a superuser/admin for testing admin-only endpoints.
    """
    return AppUser.objects.create_superuser(
        email='audit_api_admin@example.com',
        password=user_password,
    )


@pytest.fixture
def regular_user(db, user_password):
    """
    Creates a regular (non-admin) user for permission testing.
    """
    user = AppUser.objects.create_user(
        email='audit_api_regular@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def admin_client(api_client, admin_user):
    """
    Returns an authenticated API client for the admin user.
    """
    refresh = RefreshToken.for_user(admin_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def regular_client(regular_user):
    """
    Returns an authenticated API client for a regular (non-admin) user.
    """
    client = APIClient()
    refresh = RefreshToken.for_user(regular_user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return client


@pytest.fixture
def clear_audit_logs(db):
    """
    Clears all audit logs before the test.
    """
    LogEntry.objects.all().delete()
    yield
    LogEntry.objects.all().delete()


@pytest.fixture
def sample_audit_logs(db, admin_user, user_password, clear_audit_logs):
    """
    Creates sample audit log entries for testing.
    Returns a list of created log entries.
    """
    logs = []

    # Create some users with actor attribution to generate audit logs
    with set_actor(admin_user):
        for i in range(5):
            user = AppUser.objects.create_user(
                email=f'sample_audit_user_{i}@example.com',
                password=user_password,
                is_active=True,
            )
            # Update to generate UPDATE log entries
            user.first_name = f'User{i}'
            user.save()

        # Create a profile to generate logs for different content type
        profile = Profile.objects.create(
            user=AppUser.objects.first(),
            first_name='Test',
            last_name='Profile',
        )

    # Return the created log entries
    logs = list(LogEntry.objects.all().order_by('-timestamp'))
    return logs


# =============================================================================
# API Endpoint Tests
# =============================================================================

class TestAuditLogAPIEndpoint:
    """Tests for the GET /api/audit-logs/ endpoint."""

    def test_audit_log_api_endpoint_returns_data(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify GET /api/audit-logs/ returns LogEntry data.

        This test ensures that:
        1. The endpoint returns 200 OK for admin users
        2. The response contains audit log entries
        3. Each entry has expected fields
        """
        response = admin_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_200_OK

        # Response should be a list (or paginated results)
        data = response.data
        if isinstance(data, dict) and 'results' in data:
            # Paginated response
            results = data['results']
        else:
            # Non-paginated list response
            results = data

        assert len(results) > 0, "Should have audit log entries"

        # Verify response structure
        first_entry = results[0]
        assert 'id' in first_entry
        assert 'content_type' in first_entry
        assert 'object_pk' in first_entry
        assert 'action' in first_entry
        assert 'timestamp' in first_entry
        assert 'actor' in first_entry

    def test_audit_log_api_endpoint_pagination(
        self, admin_client, sample_audit_logs, settings
    ):
        """
        Verify the API supports pagination.
        """
        response = admin_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_200_OK

        # Check pagination keys if pagination is enabled
        if isinstance(response.data, dict):
            # Paginated response should have count and results
            if 'results' in response.data:
                assert 'count' in response.data
                assert isinstance(response.data['results'], list)

    def test_audit_log_api_detail_endpoint(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify GET /api/audit-logs/{id}/ returns detailed LogEntry data.
        """
        # Get a log entry ID
        log_entry = sample_audit_logs[0]

        response = admin_client.get(f'/api/audit-logs/{log_entry.id}/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == log_entry.id
        assert 'content_type' in response.data
        assert 'changes' in response.data

    def test_audit_log_api_nonexistent_returns_404(self, admin_client):
        """
        Verify requesting non-existent audit log returns 404.
        """
        response = admin_client.get('/api/audit-logs/999999/')

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_audit_log_api_default_ordering(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify audit logs are ordered by timestamp descending (newest first).
        """
        response = admin_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        if len(results) >= 2:
            # Verify timestamps are in descending order
            timestamps = [entry['timestamp'] for entry in results]
            assert timestamps == sorted(timestamps, reverse=True), \
                "Audit logs should be ordered by timestamp descending"


# =============================================================================
# Permission Tests
# =============================================================================

class TestAuditLogAPIPermissions:
    """Tests for API endpoint permission enforcement."""

    def test_audit_log_api_requires_authentication(
        self, api_client, sample_audit_logs
    ):
        """
        Verify unauthenticated requests are rejected with 401.
        """
        response = api_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_audit_log_api_non_admin_forbidden(
        self, regular_client, sample_audit_logs
    ):
        """
        Verify non-admin users receive 403 Forbidden.

        The audit log API should only be accessible by admin users
        (is_staff=True or is_superuser=True).
        """
        response = regular_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_audit_log_api_admin_allowed(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify admin users can access the audit log API.
        """
        response = admin_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_200_OK

    def test_audit_log_api_staff_user_allowed(
        self, db, api_client, user_password, sample_audit_logs
    ):
        """
        Verify staff users (is_staff=True) can access the audit log API.
        """
        # Create a staff user (not superuser)
        staff_user = AppUser.objects.create_user(
            email='staff_audit_user@example.com',
            password=user_password,
            is_active=True,
            is_staff=True,
        )

        refresh = RefreshToken.for_user(staff_user)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        response = api_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_200_OK

    def test_audit_log_api_detail_requires_admin(
        self, regular_client, sample_audit_logs
    ):
        """
        Verify detail endpoint also requires admin permission.
        """
        log_entry = sample_audit_logs[0]

        response = regular_client.get(f'/api/audit-logs/{log_entry.id}/')

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_audit_log_api_is_read_only(self, admin_client, sample_audit_logs):
        """
        Verify the API is read-only (POST, PUT, DELETE not allowed).
        """
        # POST should not be allowed
        post_response = admin_client.post('/api/audit-logs/', {})
        assert post_response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

        log_entry = sample_audit_logs[0]

        # PUT should not be allowed
        put_response = admin_client.put(f'/api/audit-logs/{log_entry.id}/', {})
        assert put_response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

        # DELETE should not be allowed
        delete_response = admin_client.delete(f'/api/audit-logs/{log_entry.id}/')
        assert delete_response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED


# =============================================================================
# Filtering Tests
# =============================================================================

class TestAuditLogAPIFiltering:
    """Tests for API filtering capabilities."""

    def test_audit_log_api_filter_by_content_type(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify filtering by content_type works correctly.
        """
        # Get the content type for AppUser
        appuser_ct = ContentType.objects.get_for_model(AppUser)

        response = admin_client.get(
            f'/api/audit-logs/?content_type={appuser_ct.id}'
        )

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        # All results should be for AppUser content type
        for entry in results:
            assert entry['content_type'] == appuser_ct.id

    def test_audit_log_api_filter_by_action(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify filtering by action type works correctly.
        """
        # Filter by CREATE action (action=0)
        response = admin_client.get('/api/audit-logs/?action=0')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        # All results should be CREATE actions
        for entry in results:
            assert entry['action'] == LogEntry.Action.CREATE

    def test_audit_log_api_filter_by_actor(
        self, admin_client, admin_user, sample_audit_logs
    ):
        """
        Verify filtering by actor (user) works correctly.
        """
        response = admin_client.get(
            f'/api/audit-logs/?actor={admin_user.id}'
        )

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        # All results should have the specified actor
        for entry in results:
            assert entry['actor'] == str(admin_user.id)

    def test_audit_log_api_filter_by_actor_isnull(
        self, admin_client, db, user_password, clear_audit_logs
    ):
        """
        Verify filtering by actor__isnull works correctly.
        """
        # Create a user without setting an actor (system operation)
        user = AppUser.objects.create_user(
            email='no_actor_test@example.com',
            password=user_password,
            is_active=True,
        )

        # Filter for entries without actor
        response = admin_client.get('/api/audit-logs/?actor__isnull=true')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        # All results should have null actor
        for entry in results:
            assert entry['actor'] is None

    def test_audit_log_api_filter_by_timestamp_gte(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify filtering by timestamp (greater than or equal) works correctly.
        """
        # Get a timestamp in the past
        past_time = (timezone.now() - timezone.timedelta(hours=1)).isoformat()

        response = admin_client.get(
            f'/api/audit-logs/?timestamp__gte={past_time}'
        )

        assert response.status_code == status.HTTP_200_OK

    def test_audit_log_api_filter_by_timestamp_lte(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify filtering by timestamp (less than or equal) works correctly.
        """
        future_time = (timezone.now() + timezone.timedelta(hours=1)).isoformat()

        response = admin_client.get(
            f'/api/audit-logs/?timestamp__lte={future_time}'
        )

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        # Should return all entries since future_time is ahead
        assert len(results) > 0


# =============================================================================
# Ordering Tests
# =============================================================================

class TestAuditLogAPIOrdering:
    """Tests for API ordering capabilities."""

    def test_audit_log_api_order_by_timestamp_asc(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify ordering by timestamp ascending works.
        """
        response = admin_client.get('/api/audit-logs/?ordering=timestamp')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        if len(results) >= 2:
            timestamps = [entry['timestamp'] for entry in results]
            assert timestamps == sorted(timestamps), \
                "Audit logs should be ordered by timestamp ascending"

    def test_audit_log_api_order_by_timestamp_desc(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify ordering by timestamp descending works.
        """
        response = admin_client.get('/api/audit-logs/?ordering=-timestamp')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        if len(results) >= 2:
            timestamps = [entry['timestamp'] for entry in results]
            assert timestamps == sorted(timestamps, reverse=True), \
                "Audit logs should be ordered by timestamp descending"

    def test_audit_log_api_order_by_action(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify ordering by action type works.
        """
        response = admin_client.get('/api/audit-logs/?ordering=action')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        if len(results) >= 2:
            actions = [entry['action'] for entry in results]
            assert actions == sorted(actions), \
                "Audit logs should be ordered by action"


# =============================================================================
# Search Tests
# =============================================================================

class TestAuditLogAPISearch:
    """Tests for API search capabilities."""

    def test_audit_log_api_search_by_object_repr(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify searching by object_repr works.
        """
        # Search for users with "sample_audit_user" in representation
        response = admin_client.get(
            '/api/audit-logs/?search=sample_audit_user'
        )

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        # Results should match the search term
        assert len(results) > 0

    def test_audit_log_api_search_by_object_pk(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify searching by object_pk works.
        """
        # Get an object_pk to search for
        if sample_audit_logs:
            object_pk = sample_audit_logs[0].object_pk

            response = admin_client.get(
                f'/api/audit-logs/?search={object_pk}'
            )

            assert response.status_code == status.HTTP_200_OK


# =============================================================================
# Response Format Tests
# =============================================================================

class TestAuditLogAPIResponseFormat:
    """Tests for API response format and serialization."""

    def test_audit_log_list_serializer_fields(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify list serializer returns expected minimal fields.
        """
        response = admin_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        if results:
            entry = results[0]
            # List serializer fields
            expected_fields = [
                'id', 'content_type', 'content_type_name',
                'object_pk', 'object_repr', 'action', 'action_display',
                'timestamp', 'actor', 'actor_email'
            ]
            for field in expected_fields:
                assert field in entry, f"Missing field: {field}"

    def test_audit_log_detail_serializer_fields(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify detail serializer returns full change data.
        """
        log_entry = sample_audit_logs[0]

        response = admin_client.get(f'/api/audit-logs/{log_entry.id}/')

        assert response.status_code == status.HTTP_200_OK

        # Detail serializer should include changes
        assert 'changes' in response.data

    def test_audit_log_action_display_values(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify action_display shows human-readable action names.
        """
        response = admin_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        valid_action_displays = ['Create', 'Update', 'Delete', 'Access']

        for entry in results:
            assert entry['action_display'] in valid_action_displays, \
                f"Invalid action_display: {entry['action_display']}"

    def test_audit_log_actor_email_populated(
        self, admin_client, admin_user, sample_audit_logs
    ):
        """
        Verify actor_email is populated when actor is set.
        """
        # Filter for entries with actor
        response = admin_client.get(
            f'/api/audit-logs/?actor={admin_user.id}'
        )

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        for entry in results:
            if entry['actor'] is not None:
                assert entry['actor_email'] == admin_user.email

    def test_audit_log_content_type_name_populated(
        self, admin_client, sample_audit_logs
    ):
        """
        Verify content_type_name contains model name.
        """
        response = admin_client.get('/api/audit-logs/')

        assert response.status_code == status.HTTP_200_OK

        if isinstance(response.data, dict) and 'results' in response.data:
            results = response.data['results']
        else:
            results = response.data

        for entry in results:
            assert entry['content_type_name'] is not None
            # Should be lowercase model name
            assert entry['content_type_name'] in ['appuser', 'profile']
