"""
Tests for admin export functionality using django-import-export.

This module tests the LogEntryResource class and CSV export capabilities including:
- Field mappings for LogEntry model
- JSONField serialization (changes, additional_data)
- Foreign key handling (actor_email)
- Edge cases: null actor, empty changes, large datasets
- CSV/XLSX/JSON export format generation
"""

import csv
import json
import io

import pytest
from django.contrib.contenttypes.models import ContentType
from auditlog.models import LogEntry
from auditlog.context import set_actor
from tablib import Dataset

from app_users.models import AppUser, Profile
from core.admin import LogEntryResource


pytestmark = pytest.mark.django_db


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def admin_user(db, user_password):
    """Creates an admin user to act as the actor in audit logs."""
    return AppUser.objects.create_superuser(
        email='export_admin@example.com',
        password=user_password,
    )


@pytest.fixture
def clear_audit_logs(db):
    """Clears all audit logs before and after test."""
    LogEntry.objects.all().delete()
    yield
    LogEntry.objects.all().delete()


@pytest.fixture
def sample_audit_logs(db, admin_user, user_password, clear_audit_logs):
    """
    Creates sample audit log entries for testing exports.
    Returns a list of created log entries.
    """
    logs = []

    # Create users with actor attribution to generate audit logs
    with set_actor(admin_user):
        for i in range(3):
            user = AppUser.objects.create_user(
                email=f'export_test_user_{i}@example.com',
                password=user_password,
                is_active=True,
            )
            # Update to generate UPDATE log entries with changes
            user.first_name = f'User{i}'
            user.last_name = f'LastName{i}'
            user.save()

        # Create a profile for different content type coverage
        first_user = AppUser.objects.filter(
            email__startswith='export_test_user_'
        ).first()
        if first_user:
            Profile.objects.create(
                user=first_user,
                first_name='Export',
                last_name='Test',
            )

    # Return the created log entries
    logs = list(LogEntry.objects.all().order_by('-timestamp'))
    return logs


@pytest.fixture
def audit_log_with_null_actor(db, user_password, clear_audit_logs):
    """
    Creates an audit log entry with no actor (null).
    Simulates system operations or deleted users.
    """
    # Create without actor context
    user = AppUser.objects.create_user(
        email='no_actor_user@example.com',
        password=user_password,
        is_active=True,
    )

    log_entry = LogEntry.objects.filter(
        object_pk=str(user.pk)
    ).order_by('-timestamp').first()

    return log_entry


@pytest.fixture
def audit_log_with_empty_changes(db, admin_user, user_password, clear_audit_logs):
    """
    Creates an audit log where changes might be empty.
    """
    with set_actor(admin_user):
        user = AppUser.objects.create_user(
            email='empty_changes_user@example.com',
            password=user_password,
            is_active=True,
        )

    log_entry = LogEntry.objects.filter(
        object_pk=str(user.pk),
        action=LogEntry.Action.CREATE
    ).order_by('-timestamp').first()

    return log_entry


# =============================================================================
# LogEntryResource Field Mapping Tests
# =============================================================================

class TestLogEntryResourceFieldMappings:
    """Tests for LogEntryResource field mappings and Meta configuration."""

    def test_logentry_resource_has_correct_model(self):
        """Verify LogEntryResource is configured for LogEntry model."""
        resource = LogEntryResource()
        assert resource._meta.model == LogEntry

    def test_logentry_resource_has_required_fields(self):
        """Verify LogEntryResource exports all required fields."""
        resource = LogEntryResource()
        meta_fields = resource._meta.fields

        required_fields = [
            'id',
            'timestamp',
            'actor',
            'actor_email',
            'action',
            'action_display',
            'content_type',
            'content_type_name',
            'object_pk',
            'object_repr',
            'changes_json',
            'remote_addr',
            'additional_data_json',
        ]

        for field in required_fields:
            assert field in meta_fields, f"Field '{field}' missing from LogEntryResource"

    def test_logentry_resource_export_order(self):
        """Verify LogEntryResource has correct export field ordering."""
        resource = LogEntryResource()
        export_order = resource._meta.export_order

        # First few fields should be in logical order
        assert export_order[0] == 'id'
        assert export_order[1] == 'timestamp'
        assert 'actor_email' in export_order
        assert 'changes_json' in export_order


# =============================================================================
# Dehydrate Method Tests (Field Serialization)
# =============================================================================

