from rest_framework import serializers
from auditlog.models import LogEntry


class LogEntrySerializer(serializers.ModelSerializer):
    """Base serializer for audit log entries."""
    content_type_name = serializers.CharField(
        source='content_type.model', read_only=True
    )
    actor_email = serializers.EmailField(
        source='actor.email', read_only=True, allow_null=True
    )
    action_display = serializers.SerializerMethodField()

    class Meta:
        model = LogEntry
        fields = [
            'id',
            'content_type',
            'content_type_name',
            'object_pk',
            'object_repr',
            'action',
            'action_display',
            'changes',
            'timestamp',
            'actor',
            'actor_email',
            'remote_addr',
            'additional_data',
        ]
        read_only_fields = fields

    def get_action_display(self, obj):
        """Get human-readable action name."""
        action_map = {
            LogEntry.Action.CREATE: 'Create',
            LogEntry.Action.UPDATE: 'Update',
            LogEntry.Action.DELETE: 'Delete',
            LogEntry.Action.ACCESS: 'Access',
        }
        return action_map.get(obj.action, 'Unknown')


class LogEntryListSerializer(LogEntrySerializer):
    """Serializer for listing audit log entries with minimal data."""

    class Meta(LogEntrySerializer.Meta):
        fields = [
            'id',
            'content_type',
            'content_type_name',
            'object_pk',
            'object_repr',
            'action',
            'action_display',
            'timestamp',
            'actor',
            'actor_email',
        ]
        read_only_fields = fields


class LogEntryDetailSerializer(LogEntrySerializer):
    """Serializer for detailed audit log entry with full change data."""
    changes_dict = serializers.SerializerMethodField()

    class Meta(LogEntrySerializer.Meta):
        fields = LogEntrySerializer.Meta.fields + ['changes_dict']
        read_only_fields = fields

    def get_changes_dict(self, obj):
        """Get changes as a structured dictionary."""
        if obj.changes:
            try:
                return obj.changes_dict
            except Exception:
                return {}
        return {}
