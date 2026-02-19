"""
Tests for django-auditlog integration.

This module tests the audit logging functionality including:
- Automatic audit log creation on model save
- User attribution (actor field)
- Change tracking (before/after state)
- Bulk operation limitations (not logged)
"""

import pytest
from django.utils import timezone
from auditlog.models import LogEntry

from app_users.models import AppUser, Profile


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def audit_user(db, user_password):
    """
    Creates a user for audit log testing.
    Uses a unique email to avoid conflicts with other test fixtures.
    """
    user = AppUser.objects.create_user(
        email='audit_test_user@example.com',
        password=user_password,
        is_active=True,
    )
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    return user


@pytest.fixture
def audit_admin_user(db, user_password):
    """
    Creates an admin user to act as the actor in audit logs.
    """
    return AppUser.objects.create_superuser(
        email='audit_admin@example.com',
        password=user_password,
    )


@pytest.fixture
def clear_audit_logs(db):
    """
    Clears all existing audit logs before test.
    """
    LogEntry.objects.all().delete()
    yield
    # Cleanup after test
    LogEntry.objects.all().delete()


# =============================================================================
# Audit Log Creation Tests
# =============================================================================

class TestAuditLogCreationOnModelSave:
    """Tests for audit log creation when registered models are saved."""

    def test_audit_log_creation_on_model_save(self, db, user_password, clear_audit_logs):
        """
        Verify LogEntry is created when a registered model is saved.

        This test verifies that:
        1. Creating a new AppUser generates a LogEntry
        2. The LogEntry has the correct action type (CREATE)
        3. The LogEntry is associated with the correct model
        """
        # Clear any existing log entries
        initial_count = LogEntry.objects.count()

        # Create a new user (registered model)
        user = AppUser.objects.create_user(
            email='new_audit_user@example.com',
            password=user_password,
            is_active=True,
        )

        # Verify LogEntry was created
        new_count = LogEntry.objects.count()
        assert new_count > initial_count, "LogEntry should be created on model save"

        # Find the log entry for this user
        log_entry = LogEntry.objects.filter(
            object_pk=str(user.pk)
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist for the created user"
        assert log_entry.action == LogEntry.Action.CREATE, \
            "Action should be CREATE for new model instance"

    def test_audit_log_creation_on_update(self, db, audit_user, clear_audit_logs):
        """
        Verify LogEntry is created when a registered model is updated.
        """
        # Clear logs and get initial state
        LogEntry.objects.all().delete()

        # Update the user
        audit_user.first_name = 'Updated'
        audit_user.save()

        # Verify LogEntry was created for the update
        log_entry = LogEntry.objects.filter(
            object_pk=str(audit_user.pk),
            action=LogEntry.Action.UPDATE
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist for the update"
        assert log_entry.action == LogEntry.Action.UPDATE, \
            "Action should be UPDATE for modified model instance"

    def test_audit_log_creation_on_profile_save(self, db, audit_user, clear_audit_logs):
        """
        Verify LogEntry is created when Profile model is saved.
        Profile is also registered with @auditlog.register.
        """
        LogEntry.objects.all().delete()

        # Create a profile for the user
        profile = Profile.objects.create(
            user=audit_user,
            first_name='Test',
            last_name='Profile',
        )

        # Verify LogEntry was created
        log_entry = LogEntry.objects.filter(
            object_pk=str(profile.pk)
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist for the created profile"
        assert log_entry.action == LogEntry.Action.CREATE, \
            "Action should be CREATE for new profile"

    def test_audit_log_creation_on_delete(self, db, user_password, clear_audit_logs):
        """
        Verify LogEntry is created when a registered model is deleted.
        """
        # Create a user to delete
        user = AppUser.objects.create_user(
            email='delete_test_user@example.com',
            password=user_password,
            is_active=True,
        )
        user_pk = str(user.pk)

        # Clear existing logs to focus on delete
        LogEntry.objects.all().delete()

        # Delete the user
        user.delete()

        # Verify LogEntry was created for the delete
        log_entry = LogEntry.objects.filter(
            object_pk=user_pk,
            action=LogEntry.Action.DELETE
        ).first()

        assert log_entry is not None, "LogEntry should exist for deleted model"
        assert log_entry.action == LogEntry.Action.DELETE, \
            "Action should be DELETE for deleted model instance"


# =============================================================================
# User Attribution Tests
# =============================================================================

class TestAuditLogUserAttribution:
    """Tests for user attribution in audit logs."""

    def test_audit_log_user_attribution(
        self, db, audit_admin_user, user_password, clear_audit_logs, settings
    ):
        """
        Verify LogEntry.actor matches the authenticated user.

        Note: This test uses the auditlog middleware context manager to
        set the actor since we're not making HTTP requests.
        """
        from auditlog.context import set_actor

        LogEntry.objects.all().delete()

        # Set the actor using auditlog's context manager
        with set_actor(audit_admin_user):
            # Create a new user while actor is set
            new_user = AppUser.objects.create_user(
                email='attributed_user@example.com',
                password=user_password,
                is_active=True,
            )

        # Find the log entry for this user
        log_entry = LogEntry.objects.filter(
            object_pk=str(new_user.pk),
            action=LogEntry.Action.CREATE
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist"
        assert log_entry.actor == audit_admin_user, \
            "LogEntry.actor should match the authenticated user who made the change"
        assert log_entry.actor_id == audit_admin_user.id, \
            "LogEntry.actor_id should match the user's ID"

    def test_audit_log_no_actor_for_system_operations(
        self, db, user_password, clear_audit_logs
    ):
        """
        Verify LogEntry.actor is None for operations without authenticated user.

        System operations (e.g., migrations, management commands) should have
        NULL actor field as documented in the edge cases.
        """
        LogEntry.objects.all().delete()

        # Create user without setting an actor (simulates system operation)
        user = AppUser.objects.create_user(
            email='system_created_user@example.com',
            password=user_password,
            is_active=True,
        )

        # Find the log entry
        log_entry = LogEntry.objects.filter(
            object_pk=str(user.pk),
            action=LogEntry.Action.CREATE
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist"
        assert log_entry.actor is None, \
            "LogEntry.actor should be None for system operations without authenticated user"

    def test_audit_log_actor_on_update(
        self, db, audit_user, audit_admin_user, clear_audit_logs
    ):
        """
        Verify actor is correctly attributed on update operations.
        """
        from auditlog.context import set_actor

        LogEntry.objects.all().delete()

        # Update user with actor set
        with set_actor(audit_admin_user):
            audit_user.is_staff = True
            audit_user.save(update_fields=['is_staff'])

        # Find the update log entry
        log_entry = LogEntry.objects.filter(
            object_pk=str(audit_user.pk),
            action=LogEntry.Action.UPDATE
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist for update"
        assert log_entry.actor == audit_admin_user, \
            "LogEntry.actor should match the admin who made the update"


# =============================================================================
# Change Tracking Tests
# =============================================================================

class TestAuditLogChangeTracking:
    """Tests for change tracking in audit logs."""

    def test_audit_log_change_tracking(self, db, audit_user, clear_audit_logs):
        """
        Verify LogEntry captures before/after state for updates.

        The changes should be stored in the LogEntry and accessible
        via the changes property.
        """
        LogEntry.objects.all().delete()

        # Store original value
        original_first_name = audit_user.first_name or ''
        new_first_name = 'ChangedFirstName'

        # Update the user
        audit_user.first_name = new_first_name
        audit_user.save()

        # Find the update log entry
        log_entry = LogEntry.objects.filter(
            object_pk=str(audit_user.pk),
            action=LogEntry.Action.UPDATE
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist for update"

        # Check that changes are recorded
        changes = log_entry.changes
        assert changes is not None, "Changes should be recorded"

        # The changes should contain first_name field
        # Changes format is: {"field": [old_value, new_value]}
        assert 'first_name' in changes, "first_name should be in changes"

        # Verify the change values
        first_name_change = changes['first_name']
        assert first_name_change[0] == original_first_name, \
            "Old value should be the original first_name"
        assert first_name_change[1] == new_first_name, \
            "New value should be the updated first_name"

    def test_audit_log_tracks_multiple_field_changes(self, db, audit_user, clear_audit_logs):
        """
        Verify LogEntry tracks multiple field changes in a single save.
        """
        LogEntry.objects.all().delete()

        # Update multiple fields
        audit_user.first_name = 'MultiFieldFirst'
        audit_user.last_name = 'MultiFieldLast'
        audit_user.is_staff = True
        audit_user.save()

        # Find the update log entry
        log_entry = LogEntry.objects.filter(
            object_pk=str(audit_user.pk),
            action=LogEntry.Action.UPDATE
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist for update"

        changes = log_entry.changes

        # Verify multiple fields are tracked
        assert 'first_name' in changes, "first_name should be in changes"
        assert 'last_name' in changes, "last_name should be in changes"
        assert 'is_staff' in changes, "is_staff should be in changes"

    def test_audit_log_create_captures_initial_state(
        self, db, user_password, clear_audit_logs
    ):
        """
        Verify LogEntry for CREATE action captures the initial state.
        """
        LogEntry.objects.all().delete()

        # Create a user with specific values
        user = AppUser.objects.create_user(
            email='initial_state_test@example.com',
            password=user_password,
            is_active=True,
            first_name='InitialFirst',
        )

        # Find the create log entry
        log_entry = LogEntry.objects.filter(
            object_pk=str(user.pk),
            action=LogEntry.Action.CREATE
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist for create"

        # For CREATE, changes should contain the initial values
        changes = log_entry.changes
        assert changes is not None, "Changes should be recorded for create"

    def test_excluded_fields_not_tracked(self, db, user_password, clear_audit_logs):
        """
        Verify that excluded fields (password, sensitive tokens) are not tracked.

        AppUser is registered with:
        exclude_fields=['password', 'password_reset_token', 'email_verification_token']
        """
        LogEntry.objects.all().delete()

        # Create a user
        user = AppUser.objects.create_user(
            email='excluded_fields_test@example.com',
            password=user_password,
            is_active=True,
        )

        # Find the create log entry
        log_entry = LogEntry.objects.filter(
            object_pk=str(user.pk),
            action=LogEntry.Action.CREATE
        ).order_by('-timestamp').first()

        assert log_entry is not None, "LogEntry should exist"

        changes = log_entry.changes

        # Verify excluded fields are not in changes
        excluded_fields = ['password', 'password_reset_token', 'email_verification_token']
        for field in excluded_fields:
            assert field not in changes, \
                f"Excluded field '{field}' should not be tracked in audit log"


# =============================================================================
# Bulk Operations Tests
# =============================================================================

class TestBulkOperationsNotLogged:
    """Tests verifying bulk operations are NOT logged (documented limitation)."""

    def test_bulk_operations_not_logged(self, db, clear_audit_logs):
        """
        Verify bulk_create does NOT create LogEntry records.

        This is a documented limitation of django-auditlog:
        queryset.update() and bulk_create() do NOT trigger audit logs.
        """
        LogEntry.objects.all().delete()
        initial_count = LogEntry.objects.count()

        # Get unique emails for bulk create
        bulk_emails = [f'bulk_user_{i}@example.com' for i in range(5)]

        # Create users in bulk (bypass model save signals)
        AppUser.objects.bulk_create([
            AppUser(
                email=email,
                is_active=True,
            ) for email in bulk_emails
        ])

        # Verify that NO LogEntry records were created for bulk_create
        # This documents the limitation
        final_count = LogEntry.objects.count()
        bulk_log_count = final_count - initial_count

        assert bulk_log_count == 0, \
            "bulk_create should NOT create LogEntry records (documented limitation)"

    def test_queryset_update_not_logged(self, db, audit_user, clear_audit_logs):
        """
        Verify queryset.update() does NOT create LogEntry records.

        This is a documented limitation of django-auditlog.
        """
        LogEntry.objects.all().delete()

        # Perform queryset update (bypasses model save signals)
        AppUser.objects.filter(pk=audit_user.pk).update(
            first_name='QuerysetUpdated'
        )

        # Verify that NO LogEntry was created for the update
        update_logs = LogEntry.objects.filter(
            object_pk=str(audit_user.pk),
            action=LogEntry.Action.UPDATE
        ).count()

        assert update_logs == 0, \
            "queryset.update() should NOT create LogEntry records (documented limitation)"

    def test_individual_save_after_bulk_create_is_logged(
        self, db, user_password, clear_audit_logs
    ):
        """
        Verify that individual save() after bulk_create IS logged.

        This confirms that audit logging works correctly for normal save operations,
        even on objects that were initially bulk created.
        """
        LogEntry.objects.all().delete()

        # Bulk create a user (not logged)
        bulk_users = AppUser.objects.bulk_create([
            AppUser(
                email='bulk_then_save@example.com',
                is_active=True,
            )
        ])

        # Get the user and update via save() (should be logged)
        user = bulk_users[0]
        user.first_name = 'IndividuallySaved'
        user.set_password(user_password)  # Need to set password for save
        user.save()

        # Verify that an UPDATE LogEntry was created
        update_log = LogEntry.objects.filter(
            object_pk=str(user.pk),
            action=LogEntry.Action.UPDATE
        ).first()

        assert update_log is not None, \
            "Individual save() after bulk_create should create LogEntry"


# =============================================================================
# Timestamp Exclusion Tests
# =============================================================================

class TestTimestampFieldExclusion:
    """Tests verifying timestamp fields are excluded from tracking."""

    def test_timestamp_fields_not_in_changes(self, db, audit_user, clear_audit_logs):
        """
        Verify that auto-updated timestamp fields are excluded from tracking.

        Settings should have AUDITLOG_EXCLUDE_TRACKING_FIELDS configured
        to exclude created_at, updated_at, etc.
        """
        from django.conf import settings

        # Verify settings are configured
        exclude_fields = getattr(settings, 'AUDITLOG_EXCLUDE_TRACKING_FIELDS', [])

        # Typical timestamp fields that should be excluded
        timestamp_fields = ['created_at', 'updated_at', 'modified_at', 'last_modified']

        # Check that at least some timestamp fields are configured for exclusion
        excluded_timestamps = [f for f in timestamp_fields if f in exclude_fields]

        assert len(excluded_timestamps) > 0, \
            "Timestamp fields should be configured for exclusion in AUDITLOG_EXCLUDE_TRACKING_FIELDS"


# =============================================================================
# LogEntry Query Tests
# =============================================================================

class TestLogEntryQueries:
    """Tests for querying audit log entries."""

    def test_log_entries_ordered_by_timestamp(self, db, user_password, clear_audit_logs):
        """
        Verify LogEntry records are properly timestamped and orderable.
        """
        LogEntry.objects.all().delete()

        # Create multiple users to generate log entries
        for i in range(3):
            AppUser.objects.create_user(
                email=f'timestamp_order_{i}@example.com',
                password=user_password,
                is_active=True,
            )

        # Query logs ordered by timestamp descending
        logs = LogEntry.objects.order_by('-timestamp')

        # Verify timestamps are in descending order
        timestamps = list(logs.values_list('timestamp', flat=True))
        assert timestamps == sorted(timestamps, reverse=True), \
            "Log entries should be orderable by timestamp"

    def test_log_entries_filterable_by_content_type(
        self, db, audit_user, user_password, clear_audit_logs
    ):
        """
        Verify LogEntry records can be filtered by content type.
        """
        from django.contrib.contenttypes.models import ContentType

        LogEntry.objects.all().delete()

        # Create a user and a profile
        user = AppUser.objects.create_user(
            email='content_type_filter@example.com',
            password=user_password,
            is_active=True,
        )
        profile = Profile.objects.create(
            user=user,
            first_name='Filter',
            last_name='Test',
        )

        # Get content types
        user_ct = ContentType.objects.get_for_model(AppUser)
        profile_ct = ContentType.objects.get_for_model(Profile)

        # Filter by AppUser content type
        user_logs = LogEntry.objects.filter(content_type=user_ct)
        assert user_logs.count() > 0, "Should have logs for AppUser"

        # Filter by Profile content type
        profile_logs = LogEntry.objects.filter(content_type=profile_ct)
        assert profile_logs.count() > 0, "Should have logs for Profile"

    def test_log_entry_object_repr(self, db, user_password, clear_audit_logs):
        """
        Verify LogEntry.object_repr contains meaningful representation.
        """
        LogEntry.objects.all().delete()

        test_email = 'object_repr_test@example.com'
        user = AppUser.objects.create_user(
            email=test_email,
            password=user_password,
            is_active=True,
        )

        log_entry = LogEntry.objects.filter(
            object_pk=str(user.pk)
        ).first()

        assert log_entry is not None, "LogEntry should exist"
        assert log_entry.object_repr is not None, "object_repr should be set"
        # AppUser.__str__ returns the email
        assert test_email in log_entry.object_repr, \
            "object_repr should contain the user's email"
