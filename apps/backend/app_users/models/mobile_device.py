import uuid
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError

from core.models import TimeStampedModel


class MobileDevice(TimeStampedModel):
    """
    Model to track mobile device tokens for push notifications.
    Stores FCM (Android) and APNs (iOS) device tokens per user.
    Supports multiple devices per user.
    """

    class Platform(models.TextChoices):
        IOS = 'ios', 'iOS'
        ANDROID = 'android', 'Android'

    user = models.ForeignKey(
        'app_users.AppUser',
        on_delete=models.CASCADE,
        related_name='mobile_devices',
        help_text='User who owns this device'
    )
    device_token = models.CharField(
        max_length=255,
        unique=True,
        help_text='FCM or APNs device token for push notifications'
    )
    platform = models.CharField(
        max_length=10,
        choices=Platform.choices,
        help_text='Device platform (iOS or Android)'
    )
    is_active = models.BooleanField(
        default=True,
        help_text='Whether this device should receive push notifications'
    )
    device_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Optional device name for identification (e.g., "iPhone 15 Pro")'
    )
    app_version = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text='App version on this device'
    )
    last_used = models.DateTimeField(
        blank=True,
        null=True,
        help_text='Last time this device was used to access the app'
    )

    class Meta:
        verbose_name = 'Mobile Device'
        verbose_name_plural = 'Mobile Devices'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['platform']),
            models.Index(fields=['device_token']),
        ]

    def __str__(self):
        device_info = self.device_name or self.platform
        return f"{self.user.email} - {device_info}"

    def clean(self):
        """Validate device token format and platform."""
        super().clean()

        if not self.device_token or not self.device_token.strip():
            raise ValidationError({'device_token': 'Device token cannot be empty'})

        # Normalize device token
        self.device_token = self.device_token.strip()

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def deactivate(self):
        """Deactivate this device (e.g., on logout or token invalidation)."""
        self.is_active = False
        self.save(update_fields=['is_active', 'updated_at'])

    def activate(self):
        """Reactivate this device."""
        self.is_active = True
        self.save(update_fields=['is_active', 'updated_at'])

    def update_last_used(self):
        """Update the last used timestamp."""
        self.last_used = timezone.now()
        self.save(update_fields=['last_used', 'updated_at'])

    @classmethod
    def register_device(cls, user, device_token, platform, device_name=None, app_version=None):
        """
        Register or update a device for a user.
        If the device token already exists, update it with the new user.
        This handles the case where a user logs out and another logs in on the same device.

        Args:
            user: The AppUser instance
            device_token: FCM or APNs token
            platform: 'ios' or 'android'
            device_name: Optional device name
            app_version: Optional app version

        Returns:
            MobileDevice: The created or updated device instance
        """
        # Check if device token already exists
        try:
            device = cls.objects.get(device_token=device_token)
            # Update existing device with new user info
            device.user = user
            device.platform = platform
            device.is_active = True
            device.device_name = device_name
            device.app_version = app_version
            device.last_used = timezone.now()
            device.save()
            return device
        except cls.DoesNotExist:
            # Create new device
            return cls.objects.create(
                user=user,
                device_token=device_token,
                platform=platform,
                device_name=device_name,
                app_version=app_version,
                is_active=True,
                last_used=timezone.now()
            )

    @classmethod
    def unregister_device(cls, device_token):
        """
        Unregister a device by marking it inactive.

        Args:
            device_token: The device token to unregister

        Returns:
            bool: True if device was found and deactivated, False otherwise
        """
        try:
            device = cls.objects.get(device_token=device_token)
            device.deactivate()
            return True
        except cls.DoesNotExist:
            return False

    @classmethod
    def get_active_devices_for_user(cls, user):
        """
        Get all active devices for a user.

        Args:
            user: The AppUser instance

        Returns:
            QuerySet of active MobileDevice instances
        """
        return cls.objects.filter(user=user, is_active=True)

    @classmethod
    def get_device_tokens_for_user(cls, user, platform=None):
        """
        Get device tokens for a user, optionally filtered by platform.

        Args:
            user: The AppUser instance
            platform: Optional platform filter ('ios' or 'android')

        Returns:
            List of device tokens
        """
        queryset = cls.objects.filter(user=user, is_active=True)
        if platform:
            queryset = queryset.filter(platform=platform)
        return list(queryset.values_list('device_token', flat=True))