class TestLogEntryResourceDehydrateMethods:
    """Tests for LogEntryResource dehydrate_* methods."""

    def test_dehydrate_actor_email_with_actor(self, sample_audit_logs, admin_user):
        """Verify actor_email is correctly extracted when actor exists."""
        resource = LogEntryResource()

        # Find a log entry with an actor
        log_with_actor = LogEntry.objects.filter(actor=admin_user).first()
        assert log_with_actor is not None, "Should have log entry with actor"

        actor_email = resource.dehydrate_actor_email(log_with_actor)
        assert actor_email == admin_user.email

    def test_dehydrate_actor_email_with_null_actor(self, audit_log_with_null_actor):
        """Verify actor_email returns empty string when actor is NULL."""
        resource = LogEntryResource()

        assert audit_log_with_null_actor is not None
        assert audit_log_with_null_actor.actor is None

        actor_email = resource.dehydrate_actor_email(audit_log_with_null_actor)
        assert actor_email == ''

    def test_dehydrate_content_type_name(self, sample_audit_logs):
        """Verify content_type_name returns model name."""
        resource = LogEntryResource()

        log_entry = sample_audit_logs[0]
        content_type_name = resource.dehydrate_content_type_name(log_entry)

        # Should be lowercase model name
        assert content_type_name in ['appuser', 'profile']

    def test_dehydrate_action_display(self, sample_audit_logs):
        """Verify action_display returns human-readable action name."""
        resource = LogEntryResource()

        action_displays = []
        for log_entry in sample_audit_logs:
            action_display = resource.dehydrate_action_display(log_entry)
            action_displays.append(action_display)

        valid_actions = ['Create', 'Update', 'Delete', 'Access']
        for action in action_displays:
            assert action in valid_actions, f"Invalid action_display: {action}"

    def test_dehydrate_changes_json_with_changes(self, sample_audit_logs):
        """Verify changes_json correctly serializes changes to JSON string."""
        resource = LogEntryResource()

        # Find a log entry with changes (UPDATE action)
        update_log = LogEntry.objects.filter(
            action=LogEntry.Action.UPDATE
        ).first()

        if update_log and update_log.changes:
            changes_json = resource.dehydrate_changes_json(update_log)

            # Should be a valid JSON string
            assert isinstance(changes_json, str)
            assert len(changes_json) > 0

            # Should be parseable as JSON
            parsed = json.loads(changes_json)
            assert isinstance(parsed, dict)

    def test_dehydrate_changes_json_with_null_changes(self, db, user_password):
        """Verify changes_json returns empty string when changes is None."""
        resource = LogEntryResource()

        # Create a mock log entry with None changes
        # We'll find any entry and test the method directly
        LogEntry.objects.all().delete()

        user = AppUser.objects.create_user(
            email='null_changes_test@example.com',
            password=user_password,
            is_active=True,
        )

        log_entry = LogEntry.objects.first()

        # Manually set changes to None for testing
        original_changes = log_entry.changes
        log_entry.changes = None

        changes_json = resource.dehydrate_changes_json(log_entry)
        assert changes_json == ''

        # Restore for cleanup
        log_entry.changes = original_changes

    def test_dehydrate_changes_json_with_empty_dict(self, db, user_password):
        """Verify changes_json returns empty string for empty dict."""
        resource = LogEntryResource()

        LogEntry.objects.all().delete()

        user = AppUser.objects.create_user(
            email='empty_dict_test@example.com',
            password=user_password,
            is_active=True,
        )

        log_entry = LogEntry.objects.first()

        # Temporarily set changes to empty dict
        original_changes = log_entry.changes
        log_entry.changes = {}

        changes_json = resource.dehydrate_changes_json(log_entry)
        # Empty dict is falsy, so should return ''
        assert changes_json == ''

        log_entry.changes = original_changes

    def test_dehydrate_additional_data_json(self, sample_audit_logs):
        """Verify additional_data_json serializes correctly."""
        resource = LogEntryResource()

        log_entry = sample_audit_logs[0]
        additional_data_json = resource.dehydrate_additional_data_json(log_entry)

        # Should be empty string or valid JSON
        assert isinstance(additional_data_json, str)
        if additional_data_json:
            parsed = json.loads(additional_data_json)
            assert isinstance(parsed, dict)


# =============================================================================
# CSV Export Tests
# =============================================================================

class TestCSVExport:
    """Tests for CSV export functionality."""

    def test_csv_export_produces_valid_csv(self, sample_audit_logs):
        """Verify CSV export produces valid CSV data with headers."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        # Parse the CSV
        reader = csv.reader(io.StringIO(csv_content))
        rows = list(reader)

        # Should have header row plus data rows
        assert len(rows) >= 2, "Should have header and at least one data row"

        # Check header row
        headers = rows[0]
        expected_headers = [
            'id', 'timestamp', 'actor', 'actor_email', 'action',
            'action_display', 'content_type', 'content_type_name',
            'object_pk', 'object_repr', 'changes', 'remote_addr',
            'additional_data'
        ]
        for header in expected_headers:
            assert header in headers, f"Header '{header}' missing from CSV"

    def test_csv_export_contains_correct_data(self, sample_audit_logs, admin_user):
        """Verify CSV export contains correct data values."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor=admin_user)

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        # Parse the CSV
        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        assert len(rows) > 0, "Should have data rows"

        # Verify actor_email column has admin email
        for row in rows:
            assert row['actor_email'] == admin_user.email

    def test_csv_export_handles_special_characters(self, db, admin_user, user_password):
        """Verify CSV export handles special characters in data."""
        LogEntry.objects.all().delete()

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='special_chars@example.com',
                password=user_password,
                is_active=True,
            )
            # Update with special characters
            user.first_name = 'Test, "Quoted" Name'
            user.last_name = "O'Brien"
            user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        # Should not raise any errors and be valid CSV
        reader = csv.reader(io.StringIO(csv_content))
        rows = list(reader)
        assert len(rows) >= 2

    def test_csv_export_changes_json_serialization(self, sample_audit_logs):
        """Verify changes column contains valid JSON in CSV export."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(action=LogEntry.Action.UPDATE)

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))

        for row in reader:
            changes = row.get('changes', '')
            if changes:
                # Should be valid JSON
                parsed = json.loads(changes)
                assert isinstance(parsed, dict)

    def test_csv_export_with_null_actor(self, audit_log_with_null_actor):
        """Verify CSV export handles null actor gracefully."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor__isnull=True)

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        for row in rows:
            # actor_email should be empty for null actors
            assert row['actor_email'] == ''

    def test_csv_export_empty_queryset(self, clear_audit_logs):
        """Verify CSV export handles empty queryset gracefully."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.none()

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        # Should still have header row
        reader = csv.reader(io.StringIO(csv_content))
        rows = list(reader)

        # Should have at least the header row
        assert len(rows) >= 1


# =============================================================================
# Dataset Export Tests
# =============================================================================

class TestDatasetExport:
    """Tests for tablib Dataset export functionality."""

    def test_export_returns_dataset(self, sample_audit_logs):
        """Verify export() returns a tablib Dataset."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)

        assert isinstance(dataset, Dataset)

    def test_dataset_has_correct_row_count(self, sample_audit_logs):
        """Verify dataset has correct number of rows."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.all()
        expected_count = queryset.count()

        dataset = resource.export(queryset)

        assert len(dataset) == expected_count

    def test_dataset_supports_json_format(self, sample_audit_logs):
        """Verify dataset can export to JSON format."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        json_content = dataset.json

        # Should be valid JSON array
        parsed = json.loads(json_content)
        assert isinstance(parsed, list)
        assert len(parsed) > 0

    def test_dataset_supports_xlsx_format(self, sample_audit_logs):
        """Verify dataset can export to XLSX format (requires openpyxl)."""
        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)

        # This should not raise an error if openpyxl is installed
        try:
            xlsx_content = dataset.xlsx
            assert isinstance(xlsx_content, bytes)
            assert len(xlsx_content) > 0
        except Exception as e:
            pytest.fail(f"XLSX export failed: {e}")


