from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.core.cache import cache
from core.models import AuditedModel, FriendlyIdMixin


class UserRoleAssignment(AuditedModel, FriendlyIdMixin):
    """
    Associates users with roles in organizations.

    This replaces the simple UserRole model with organization-aware assignments.
    Supports time-bound assignments via start_date and end_date.
    """
    user = models.ForeignKey(
        'app_users.AppUser',
        on_delete=models.CASCADE,
        related_name='role_assignments'
    )
    role = models.ForeignKey(
        'app_users.Role',
        on_delete=models.CASCADE,
        related_name='user_assignments'
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='user_role_assignments'
    )

    is_active = models.BooleanField(
        default=True, help_text='Whether the assignment is active')
    start_date = models.DateTimeField(
        default=timezone.now,
        help_text='When the role assignment starts'
    )
    end_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the role assignment ends (null for indefinite)'
    )
    assigned_by = models.ForeignKey(
        'app_users.AppUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_roles'
    )

    class Meta:
        verbose_name = 'User Role Assignment'
        verbose_name_plural = 'User Role Assignments'
        unique_together = [('user', 'role', 'organization')]
        indexes = [
            models.Index(fields=['user', 'organization', 'is_active']),
            models.Index(fields=['role', 'organization', 'is_active']),
            models.Index(fields=['user', 'is_active']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.role.name} ({self.organization.name})"

    def clean(self):
        super().clean()
        # Validate dates
        if self.end_date and self.end_date <= self.start_date:
            raise ValidationError("End date must be after start date")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

        # Clear permission cache for the user
        cache.delete(f'user_roles_{self.user_id}')
        cache.delete(
            f'organization_access:{self.user_id}:{self.organization_id}')

    def is_expired(self):
        """Check if the role assignment has expired."""
        if self.end_date:
            return timezone.now() >= self.end_date
        return False

    def is_current(self):
        """Check if the role assignment is currently active."""
        return (
            self.is_active and
            self.start_date <= timezone.now() and
            not self.is_expired()
        )

    def generate_friendly_id(self):
        """Generate a friendly ID for the assignment."""
        # Format: ORG-USER-ROLE-XXXX
        org_code = self.organization.code[:
                                          3] if self.organization.code else 'ORG'
        user_id = str(self.user.id)[:8]
        role_code = self.role.code[:3] if self.role.code else 'ROL'
        return f"{org_code}-{user_id}-{role_code}"
