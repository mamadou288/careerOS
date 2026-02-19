from django.contrib import admin
from .models import Organization


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_active',
                    'language', 'created_at', 'updated_at')
    list_filter = ('is_active', 'language', 'created_at')
    search_fields = ('name', 'code')
    readonly_fields = ('id', 'created_at', 'updated_at')
    ordering = ('name',)
    actions = ['activate_organizations', 'deactivate_organizations', 'set_language_english', 'set_language_french']

    fieldsets = (
        ('Organization Details', {
            'fields': ('name', 'code', 'is_active', 'language')
        }),
        ('Audit', {
            'fields': ('id', 'created_at', 'updated_at')
        }),
    )

    @admin.action(description='Activate selected organizations')
    def activate_organizations(self, request, queryset):
        count = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, f'{count} organization(s) activated successfully.')

    @admin.action(description='Deactivate selected organizations')
    def deactivate_organizations(self, request, queryset):
        count = queryset.filter(is_active=True).update(is_active=False)
        self.message_user(request, f'{count} organization(s) deactivated successfully.')

    @admin.action(description='Set language to English')
    def set_language_english(self, request, queryset):
        count = queryset.exclude(language='EN').update(language='EN')
        self.message_user(request, f'{count} organization(s) updated to English.')

    @admin.action(description='Set language to French')
    def set_language_french(self, request, queryset):
        count = queryset.exclude(language='FR').update(language='FR')
        self.message_user(request, f'{count} organization(s) updated to French.')
