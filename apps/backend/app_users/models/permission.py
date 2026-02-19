from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.conf import settings
from core.models import TimeStampedModel


class ResourcePermission(TimeStampedModel):
    """
    Defines permissions for specific resource types.

    Permission types:
    - view: Read-only access
    - create: Can create new instances
    - edit: Can modify existing instances
    - delete: Can delete instances
    - manage: Full control (implies all other permissions)
    """
    PERMISSION_TYPES = [
        ('view', 'View'),
        ('create', 'Create'),
        ('edit', 'Edit'),
        ('delete', 'Delete'),
        ('manage', 'Manage'),  # Full control
    ]

    name = models.CharField(
        max_length=100, help_text='Human-readable permission name')
    codename = models.CharField(
        max_length=100,
        unique=True,
        help_text='Unique code name for the permission (e.g., view_patients)'
    )
    permission_type = models.CharField(
        max_length=20,
        choices=PERMISSION_TYPES,
        help_text='Type of permission'
    )

    # Generic foreign key to resource type
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        help_text='The model this permission applies to'
    )
    resource_id = models.UUIDField(
        null=True,
        blank=True,
        help_text='Specific resource instance (null for general permissions)'
    )
    resource = GenericForeignKey('content_type', 'resource_id')

    class Meta:
        verbose_name = 'Resource Permission'
        verbose_name_plural = 'Resource Permissions'
        unique_together = [('codename',)]
        indexes = [
            models.Index(fields=['codename']),
            models.Index(fields=['permission_type']),
            models.Index(fields=['content_type']),
        ]

    def __str__(self):
        return f"{self.name} ({self.codename})"


class RolePermission(TimeStampedModel):
    """
    Associates permissions with roles in an organization context.

    This allows roles to have different permissions in different organizations.
    """
    role = models.ForeignKey(
        'app_users.Role',
        on_delete=models.CASCADE,
        related_name='role_permissions'
    )
    permission = models.ForeignKey(
        ResourcePermission,
        on_delete=models.CASCADE,
        related_name='role_permissions'
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='role_permissions'
    )

    # Grant tracking
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='granted_permissions'
    )
    granted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    # Revocation tracking
    is_active = models.BooleanField(default=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='revoked_permissions'
    )
    revocation_reason = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Role Permission'
        verbose_name_plural = 'Role Permissions'
        unique_together = [('role', 'permission', 'organization')]
        indexes = [
            models.Index(fields=['role', 'organization', 'is_active']),
            models.Index(fields=['permission', 'organization']),
        ]

    def __str__(self):
        return f"{self.role.name} - {self.permission.name} ({self.organization.name})"

    def is_expired(self):
        """Check if the permission has expired."""
        from django.utils import timezone
        if self.expires_at:
            return timezone.now() >= self.expires_at
        return False

    def is_valid(self):
        """Check if the permission is currently valid."""
        return self.is_active and not self.is_expired()