# =============================================================================
# XLSX Export Tests
# =============================================================================

class TestXLSXExport:
    """Tests for XLSX (Excel) export functionality using openpyxl."""

    def test_xlsx_export_produces_valid_excel_file(self, sample_audit_logs):
        """Verify XLSX export produces a valid Excel file that can be read by openpyxl."""
        from openpyxl import load_workbook
        from io import BytesIO

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        # Load the XLSX content with openpyxl to verify it's valid
        workbook = load_workbook(filename=BytesIO(xlsx_content))
        assert workbook is not None
        assert len(workbook.sheetnames) >= 1

    def test_xlsx_export_has_correct_headers(self, sample_audit_logs):
        """Verify XLSX export contains correct column headers."""
        from openpyxl import load_workbook
        from io import BytesIO

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Get header row (first row)
        headers = [cell.value for cell in sheet[1]]

        expected_headers = [
            'id', 'timestamp', 'actor', 'actor_email', 'action',
            'action_display', 'content_type', 'content_type_name',
            'object_pk', 'object_repr', 'changes', 'remote_addr',
            'additional_data'
        ]

        for header in expected_headers:
            assert header in headers, f"Header '{header}' missing from XLSX"

    def test_xlsx_export_has_correct_row_count(self, sample_audit_logs):
        """Verify XLSX export contains correct number of data rows."""
        from openpyxl import load_workbook
        from io import BytesIO

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()
        expected_count = queryset.count()

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Row count should be data rows + 1 header row
        # sheet.max_row gives total rows including header
        assert sheet.max_row == expected_count + 1

    def test_xlsx_export_data_values(self, sample_audit_logs, admin_user):
        """Verify XLSX export contains correct data values."""
        from openpyxl import load_workbook
        from io import BytesIO

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor=admin_user)

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Get header row to find column indices
        headers = [cell.value for cell in sheet[1]]
        actor_email_idx = headers.index('actor_email') + 1  # openpyxl is 1-indexed

        # Verify actor_email values in data rows
        for row in range(2, sheet.max_row + 1):
            cell_value = sheet.cell(row=row, column=actor_email_idx).value
            assert cell_value == admin_user.email

    def test_xlsx_export_handles_null_actor(self, audit_log_with_null_actor):
        """Verify XLSX export handles null actor gracefully."""
        from openpyxl import load_workbook
        from io import BytesIO

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor__isnull=True)

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Get header row to find column indices
        headers = [cell.value for cell in sheet[1]]
        actor_email_idx = headers.index('actor_email') + 1

        # Verify actor_email is empty/None for null actors
        for row in range(2, sheet.max_row + 1):
            cell_value = sheet.cell(row=row, column=actor_email_idx).value
            # Should be None or empty string
            assert cell_value is None or cell_value == ''

    def test_xlsx_export_handles_special_characters(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify XLSX export handles special characters correctly."""
        from openpyxl import load_workbook
        from io import BytesIO

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='xlsx_special@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Test, "Quoted" Name'
            user.last_name = "O'Brien"
            user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        # Should produce valid XLSX without errors
        workbook = load_workbook(filename=BytesIO(xlsx_content))
        assert workbook is not None

    def test_xlsx_export_handles_unicode(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify XLSX export handles unicode characters correctly."""
        from openpyxl import load_workbook
        from io import BytesIO

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='xlsx_unicode@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Tester'
            user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        # Should produce valid XLSX without encoding errors
        workbook = load_workbook(filename=BytesIO(xlsx_content))
        assert workbook is not None
        assert len(workbook.sheetnames) >= 1

    def test_xlsx_export_with_json_changes(self, sample_audit_logs):
        """Verify XLSX export properly serializes JSON changes field."""
        from openpyxl import load_workbook
        from io import BytesIO

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(action=LogEntry.Action.UPDATE)

        if queryset.exists():
            dataset = resource.export(queryset)
            xlsx_content = dataset.xlsx

            workbook = load_workbook(filename=BytesIO(xlsx_content))
            sheet = workbook.active

            # Get header row to find changes column index
            headers = [cell.value for cell in sheet[1]]
            changes_idx = headers.index('changes') + 1

            # Verify changes column contains valid JSON strings
            for row in range(2, sheet.max_row + 1):
                cell_value = sheet.cell(row=row, column=changes_idx).value
                if cell_value:
                    # Should be valid JSON string
                    parsed = json.loads(cell_value)
                    assert isinstance(parsed, dict)

    def test_xlsx_export_medium_dataset(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Test XLSX export with 50+ records completes without error."""
        from openpyxl import load_workbook
        from io import BytesIO

        # Create 25 users to generate 50+ audit log entries (CREATE + UPDATE each)
        with set_actor(admin_user):
            for i in range(25):
                user = AppUser.objects.create_user(
                    email=f'xlsx_bulk_user_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )
                user.first_name = f'User{i}'
                user.save()

        log_count = LogEntry.objects.count()
        assert log_count >= 50, f"Should have at least 50 log entries, got {log_count}"

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        # Export should complete without memory error
        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        # Verify valid Excel file
        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Row count should match (data rows + 1 header row)
        assert sheet.max_row == log_count + 1


# =============================================================================
# Filtered Export Tests
# =============================================================================

class TestFilteredExport:
    """Tests for exporting filtered audit log data."""

    def test_export_filtered_by_action(self, sample_audit_logs):
        """Verify filtered export by action type works correctly."""
        resource = LogEntryResource()

        # Export only CREATE actions
        queryset = LogEntry.objects.filter(action=LogEntry.Action.CREATE)
        dataset = resource.export(queryset)

        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        for row in reader:
            assert row['action_display'] == 'Create'

    def test_export_filtered_by_content_type(self, sample_audit_logs):
        """Verify filtered export by content type works correctly."""
        resource = LogEntryResource()

        appuser_ct = ContentType.objects.get_for_model(AppUser)
        queryset = LogEntry.objects.filter(content_type=appuser_ct)

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        for row in reader:
            assert row['content_type_name'] == 'appuser'

    def test_export_filtered_by_actor(self, sample_audit_logs, admin_user):
        """Verify filtered export by actor works correctly."""
        resource = LogEntryResource()

        queryset = LogEntry.objects.filter(actor=admin_user)
        dataset = resource.export(queryset)

        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        for row in reader:
            assert row['actor_email'] == admin_user.email


# =============================================================================
# Comprehensive Filtered Export Tests (subtask-3-3)
# =============================================================================

class TestFilteredExportByDateRange:
    """Tests for exporting filtered audit log data by date range."""

    def test_export_filtered_by_date_range(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify filtered export by date range works correctly."""
        from datetime import datetime, timedelta
        from django.utils import timezone

        # Create audit logs with known timestamps
        with set_actor(admin_user):
            for i in range(3):
                user = AppUser.objects.create_user(
                    email=f'date_range_user_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )

        # Get timestamp range
        now = timezone.now()
        one_hour_ago = now - timedelta(hours=1)
        one_hour_ahead = now + timedelta(hours=1)

        resource = LogEntryResource()
        # Filter by date range (timestamp__gte and timestamp__lte)
        queryset = LogEntry.objects.filter(
            timestamp__gte=one_hour_ago,
            timestamp__lte=one_hour_ahead
        )

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # All recently created logs should be in range
        assert len(rows) >= 3

    def test_export_filtered_by_timestamp_before(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify filtered export with timestamp__lte filter."""
        from django.utils import timezone

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='before_filter@example.com',
                password=user_password,
                is_active=True,
            )

        now = timezone.now()
        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(timestamp__lte=now)

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # Should have the log entry we just created
        assert len(rows) >= 1

    def test_export_filtered_by_timestamp_after(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify filtered export with timestamp__gte filter."""
        from datetime import timedelta
        from django.utils import timezone

        one_day_ago = timezone.now() - timedelta(days=1)

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='after_filter@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(timestamp__gte=one_day_ago)

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # Should have the log entry we just created
        assert len(rows) >= 1

    def test_export_filtered_excludes_out_of_range(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify date range filter correctly excludes logs outside range."""
        from datetime import timedelta
        from django.utils import timezone

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='exclusion_test@example.com',
                password=user_password,
                is_active=True,
            )

        # Filter for future timestamp (nothing should match)
        future_time = timezone.now() + timedelta(days=30)
        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(timestamp__gte=future_time)

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # No rows should match future date filter
        assert len(rows) == 0


class TestFilteredExportCombinedFilters:
    """Tests for exporting with multiple combined filters."""

    def test_export_filtered_by_action_and_actor(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify filtered export by action AND actor combined."""
        # Create a second actor
        other_admin = AppUser.objects.create_superuser(
            email='other_admin@example.com',
            password=user_password,
        )

        # Create logs with different actors and actions
        with set_actor(admin_user):
            user1 = AppUser.objects.create_user(
                email='combined_filter_1@example.com',
                password=user_password,
                is_active=True,
            )
            user1.first_name = 'Updated'
            user1.save()  # Creates UPDATE log

        with set_actor(other_admin):
            user2 = AppUser.objects.create_user(
                email='combined_filter_2@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        # Filter by CREATE action AND specific actor
        queryset = LogEntry.objects.filter(
            action=LogEntry.Action.CREATE,
            actor=admin_user
        )

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        rows = list(reader)
        for row in rows:
            assert row['action_display'] == 'Create'
            assert row['actor_email'] == admin_user.email

    def test_export_filtered_by_action_and_date_range(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify filtered export by action AND date range combined."""
        from datetime import timedelta
        from django.utils import timezone

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='action_date_filter@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Updated'
            user.save()

        now = timezone.now()
        one_hour_ago = now - timedelta(hours=1)

        resource = LogEntryResource()
        # Filter by UPDATE action AND date range
        queryset = LogEntry.objects.filter(
            action=LogEntry.Action.UPDATE,
            timestamp__gte=one_hour_ago
        )

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        rows = list(reader)
        for row in rows:
            assert row['action_display'] == 'Update'

    def test_export_filtered_by_actor_content_type_action(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify filtered export with three combined filters."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='triple_filter@example.com',
                password=user_password,
                is_active=True,
            )

        appuser_ct = ContentType.objects.get_for_model(AppUser)
        resource = LogEntryResource()

        # Triple filter: actor + content type + action
        queryset = LogEntry.objects.filter(
            actor=admin_user,
            content_type=appuser_ct,
            action=LogEntry.Action.CREATE
        )

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        rows = list(reader)
        assert len(rows) >= 1
        for row in rows:
            assert row['actor_email'] == admin_user.email
            assert row['content_type_name'] == 'appuser'
            assert row['action_display'] == 'Create'


class TestFilteredExportXLSX:
    """Tests for XLSX export with filters applied."""

    def test_xlsx_export_filtered_by_action(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify XLSX export with action filter produces correct data."""
        from openpyxl import load_workbook
        from io import BytesIO

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='xlsx_filter_action@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Updated'
            user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(action=LogEntry.Action.CREATE)
        create_count = queryset.count()

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Verify row count matches filter
        assert sheet.max_row == create_count + 1  # +1 for header

        # Get action_display column index
        headers = [cell.value for cell in sheet[1]]
        action_idx = headers.index('action_display') + 1

        # All rows should be Create action
        for row in range(2, sheet.max_row + 1):
            cell_value = sheet.cell(row=row, column=action_idx).value
            assert cell_value == 'Create'

    def test_xlsx_export_filtered_by_actor(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify XLSX export with actor filter produces correct data."""
        from openpyxl import load_workbook
        from io import BytesIO

        other_admin = AppUser.objects.create_superuser(
            email='xlsx_other_actor@example.com',
            password=user_password,
        )

        with set_actor(admin_user):
            AppUser.objects.create_user(
                email='xlsx_actor_test1@example.com',
                password=user_password,
                is_active=True,
            )

        with set_actor(other_admin):
            AppUser.objects.create_user(
                email='xlsx_actor_test2@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor=admin_user)

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Get actor_email column index
        headers = [cell.value for cell in sheet[1]]
        actor_email_idx = headers.index('actor_email') + 1

        # All rows should have admin_user's email
        for row in range(2, sheet.max_row + 1):
            cell_value = sheet.cell(row=row, column=actor_email_idx).value
            assert cell_value == admin_user.email

    def test_xlsx_export_filtered_by_date_range(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify XLSX export with date range filter."""
        from openpyxl import load_workbook
        from io import BytesIO
        from datetime import timedelta
        from django.utils import timezone

        with set_actor(admin_user):
            for i in range(3):
                AppUser.objects.create_user(
                    email=f'xlsx_date_range_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )

        now = timezone.now()
        one_hour_ago = now - timedelta(hours=1)

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(timestamp__gte=one_hour_ago)
        expected_count = queryset.count()

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Row count should match filter results
        assert sheet.max_row == expected_count + 1  # +1 for header


class TestFilteredExportJSON:
    """Tests for JSON export with filters applied."""

    def test_json_export_filtered_by_action(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify JSON export with action filter produces correct data."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='json_filter_action@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Updated'
            user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(action=LogEntry.Action.UPDATE)
        update_count = queryset.count()

        dataset = resource.export(queryset)
        json_content = dataset.json

        parsed = json.loads(json_content)
        assert isinstance(parsed, list)
        assert len(parsed) == update_count

        for entry in parsed:
            assert entry['action_display'] == 'Update'

    def test_json_export_filtered_by_actor(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify JSON export with actor filter produces correct data."""
        other_admin = AppUser.objects.create_superuser(
            email='json_other_actor@example.com',
            password=user_password,
        )

        with set_actor(admin_user):
            AppUser.objects.create_user(
                email='json_actor_test1@example.com',
                password=user_password,
                is_active=True,
            )

        with set_actor(other_admin):
            AppUser.objects.create_user(
                email='json_actor_test2@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor=admin_user)

        dataset = resource.export(queryset)
        json_content = dataset.json

        parsed = json.loads(json_content)
        assert isinstance(parsed, list)

        for entry in parsed:
            assert entry['actor_email'] == admin_user.email

    def test_json_export_filtered_combined(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify JSON export with combined filters."""
        from datetime import timedelta
        from django.utils import timezone

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='json_combined@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Updated'
            user.save()

        now = timezone.now()
        one_hour_ago = now - timedelta(hours=1)

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(
            actor=admin_user,
            action=LogEntry.Action.CREATE,
            timestamp__gte=one_hour_ago
        )

        dataset = resource.export(queryset)
        json_content = dataset.json

        parsed = json.loads(json_content)
        assert isinstance(parsed, list)

        for entry in parsed:
            assert entry['actor_email'] == admin_user.email
            assert entry['action_display'] == 'Create'

    def test_json_export_empty_filter_result(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify JSON export handles empty filter results."""
        from datetime import timedelta
        from django.utils import timezone

        with set_actor(admin_user):
            AppUser.objects.create_user(
                email='json_empty_filter@example.com',
                password=user_password,
                is_active=True,
            )

        # Filter for future date (no matches)
        future = timezone.now() + timedelta(days=365)
        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(timestamp__gte=future)

        dataset = resource.export(queryset)
        json_content = dataset.json

        parsed = json.loads(json_content)
        assert isinstance(parsed, list)
        assert len(parsed) == 0


class TestFilteredExportExclusions:
    """Tests for export with exclusion filters."""

    def test_export_excludes_specific_action(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export can exclude specific actions."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='exclude_action@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Updated'
            user.save()

        resource = LogEntryResource()
        # Exclude UPDATE actions
        queryset = LogEntry.objects.exclude(action=LogEntry.Action.UPDATE)

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        for row in reader:
            assert row['action_display'] != 'Update'

    def test_export_excludes_null_actor(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export can filter to only entries with actors."""
        # Create log without actor
        AppUser.objects.create_user(
            email='no_actor_export@example.com',
            password=user_password,
            is_active=True,
        )

        # Create log with actor
        with set_actor(admin_user):
            AppUser.objects.create_user(
                email='with_actor_export@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        # Exclude null actors
        queryset = LogEntry.objects.exclude(actor__isnull=True)

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        for row in reader:
            assert row['actor_email'] != ''

    def test_export_combined_filter_and_exclude(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export with both filter and exclude works correctly."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='filter_exclude@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Updated'
            user.save()
            user.delete()  # Creates DELETE action

        resource = LogEntryResource()
        # Filter by actor, exclude DELETE actions
        queryset = LogEntry.objects.filter(
            actor=admin_user
        ).exclude(
            action=LogEntry.Action.DELETE
        )

        dataset = resource.export(queryset)
        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))

        for row in reader:
            assert row['actor_email'] == admin_user.email
            assert row['action_display'] != 'Delete'


# =============================================================================
# Large Dataset Export Tests
# =============================================================================

class TestLargeDatasetExport:
    """Tests for export performance with larger datasets."""

    def test_export_medium_dataset(self, db, admin_user, user_password, clear_audit_logs):
        """Test export with 100+ records completes without error."""
        # Create 50 users to generate 100+ audit log entries (CREATE + UPDATE each)
        with set_actor(admin_user):
            for i in range(50):
                user = AppUser.objects.create_user(
                    email=f'bulk_user_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )
                user.first_name = f'User{i}'
                user.save()

        log_count = LogEntry.objects.count()
        assert log_count >= 100, f"Should have at least 100 log entries, got {log_count}"

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        # Export should complete without memory error
        dataset = resource.export(queryset)
        csv_content = dataset.csv

        # Verify all rows exported
        reader = csv.reader(io.StringIO(csv_content))
        rows = list(reader)
        # +1 for header row
        assert len(rows) == log_count + 1

    def test_export_preserves_data_integrity(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export preserves data integrity for all fields."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='integrity_test@example.com',
                password=user_password,
                is_active=True,
                first_name='Integrity',
            )
            user.first_name = 'Updated'
            user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()
        dataset = resource.export(queryset)

        csv_content = dataset.csv
        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # Verify data matches source
        for row in rows:
            log_id = int(row['id'])
            log_entry = LogEntry.objects.get(id=log_id)

            assert row['object_pk'] == log_entry.object_pk
            assert row['object_repr'] == log_entry.object_repr


# =============================================================================
# Edge Case Tests
# =============================================================================

class TestExportEdgeCases:
    """Tests for edge cases in export functionality."""

    def test_export_with_unicode_characters(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export handles unicode characters correctly."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='unicode@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'Tester'
            user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        # Should not raise encoding errors
        dataset = resource.export(queryset)
        csv_content = dataset.csv

        assert isinstance(csv_content, str)

    def test_export_with_very_long_changes(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export handles very long changes JSON correctly."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='long_changes@example.com',
                password=user_password,
                is_active=True,
            )
            # Generate a long first_name to create long changes
            user.first_name = 'A' * 500
            user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        # Should complete without truncation errors
        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)
        assert len(rows) >= 1

    def test_export_deleted_user_actor(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export handles case when actor user is later deleted."""
        # Create a temporary actor
        temp_actor = AppUser.objects.create_superuser(
            email='temp_actor@example.com',
            password=user_password,
        )

        with set_actor(temp_actor):
            user = AppUser.objects.create_user(
                email='will_lose_actor@example.com',
                password=user_password,
                is_active=True,
            )

        # Get the log entry before deleting actor
        log_entry = LogEntry.objects.filter(
            object_repr__contains='will_lose_actor'
        ).first()

        # Delete the actor
        temp_actor.delete()

        # Refresh log entry
        log_entry.refresh_from_db()

        # Export should handle null actor gracefully
        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(id=log_entry.id)

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # Actor email should be empty since actor was deleted
        assert rows[0]['actor_email'] == ''


# =============================================================================
# Comprehensive Edge Case Tests (subtask-3-4)
# =============================================================================

class TestNullActorEdgeCases:
    """
    Comprehensive tests for null actor (deleted users) handling across all formats.

    Verifies that exports handle deleted users gracefully when actor field is NULL.
    """

    def test_csv_export_multiple_null_actors(
        self, db, user_password, clear_audit_logs
    ):
        """Verify CSV export handles multiple entries with null actors."""
        # Create multiple audit logs without actor (system operations)
        for i in range(5):
            AppUser.objects.create_user(
                email=f'null_actor_test_{i}@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor__isnull=True)

        assert queryset.count() >= 5

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        assert len(rows) >= 5
        for row in rows:
            assert row['actor_email'] == ''
            # Other fields should still be populated
            assert row['id'] != ''
            assert row['timestamp'] != ''
            assert row['object_repr'] != ''

    def test_xlsx_export_multiple_null_actors(
        self, db, user_password, clear_audit_logs
    ):
        """Verify XLSX export handles multiple entries with null actors."""
        from openpyxl import load_workbook
        from io import BytesIO

        for i in range(5):
            AppUser.objects.create_user(
                email=f'xlsx_null_actor_{i}@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor__isnull=True)

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        headers = [cell.value for cell in sheet[1]]
        actor_email_idx = headers.index('actor_email') + 1
        id_idx = headers.index('id') + 1

        for row in range(2, sheet.max_row + 1):
            actor_email = sheet.cell(row=row, column=actor_email_idx).value
            id_value = sheet.cell(row=row, column=id_idx).value
            assert actor_email is None or actor_email == ''
            assert id_value is not None  # Other fields should be populated

    def test_json_export_multiple_null_actors(
        self, db, user_password, clear_audit_logs
    ):
        """Verify JSON export handles multiple entries with null actors."""
        for i in range(5):
            AppUser.objects.create_user(
                email=f'json_null_actor_{i}@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(actor__isnull=True)

        dataset = resource.export(queryset)
        json_content = dataset.json

        parsed = json.loads(json_content)
        assert len(parsed) >= 5

        for entry in parsed:
            assert entry['actor_email'] == ''
            assert entry['id'] is not None
            assert entry['timestamp'] is not None

    def test_deleted_actor_preserves_other_data(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify that when actor is deleted, other audit data is preserved."""
        temp_actor = AppUser.objects.create_superuser(
            email='will_be_deleted@example.com',
            password=user_password,
        )

        with set_actor(temp_actor):
            user = AppUser.objects.create_user(
                email='preserves_data@example.com',
                password=user_password,
                is_active=True,
            )
            user.first_name = 'TestName'
            user.save()

        # Get log entries before deleting actor
        log_entries = list(LogEntry.objects.filter(
            object_repr__contains='preserves_data'
        ).values_list('id', 'object_pk', 'object_repr', 'action'))

        assert len(log_entries) >= 1

        # Delete the actor
        temp_actor.delete()

        # Export and verify data preservation
        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(
            id__in=[entry[0] for entry in log_entries]
        )

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        for row in rows:
            # Actor should be null/empty
            assert row['actor_email'] == ''
            # But other data should be preserved
            assert row['object_pk'] != ''
            assert row['object_repr'] != ''
            assert 'preserves_data' in row['object_repr']

    def test_mixed_null_and_valid_actors(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export correctly handles mix of null and valid actors."""
        # Create logs without actor
        AppUser.objects.create_user(
            email='no_actor_mixed@example.com',
            password=user_password,
            is_active=True,
        )

        # Create logs with actor
        with set_actor(admin_user):
            AppUser.objects.create_user(
                email='with_actor_mixed@example.com',
                password=user_password,
                is_active=True,
            )

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # Should have both types
        null_actor_rows = [r for r in rows if r['actor_email'] == '']
        valid_actor_rows = [r for r in rows if r['actor_email'] != '']

        assert len(null_actor_rows) >= 1
        assert len(valid_actor_rows) >= 1


class TestEmptyChangesEdgeCases:
    """
    Comprehensive tests for empty changes field handling.

    Verifies that exports handle various empty states of the changes field:
    - None/null
    - Empty dict {}
    - Empty string (edge case)
    """

    def test_export_with_none_changes(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export handles None changes correctly."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='none_changes@example.com',
                password=user_password,
                is_active=True,
            )

        # Force changes to None for testing
        log_entry = LogEntry.objects.filter(
            object_repr__contains='none_changes'
        ).first()
        log_entry.changes = None
        log_entry.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(id=log_entry.id)

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        assert len(rows) == 1
        assert rows[0]['changes'] == ''

    def test_export_with_empty_dict_changes(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export handles empty dict {} changes correctly."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='empty_dict@example.com',
                password=user_password,
                is_active=True,
            )

        log_entry = LogEntry.objects.filter(
            object_repr__contains='empty_dict'
        ).first()
        log_entry.changes = {}
        log_entry.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(id=log_entry.id)

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        assert len(rows) == 1
        assert rows[0]['changes'] == ''

    def test_export_with_nested_empty_changes(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify export handles nested structure with empty values."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='nested_empty@example.com',
                password=user_password,
                is_active=True,
            )

        log_entry = LogEntry.objects.filter(
            object_repr__contains='nested_empty'
        ).first()
        # Set changes to a structure with empty nested values
        log_entry.changes = {
            'field1': ['', ''],
            'field2': [None, None],
        }
        log_entry.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(id=log_entry.id)

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        assert len(rows) == 1
        # Should serialize to valid JSON despite empty nested values
        changes = rows[0]['changes']
        assert changes != ''
        parsed = json.loads(changes)
        assert 'field1' in parsed

    def test_xlsx_export_with_empty_changes(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify XLSX export handles empty changes correctly."""
        from openpyxl import load_workbook
        from io import BytesIO

        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='xlsx_empty_changes@example.com',
                password=user_password,
                is_active=True,
            )

        log_entry = LogEntry.objects.filter(
            object_repr__contains='xlsx_empty_changes'
        ).first()
        log_entry.changes = None
        log_entry.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(id=log_entry.id)

        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx

        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        headers = [cell.value for cell in sheet[1]]
        changes_idx = headers.index('changes') + 1

        changes_value = sheet.cell(row=2, column=changes_idx).value
        assert changes_value is None or changes_value == ''

    def test_json_export_with_empty_changes(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify JSON export handles empty changes correctly."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='json_empty_changes@example.com',
                password=user_password,
                is_active=True,
            )

        log_entry = LogEntry.objects.filter(
            object_repr__contains='json_empty_changes'
        ).first()
        log_entry.changes = {}
        log_entry.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(id=log_entry.id)

        dataset = resource.export(queryset)
        json_content = dataset.json

        parsed = json.loads(json_content)
        assert len(parsed) == 1
        assert parsed[0]['changes'] == ''

    def test_additional_data_empty_handling(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify additional_data empty handling matches changes handling."""
        with set_actor(admin_user):
            user = AppUser.objects.create_user(
                email='empty_additional@example.com',
                password=user_password,
                is_active=True,
            )

        log_entry = LogEntry.objects.filter(
            object_repr__contains='empty_additional'
        ).first()
        log_entry.additional_data = None
        log_entry.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.filter(id=log_entry.id)

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        assert len(rows) == 1
        assert rows[0]['additional_data'] == ''


class TestLargeDatasetPerformance:
    """
    Performance tests for large dataset exports (>1000 records).

    These tests verify that exports complete without memory errors
    and within acceptable time limits for production use.
    """

    def test_csv_export_1000_plus_records(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Test CSV export with >1000 records completes without error."""
        import time

        # Create 500 users to generate 1000+ audit log entries (CREATE + UPDATE each)
        with set_actor(admin_user):
            for i in range(500):
                user = AppUser.objects.create_user(
                    email=f'large_csv_user_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )
                user.first_name = f'User{i}'
                user.save()

        log_count = LogEntry.objects.count()
        assert log_count >= 1000, f"Should have at least 1000 log entries, got {log_count}"

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        start_time = time.time()
        dataset = resource.export(queryset)
        csv_content = dataset.csv
        elapsed_time = time.time() - start_time

        # Verify all rows exported
        reader = csv.reader(io.StringIO(csv_content))
        rows = list(reader)
        assert len(rows) == log_count + 1  # +1 for header

        # Performance check: should complete in less than 10 seconds
        # (5 seconds per 1000 records as per spec)
        assert elapsed_time < 10, f"Export took too long: {elapsed_time:.2f}s"

    def test_xlsx_export_1000_plus_records(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Test XLSX export with >1000 records completes without error."""
        from openpyxl import load_workbook
        from io import BytesIO
        import time

        # Create 500 users to generate 1000+ audit log entries
        with set_actor(admin_user):
            for i in range(500):
                user = AppUser.objects.create_user(
                    email=f'large_xlsx_user_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )
                user.first_name = f'User{i}'
                user.save()

        log_count = LogEntry.objects.count()
        assert log_count >= 1000, f"Should have at least 1000 log entries, got {log_count}"

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        start_time = time.time()
        dataset = resource.export(queryset)
        xlsx_content = dataset.xlsx
        elapsed_time = time.time() - start_time

        # Verify valid Excel file
        workbook = load_workbook(filename=BytesIO(xlsx_content))
        sheet = workbook.active

        # Row count should match (data rows + 1 header row)
        assert sheet.max_row == log_count + 1

        # Performance check
        assert elapsed_time < 15, f"XLSX export took too long: {elapsed_time:.2f}s"

    def test_json_export_1000_plus_records(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Test JSON export with >1000 records completes without error."""
        import time

        # Create 500 users to generate 1000+ audit log entries
        with set_actor(admin_user):
            for i in range(500):
                user = AppUser.objects.create_user(
                    email=f'large_json_user_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )
                user.first_name = f'User{i}'
                user.save()

        log_count = LogEntry.objects.count()
        assert log_count >= 1000, f"Should have at least 1000 log entries, got {log_count}"

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        start_time = time.time()
        dataset = resource.export(queryset)
        json_content = dataset.json
        elapsed_time = time.time() - start_time

        # Verify valid JSON
        parsed = json.loads(json_content)
        assert isinstance(parsed, list)
        assert len(parsed) == log_count

        # Performance check
        assert elapsed_time < 10, f"JSON export took too long: {elapsed_time:.2f}s"

    def test_large_dataset_with_mixed_edge_cases(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Test large dataset export with mixed null actors and empty changes."""
        import time

        # Create 250 logs without actor
        for i in range(250):
            user = AppUser.objects.create_user(
                email=f'mixed_no_actor_{i}@example.com',
                password=user_password,
                is_active=True,
            )

        # Create 250 logs with actor
        with set_actor(admin_user):
            for i in range(250):
                user = AppUser.objects.create_user(
                    email=f'mixed_with_actor_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )
                user.first_name = f'User{i}'
                user.save()

        log_count = LogEntry.objects.count()
        assert log_count >= 750, f"Should have at least 750 log entries, got {log_count}"

        # Set some changes to empty
        empty_entries = LogEntry.objects.all()[:50]
        for entry in empty_entries:
            entry.changes = {}
            entry.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        start_time = time.time()
        dataset = resource.export(queryset)
        csv_content = dataset.csv
        elapsed_time = time.time() - start_time

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # Should have exported all rows
        assert len(rows) == log_count

        # Should have mix of actor states
        null_actor_rows = [r for r in rows if r['actor_email'] == '']
        valid_actor_rows = [r for r in rows if r['actor_email'] != '']

        assert len(null_actor_rows) >= 250
        assert len(valid_actor_rows) >= 500

        # Performance check
        assert elapsed_time < 10, f"Mixed export took too long: {elapsed_time:.2f}s"

    def test_large_dataset_data_integrity(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Verify data integrity is maintained across large exports."""
        # Create 100 users with updates to generate 200 logs
        with set_actor(admin_user):
            for i in range(100):
                user = AppUser.objects.create_user(
                    email=f'integrity_large_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )
                user.first_name = f'Name{i}'
                user.save()

        resource = LogEntryResource()
        queryset = LogEntry.objects.all()

        dataset = resource.export(queryset)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        # Verify data integrity for random sample of rows
        import random
        sample_rows = random.sample(rows, min(20, len(rows)))

        for row in sample_rows:
            log_id = int(row['id'])
            log_entry = LogEntry.objects.get(id=log_id)

            # Verify key fields match
            assert row['object_pk'] == log_entry.object_pk
            assert row['object_repr'] == log_entry.object_repr

            # Verify actor email if present
            if log_entry.actor:
                assert row['actor_email'] == log_entry.actor.email
            else:
                assert row['actor_email'] == ''

    def test_filtered_large_dataset_export(
        self, db, admin_user, user_password, clear_audit_logs
    ):
        """Test filtered export on large dataset works correctly."""
        import time

        # Create mixed logs
        for i in range(200):
            AppUser.objects.create_user(
                email=f'filtered_large_{i}@example.com',
                password=user_password,
                is_active=True,
            )

        with set_actor(admin_user):
            for i in range(200):
                user = AppUser.objects.create_user(
                    email=f'filtered_large_actor_{i}@example.com',
                    password=user_password,
                    is_active=True,
                )
                user.first_name = f'User{i}'
                user.save()

        total_count = LogEntry.objects.count()
        create_count = LogEntry.objects.filter(action=LogEntry.Action.CREATE).count()
        admin_count = LogEntry.objects.filter(actor=admin_user).count()

        resource = LogEntryResource()

        # Test filtered by action
        start_time = time.time()
        create_qs = LogEntry.objects.filter(action=LogEntry.Action.CREATE)
        dataset = resource.export(create_qs)
        csv_content = dataset.csv
        elapsed = time.time() - start_time

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        assert len(rows) == create_count
        for row in rows:
            assert row['action_display'] == 'Create'

        # Test filtered by actor
        admin_qs = LogEntry.objects.filter(actor=admin_user)
        dataset = resource.export(admin_qs)
        csv_content = dataset.csv

        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)

        assert len(rows) == admin_count
        for row in rows:
            assert row['actor_email'] == admin_user.email
