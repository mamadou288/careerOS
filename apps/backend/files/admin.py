from django.contrib import admin
from files.models import FileAttachment


@admin.register(FileAttachment)
class FileAttachmentAdmin(admin.ModelAdmin):
    """Admin interface for FileAttachment model."""

    list_display = [
        'id',
        'name',
        'organization',
        'content_type',
        'is_active',
        'created_at',
        'created_by',
    ]

    list_filter = [
        'is_active',
        'content_type',
        'organization',
        'created_at',
    ]

    search_fields = [
        'name',
        'organization__name',
        'organization__code',
        'created_by__email',
    ]

    readonly_fields = [
        'id',
        'created_at',
        'updated_at',
        'created_by',
        'updated_by',
    ]

    raw_id_fields = [
        'organization',
        'content_type',
        'created_by',
        'updated_by',
    ]

    list_select_related = [
        'organization',
        'content_type',
        'created_by',
    ]

    actions = ['activate_files', 'deactivate_files']

    fieldsets = (
        ('File Information', {
            'fields': ('id', 'name', 'file_path', 'is_active')
        }),
        ('Attached To', {
            'fields': ('organization', 'content_type', 'object_id'),
        }),
        ('Audit Information', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )

    @admin.action(description='Activate selected file attachments')
    def activate_files(self, request, queryset):
        count = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, f'{count} file attachment(s) activated successfully.')

    @admin.action(description='Deactivate selected file attachments')
    def deactivate_files(self, request, queryset):
        count = queryset.filter(is_active=True).update(is_active=False)
        self.message_user(request, f'{count} file attachment(s) deactivated successfully.')
