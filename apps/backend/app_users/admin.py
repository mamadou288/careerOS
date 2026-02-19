from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.utils import timezone
from app_users.models import AppUser, Profile, Invitation, Role, UserRoleAssignment
from app_users.models.permission import ResourcePermission, RolePermission
from app_users.models.mobile_device import MobileDevice


class AppUserCreationForm(UserCreationForm):
    """
    A form for creating new users in the admin interface with proper password encryption.
    """
    class Meta:
        model = AppUser
        fields = ('email',)


class AppUserChangeForm(UserChangeForm):
    """
    A form for updating users in the admin interface with proper password handling.
    """
    class Meta:
        model = AppUser
        fields = ('email', 'password', 'is_active', 'is_staff', 'is_superuser')


@admin.register(AppUser)
class AppUserAdmin(UserAdmin):
    form = AppUserChangeForm
    add_form = AppUserCreationForm
    list_display = ('email', 'is_active', 'email_verified',
                    'is_staff', 'is_superuser', 'last_active')
    list_filter = ('is_active', 'email_verified', 'is_staff', 'is_superuser')
    search_fields = ('email',)
    readonly_fields = ('id', 'created_at', 'updated_at', 'last_active')
    list_select_related = ('deactivated_by',)
    actions = ['activate_users', 'deactivate_users', 'force_password_reset', 'unlock_accounts']

    fieldsets = (
        ('Account Information', {
            'fields': ('email', 'password', 'is_active', 'email_verified')
        }),
        ('Permissions', {
            'fields': ('is_staff', 'is_superuser')
        }),
        ('Security', {
            'fields': ('failed_login_attempts', 'account_locked_until', 'force_password_change')
        }),
        ('Audit', {
            'fields': ('id', 'created_at', 'updated_at', 'last_active', 'deactivated_at', 'deactivated_by')
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'is_active', 'is_staff', 'is_superuser', 'email_verified'),
        }),
    )

    ordering = ('email',)

    @admin.action(description='Activate selected users')
    def activate_users(self, request, queryset):
        count = 0
        for user in queryset:
            if not user.is_active:
                user.reactivate()
                count += 1
        self.message_user(request, f'{count} user(s) activated successfully.')

    @admin.action(description='Deactivate selected users')
    def deactivate_users(self, request, queryset):
        count = queryset.exclude(id=request.user.id).filter(is_active=True).count()
        for user in queryset.exclude(id=request.user.id):
            if user.is_active:
                user.deactivate(deactivated_by=request.user)
        self.message_user(request, f'{count} user(s) deactivated successfully.')

    @admin.action(description='Force password reset for selected users')
    def force_password_reset(self, request, queryset):
        count = queryset.update(force_password_change=True)
        self.message_user(request, f'{count} user(s) will be required to change password on next login.')

    @admin.action(description='Unlock selected accounts')
    def unlock_accounts(self, request, queryset):
        count = 0
        for user in queryset:
            if user.is_account_locked():
                user.reset_failed_login_attempts()
                count += 1
        self.message_user(request, f'{count} account(s) unlocked successfully.')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('get_email', 'first_name', 'last_name', 'title')
    search_fields = ('user__email', 'first_name', 'last_name')
    readonly_fields = ('id', 'created_at', 'updated_at')
    list_select_related = ('user',)

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'
    get_email.admin_order_field = 'user__email'


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ('email', 'organization', 'role', 'status',
                    'created_at', 'expires_at', 'created_by')
    list_filter = ('status', 'organization', 'role', 'created_at')
    search_fields = ('email', 'organization__name',
                     'organization__code', 'role__name')
    readonly_fields = ('id', 'token', 'created_at',
                       'updated_at', 'accepted_at', 'created_by', 'updated_by')
    raw_id_fields = ('organization', 'role', 'created_by', 'updated_by')
    list_select_related = ('organization', 'role', 'created_by')
    actions = ['expire_invitations', 'revoke_invitations']

    @admin.action(description='Expire selected invitations')
    def expire_invitations(self, request, queryset):
        count = queryset.filter(status='pending').update(
            status='expired',
            expires_at=timezone.now()
        )
        self.message_user(request, f'{count} invitation(s) expired successfully.')

    @admin.action(description='Revoke selected invitations')
    def revoke_invitations(self, request, queryset):
        count = 0
        for invitation in queryset.filter(status='pending'):
            invitation.revoke(revoked_by=request.user)
            count += 1
        self.message_user(request, f'{count} invitation(s) revoked successfully.')


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_active',
                    'is_system_role', 'parent_role')
    list_filter = ('is_active', 'is_system_role')
    search_fields = ('name', 'code', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')
    list_select_related = ('parent_role',)
    actions = ['activate_roles', 'deactivate_roles']

    @admin.action(description='Activate selected roles')
    def activate_roles(self, request, queryset):
        count = queryset.filter(is_system_role=False, is_active=False).update(is_active=True)
        self.message_user(request, f'{count} role(s) activated successfully.')

    @admin.action(description='Deactivate selected roles')
    def deactivate_roles(self, request, queryset):
        count = queryset.filter(is_system_role=False, is_active=True).update(is_active=False)
        self.message_user(request, f'{count} role(s) deactivated successfully.')


@admin.register(ResourcePermission)
class ResourcePermissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'codename', 'permission_type', 'content_type')
    list_filter = ('permission_type', 'content_type')
    search_fields = ('name', 'codename')
    readonly_fields = ('id', 'created_at', 'updated_at')
    list_select_related = ('content_type',)


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ('role', 'permission', 'organization',
                    'is_active', 'granted_at', 'expires_at')
    list_filter = ('is_active', 'organization', 'role',
                   'permission__permission_type')
    search_fields = ('role__name', 'permission__name', 'organization__name')
    readonly_fields = ('id', 'granted_at', 'granted_by')
    raw_id_fields = ('role', 'permission', 'organization',
                     'granted_by', 'revoked_by')
    list_select_related = ('role', 'permission', 'organization', 'granted_by')
    actions = ['activate_permissions', 'revoke_permissions']

    @admin.action(description='Activate selected permissions')
    def activate_permissions(self, request, queryset):
        count = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, f'{count} permission(s) activated successfully.')

    @admin.action(description='Revoke selected permissions')
    def revoke_permissions(self, request, queryset):
        count = queryset.filter(is_active=True).update(
            is_active=False,
            revoked_by=request.user,
            expires_at=timezone.now()
        )
        self.message_user(request, f'{count} permission(s) revoked successfully.')


