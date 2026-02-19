from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import EmailTemplate, EmailLog


@admin.register(EmailTemplate)
class EmailTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'template_type', 'is_active', 'created_at', 'updated_at')
    list_filter = ('template_type', 'is_active')
    search_fields = ('name', 'description', 'subject')
    readonly_fields = ('created_at', 'updated_at', 'created_by', 'updated_by')
    list_select_related = ('created_by', 'updated_by')
    actions = ['activate_templates', 'deactivate_templates', 'duplicate_templates']
    fieldsets = (
        (None, {
            'fields': ('name', 'template_type', 'description', 'is_active')
        }),
        ('Content', {
            'fields': ('subject', 'html_content', 'text_content', 'default_context')
        }),
        ('Audit', {
            'fields': ('created_at', 'created_by', 'updated_at', 'updated_by'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:  # Creating new object
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)

    @admin.action(description='Activate selected templates')
    def activate_templates(self, request, queryset):
        count = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, f'{count} template(s) activated successfully.')

    @admin.action(description='Deactivate selected templates')
    def deactivate_templates(self, request, queryset):
        count = queryset.filter(is_active=True).update(is_active=False)
        self.message_user(request, f'{count} template(s) deactivated successfully.')

    @admin.action(description='Duplicate selected templates')
    def duplicate_templates(self, request, queryset):
        count = 0
        for template in queryset:
            template.pk = None
            template.name = f"{template.name} (Copy)"
            template.created_by = request.user
            template.updated_by = request.user
            template.save()
            count += 1
        self.message_user(request, f'{count} template(s) duplicated successfully.')


@admin.register(EmailLog)
class EmailLogAdmin(admin.ModelAdmin):
    list_display = ('recipient_email', 'subject', 'status', 'sent_at', 'template_link')
    list_filter = ('status', 'sent_at', 'template')
    search_fields = ('recipient_email', 'recipient_name', 'subject', 'template__name')
    readonly_fields = (
        'template', 'recipient_email', 'recipient_name', 'subject',
        'html_content', 'text_content', 'context_data', 'status',
        'sent_at', 'error_message', 'tracking_id',
        'created_at', 'updated_at', 'created_by', 'updated_by'
    )
    list_select_related = ('template', 'created_by', 'updated_by')
    actions = ['delete_old_logs', 'delete_failed_logs']
    date_hierarchy = 'sent_at'
    fieldsets = (
        (None, {
            'fields': ('template', 'recipient_email', 'recipient_name', 'subject')
        }),
        ('Content', {
            'fields': ('html_content', 'text_content', 'context_data')
        }),
        ('Status', {
            'fields': ('status', 'sent_at', 'error_message')
        }),
        ('Tracking', {
            'fields': ('tracking_id',)
        }),
        ('Audit', {
            'fields': ('created_at', 'created_by', 'updated_at', 'updated_by'),
            'classes': ('collapse',)
        }),
    )

    def template_link(self, obj):
        if obj.template:
            return format_html(
                '<a href="{}">{}</a>',
                f'/admin/mails/emailtemplate/{obj.template.id}/change/',
                obj.template.name
            )
        return '-'
    template_link.short_description = 'Template'

    def has_add_permission(self, request):
        return False  # Email logs should only be created through the application

    def has_change_permission(self, request, obj=None):
        return False  # Email logs should not be editable

    @admin.action(description='Delete selected old logs (30+ days)')
    def delete_old_logs(self, request, queryset):
        thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
        old_logs = queryset.filter(created_at__lt=thirty_days_ago)
        count = old_logs.count()
        old_logs.delete()
        self.message_user(request, f'{count} old log(s) deleted successfully.')

    @admin.action(description='Delete selected failed logs')
    def delete_failed_logs(self, request, queryset):
        failed_logs = queryset.filter(status='FAILED')
        count = failed_logs.count()
        failed_logs.delete()
        self.message_user(request, f'{count} failed log(s) deleted successfully.')
