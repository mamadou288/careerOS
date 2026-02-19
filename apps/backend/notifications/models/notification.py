from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models import AuditedModel, OrganizationScopedMixin
from .choices import NOTIFICATION_TYPE_CHOICES


class Notification(AuditedModel, OrganizationScopedMixin):
    """
    Model for in-app notifications.
    Notifications are organization-scoped and belong to specific users.
    """
    # Recipient
    recipient = models.ForeignKey(
        'app_users.AppUser',
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text=_('User who will receive this notification')
    )

    # Notification content
    title = models.CharField(
        max_length=255,
        help_text=_('Notification title')
    )
    message = models.TextField(
        help_text=_('Notification message content')
    )
    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPE_CHOICES,
        default='info',
        help_text=_('Type of notification')
    )

    # Status
    is_read = models.BooleanField(
        default=False,
        db_index=True,
        help_text=_('Whether the notification has been read')
    )
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the notification was read')
    )

    # Metadata
    metadata = models.JSONField(
        null=True,
        blank=True,
        help_text=_('Additional metadata for the notification')
    )

    class Meta:
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read', '-created_at']),
            models.Index(fields=['organization', 'recipient', 'is_read']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.recipient.email}"

    def mark_as_read(self):
        """Mark the notification as read."""
        from django.utils import timezone
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])

    def mark_as_unread(self):
        """Mark the notification as unread."""
        if self.is_read:
            self.is_read = False
            self.read_at = None
            self.save(update_fields=['is_read', 'read_at'])
