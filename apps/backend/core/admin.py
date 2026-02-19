import json

from django.contrib import admin
from unfold.admin import ModelAdmin
from auditlog.models import LogEntry
from auditlog.admin import LogEntryAdmin as BaseLogEntryAdmin
from import_export import resources, fields
from import_export.admin import ExportMixin
from import_export.formats import base_formats


class LogEntryResource(resources.ModelResource):
    """
    Resource class for exporting LogEntry audit log records.

    Provides field mappings for export with proper handling of:
    - Foreign key fields (actor -> actor_email)
    - JSONField serialization (changes -> JSON string)
    - Null value handling for deleted actors and empty changes
    """

    # Foreign key field: extract email from related actor user
    actor_email = fields.Field(
        column_name='actor_email',
        attribute='actor__email'
    )

    # Content type name for human-readable model identification
    content_type_name = fields.Field(
        column_name='content_type_name'
    )

    # Action display for human-readable action name
    action_display = fields.Field(
        column_name='action_display'
    )

    # Changes field with custom JSON serialization
    changes_json = fields.Field(
        column_name='changes'
    )

    # Additional data field with custom JSON serialization
    additional_data_json = fields.Field(
        column_name='additional_data'
    )

    class Meta:
        model = LogEntry
        fields = (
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
        )
        export_order = (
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
        )

    def dehydrate_content_type_name(self, logentry):
        """Get the model name from the content type."""
        if logentry.content_type:
            return logentry.content_type.model
        return ''

    def dehydrate_action_display(self, logentry):
        """Get human-readable action name."""
        action_map = {
            LogEntry.Action.CREATE: 'Create',
            LogEntry.Action.UPDATE: 'Update',
            LogEntry.Action.DELETE: 'Delete',
            LogEntry.Action.ACCESS: 'Access',
        }
        return action_map.get(logentry.action, 'Unknown')

    def dehydrate_changes_json(self, logentry):
        """
        Convert JSONField changes to string for CSV/Excel export compatibility.

        Handles edge cases:
        - None/null changes: returns empty string
        - Empty dict: returns empty string
        - Valid JSON: returns serialized JSON string
        """
        if logentry.changes:
            try:
                return json.dumps(logentry.changes)
            except (TypeError, ValueError):
                return ''
        return ''

    def dehydrate_additional_data_json(self, logentry):
        """
        Convert JSONField additional_data to string for export compatibility.

        Handles edge cases:
        - None/null: returns empty string
        - Empty dict: returns empty string
        - Valid JSON: returns serialized JSON string
        """
        if logentry.additional_data:
            try:
                return json.dumps(logentry.additional_data)
            except (TypeError, ValueError):
                return ''
        return ''

    def dehydrate_actor_email(self, logentry):
        """
        Get actor email with null handling for deleted users.

        When a user is deleted, the actor field may be NULL.
        Returns empty string instead of raising an error.
        """
        if logentry.actor:
            return logentry.actor.email
        return ''


# Unregister the default LogEntryAdmin if it was auto-registered
try:
    admin.site.unregister(LogEntry)
except admin.sites.NotRegistered:
    pass


@admin.register(LogEntry)
class CustomLogEntryAdmin(ExportMixin, BaseLogEntryAdmin, ModelAdmin):
    """
    Custom LogEntry admin that combines django-auditlog's LogEntryAdmin
    with django-unfold's ModelAdmin for consistent styling and export capabilities.

    This provides access to audit logs through Django admin with:
    - unfold theme styling
    - Search and filtering capabilities from LogEntryAdmin
    - Proper display of audit trail information
    - Export functionality (CSV, XLSX, JSON) via django-import-export

    Export Features:
    - CSV: Best for large datasets, universal compatibility
    - XLSX: Best for analysis in Excel with formatting
    - JSON: Best for programmatic consumption and integration
    """

    # Link to the LogEntryResource for field mapping and serialization
    resource_class = LogEntryResource

    # Export formats: CSV, XLSX, JSON
    # Note: XLSX requires openpyxl, JSON requires tablib
    formats = [
        base_formats.CSV,
        base_formats.XLSX,
        base_formats.JSON,
    ]
