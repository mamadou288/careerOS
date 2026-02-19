import uuid
from django.db import models
from django.conf import settings
from core.models import TimeStampedModel


class Organization(TimeStampedModel):
    """
    Organization model serves as the tenant in the multi-tenant architecture.
    All tenant-specific data is scoped to an organization.
    """
    LANGUAGE_CHOICES = getattr(settings, 'SUPPORTED_LANGUAGES', [
        ('EN', 'English'),
        ('FR', 'French'),
    ])

    name = models.CharField(max_length=255, unique=True,
                            help_text='Organization name')
    code = models.CharField(
        max_length=50,
        unique=True,
        help_text='Unique code for identifying the organization'
    )
    is_active = models.BooleanField(
        default=True, help_text='Whether the organization is active')
    language = models.CharField(
        max_length=2,
        choices=LANGUAGE_CHOICES,
        default=getattr(settings, 'DEFAULT_ORGANIZATION_LANGUAGE', 'FR'),
        help_text='Preferred language for email communications'
    )

    class Meta:
        verbose_name = 'Organization'
        verbose_name_plural = 'Organizations'
        ordering = ['name']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.code:
            self.code = self.code.upper().strip()

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
