from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
import uuid

from auditlog.registry import auditlog


class TimeStampedModel(models.Model):
    """
    An abstract base model that provides self-updating
    created and modified timestamps.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(
        _('Created'),
        auto_now_add=True,
        help_text=_('When this record was created'),
        db_index=True
    )
    updated_at = models.DateTimeField(
        _('Updated'),
        auto_now=True,
        help_text=_('When this record was last modified'),
        db_index=True
    )

    class Meta:
        abstract = True
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at'], name='created_at_idx'),
            models.Index(fields=['updated_at'], name='updated_at_idx'),
        ]


class AuditedModel(TimeStampedModel):
    """
    An abstract base model that extends TimeStampedModel to include
    created_by and updated_by fields for user tracking.
    """
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_('Created by'),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(class)s_created',
        help_text=_('The user who created this record')
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_('Updated by'),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(class)s_updated',
        help_text=_('The user who last modified this record')
    )

    class Meta:
        abstract = True
        ordering = ['-created_at']
        indexes = [
            *TimeStampedModel.Meta.indexes,
            models.Index(fields=['created_by'], name='created_by_idx'),
            models.Index(fields=['updated_by'], name='updated_by_idx'),
        ]

    def save(self, *args, **kwargs):
        """
        Override save method to handle user tracking from request.

        Usage:
            model.save(request=request)  # Will automatically set created_by/updated_by
        """
        request = kwargs.pop('request', None)
        if request and request.user and request.user.is_authenticated:
            if not self.pk:  # New instance
                self.created_by = request.user
            self.updated_by = request.user
        super().save(*args, **kwargs)


class FriendlyIdMixin(models.Model):
    """
    Mixin to add a friendly_id field that is automatically generated.
    The friendly_id is a human-readable identifier that can be used
    instead of the UUID in user interfaces.
    """
    friendly_id = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        help_text='Human-readable identifier'
    )

    class Meta:
        abstract = True

    def generate_friendly_id(self):
        """
        Generate a friendly ID. Override this method to implement
        custom friendly ID generation logic.
        """
        raise NotImplementedError(
            "Subclasses must implement generate_friendly_id()"
        )

    def save(self, *args, **kwargs):
        if not self.friendly_id:
            self.friendly_id = self.generate_friendly_id()
        super().save(*args, **kwargs)


class OrganizationScopedMixin(models.Model):
    """
    Mixin for models that are always organization-specific.
    All records must belong to an organization (tenant).
    """
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='%(class)s_set',
        help_text=_('Organization this record belongs to')
    )

    class Meta:
        abstract = True
        indexes = [
            models.Index(fields=['organization']),
        ]


class GlobalWithOrganizationMixin(models.Model):
    """
    Mixin for models that can be global or organization-specific.
    When organization is None, the record is global and available to all organizations.
    When organization is set, it's specific to that organization.
    """
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='custom_%(class)s_set',
        help_text=_(
            'Organization this record is specific to (None for global records)')
    )

    class Meta:
        abstract = True
        indexes = [
            models.Index(fields=['organization']),
        ]

    def is_global(self):
        """Check if this is a global record (not organization-specific)."""
        return self.organization is None

    def is_available_to_organization(self, organization):
        """Check if this record is available to the given organization."""
        return self.organization is None or self.organization == organization
