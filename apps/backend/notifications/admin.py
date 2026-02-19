from django.contrib import admin
from django.utils import timezone
from notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin interface for Notification model."""

    list_display = [
        'id',
        'title',
        'recipient',
        'organization',
        'notification_type',
        'is_read',
        'created_at',
    ]

    list_filter = [
        'notification_type',
        'is_read',
        'created_at',
        'organization',
    ]

    search_fields = [
        'title',
        'message',
        'recipient__email',
    ]

    readonly_fields = [
        'id',
        'created_at',
        'updated_at',
        'created_by',
        'updated_by',
        'read_at',
    ]

    raw_id_fields = [
        'recipient',
        'organization',
        'created_by',
        'updated_by',
    ]

    list_select_related = ('recipient', 'organization')

    actions = ['mark_as_read', 'mark_as_unread']

    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'organization', 'recipient', 'title', 'message', 'notification_type')
        }),
        ('Status', {
            'fields': ('is_read', 'read_at')
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )

    @admin.action(description='Mark selected notifications as read')
    def mark_as_read(self, request, queryset):
        count = queryset.filter(is_read=False).update(
            is_read=True,
            read_at=timezone.now()
        )
        self.message_user(request, f'{count} notification(s) marked as read.')

    @admin.action(description='Mark selected notifications as unread')
    def mark_as_unread(self, request, queryset):
        count = queryset.filter(is_read=True).update(
            is_read=False,
            read_at=None
        )
        self.message_user(request, f'{count} notification(s) marked as unread.')
