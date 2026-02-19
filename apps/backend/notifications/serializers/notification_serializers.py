from rest_framework import serializers
from notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model."""

    class Meta:
        model = Notification
        fields = [
            'id',
            'organization',
            'recipient',
            'title',
            'message',
            'notification_type',
            'is_read',
            'read_at',
            'metadata',
            'created_at',
            'updated_at',
            'created_by',
            'updated_by',
        ]
        read_only_fields = [
            'id',
            'organization',
            'created_at',
            'updated_at',
            'created_by',
            'updated_by',
            'read_at',
        ]


class NotificationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating notifications."""

    class Meta:
        model = Notification
        fields = [
            'recipient',
            'title',
            'message',
            'notification_type',
            'metadata',
        ]

    def validate(self, attrs):
        """Validate notification data."""
        # Get organization from context
        organization = self.context.get('organization')
        if not organization:
            raise serializers.ValidationError(
                "Organization context is required to create notifications."
            )

        # Validate recipient belongs to organization
        recipient = attrs.get('recipient')
        if recipient:
            from app_users.models.role_assignment import UserRoleAssignment
            from django.utils import timezone

            has_access = UserRoleAssignment.objects.filter(
                user=recipient,
                organization=organization,
                is_active=True,
                start_date__lte=timezone.now()
            ).exclude(
                end_date__isnull=False,
                end_date__lte=timezone.now()
            ).exists()

            if not has_access:
                raise serializers.ValidationError(
                    "Recipient must have access to the organization."
                )

        return attrs

    def create(self, validated_data):
        """Create notification with organization context."""
        organization = self.context.get('organization')
        request = self.context.get('request')

        notification = Notification.objects.create(
            organization=organization,
            **validated_data
        )

        # Save with request context for audit fields
        if request:
            notification.save(request=request)

        return notification


class NotificationUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating notifications (mainly read status)."""

    class Meta:
        model = Notification
        fields = [
            'is_read',
        ]

    def update(self, instance, validated_data):
        """Update notification, handling read status."""
        from django.utils import timezone

        is_read = validated_data.get('is_read', instance.is_read)

        if is_read and not instance.is_read:
            # Marking as read
            instance.is_read = True
            instance.read_at = timezone.now()
        elif not is_read and instance.is_read:
            # Marking as unread
            instance.is_read = False
            instance.read_at = None

        instance.save(update_fields=['is_read', 'read_at'])
        return instance