@admin.register(UserRoleAssignment)
class UserRoleAssignmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'organization', 'role', 'is_active',
                    'start_date', 'end_date', 'assigned_by')
    list_filter = ('is_active', 'organization', 'role', 'start_date')
    search_fields = ('user__email', 'organization__name', 'role__name')
    readonly_fields = ('id', 'friendly_id', 'created_at',
                       'updated_at', 'created_by', 'updated_by')
    raw_id_fields = ('user', 'organization', 'role',
                     'assigned_by', 'created_by', 'updated_by')
    list_select_related = ('user', 'organization', 'role', 'assigned_by')
    actions = ['activate_assignments', 'deactivate_assignments']

    @admin.action(description='Activate selected role assignments')
    def activate_assignments(self, request, queryset):
        count = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, f'{count} role assignment(s) activated successfully.')

    @admin.action(description='Deactivate selected role assignments')
    def deactivate_assignments(self, request, queryset):
        count = queryset.filter(is_active=True).update(
            is_active=False,
            end_date=timezone.now()
        )
        self.message_user(request, f'{count} role assignment(s) deactivated successfully.')


@admin.register(MobileDevice)
class MobileDeviceAdmin(admin.ModelAdmin):
    """
    Admin interface for managing mobile device registrations.
    Used to verify push notification registration during testing.
    """
    list_display = (
        'get_user_email',
        'platform',
        'device_name',
        'is_active',
        'app_version',
        'last_used',
        'created_at',
    )
    list_filter = ('platform', 'is_active', 'created_at')
    search_fields = ('user__email', 'device_name', 'device_token')
    readonly_fields = ('id', 'created_at', 'updated_at', 'device_token_display')
    list_select_related = ('user',)
    ordering = ('-created_at',)
    actions = ['activate_devices', 'deactivate_devices', 'send_test_notification']

    fieldsets = (
        ('Device Information', {
            'fields': ('user', 'platform', 'device_name', 'app_version', 'is_active')
        }),
        ('Token Information', {
            'fields': ('device_token_display',),
            'description': 'Device token is used for push notifications. Full token shown for verification purposes.'
        }),
        ('Activity', {
            'fields': ('last_used',)
        }),
        ('Audit', {
            'fields': ('id', 'created_at', 'updated_at')
        }),
    )

    def get_user_email(self, obj):
        return obj.user.email
    get_user_email.short_description = 'User Email'
    get_user_email.admin_order_field = 'user__email'

    def device_token_display(self, obj):
        """Display full device token for verification purposes."""
        if obj.device_token:
            return obj.device_token
        return '-'
    device_token_display.short_description = 'Device Token (Full)'

    @admin.action(description='Activate selected devices')
    def activate_devices(self, request, queryset):
        count = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, f'{count} device(s) activated successfully.')

    @admin.action(description='Deactivate selected devices')
    def deactivate_devices(self, request, queryset):
        count = queryset.filter(is_active=True).update(is_active=False)
        self.message_user(request, f'{count} device(s) deactivated successfully.')

    @admin.action(description='Send test notification to selected devices')
    def send_test_notification(self, request, queryset):
        """Send a test push notification to selected devices."""
        from app_users.utils.push_notifications import send_push_notification

        success_count = 0
        error_count = 0

        for device in queryset.filter(is_active=True):
            try:
                result = send_push_notification(
                    device_token=device.device_token,
                    title='Test Notification',
                    body='This is a test push notification from Django Admin.',
                    data={'type': 'test', 'source': 'admin'}
                )
                if result:
                    success_count += 1
                else:
                    error_count += 1
            except Exception as e:
                error_count += 1

        if success_count > 0:
            self.message_user(request, f'Successfully sent {success_count} test notification(s).')
        if error_count > 0:
            self.message_user(
                request,
                f'Failed to send {error_count} notification(s). Check Firebase configuration.',
                level='warning'
            )
