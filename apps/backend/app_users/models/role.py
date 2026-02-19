from django.db import models
import uuid
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.core.cache import cache

from core.models import TimeStampedModel


class Role(TimeStampedModel):
    """
    Role model for defining roles in the system.
    Roles are collections of permissions.
    Supports role hierarchy via parent_role.
    """
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        help_text='Unique code identifier for the role (e.g., ADMIN, MANAGER)'
    )
    description = models.TextField(blank=True, null=True)
    parent_role = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='child_roles',
        help_text='Parent role for role hierarchy (child roles inherit parent permissions)'
    )
    is_active = models.BooleanField(default=True)
    is_system_role = models.BooleanField(
        default=False, help_text="System roles cannot be modified or deleted")

    class Meta:
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'
        ordering = ['name']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['parent_role']),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        # Prevent modification of system roles
        if self.pk and self.is_system_role:
            try:
                original = Role.objects.get(pk=self.pk)
                if original.name != self.name:
                    raise ValidationError("System roles cannot be renamed")
                if original.code != self.code:
                    raise ValidationError(
                        "System roles cannot have their code changed")
            except Role.DoesNotExist:
                # This is a new role being created, so no need to check for renaming
                pass

        # Prevent circular dependencies in role hierarchy
        if self.parent_role:
            if self.parent_role == self:
                raise ValidationError("A role cannot be its own parent")
            # Check for circular references up the chain
            current = self.parent_role
            visited = {self.id}
            while current:
                if current.id in visited:
                    raise ValidationError(
                        "Circular dependency detected in role hierarchy")
                visited.add(current.id)
                current = current.parent_role

        super().clean()

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

        # Clear cache when role is updated
        from app_users.models.role_assignment import UserRoleAssignment
        cache.delete_many(
            [f'user_roles_{assignment.user_id}' for assignment in self.user_assignments.all()])
