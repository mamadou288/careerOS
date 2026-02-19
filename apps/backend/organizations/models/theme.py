import datetime
import os
import re

from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, FileExtensionValidator
from django.utils.translation import gettext_lazy as _

from core.models import TimeStampedModel
from app.settings import ENVIRONMENT


# Validators
HEX_COLOR_REGEX = r'^#[0-9A-Fa-f]{6}$'
hex_color_validator = RegexValidator(
    regex=HEX_COLOR_REGEX,
    message=_('Enter a valid hex color code (e.g., #FF5733)'),
    code='invalid_hex_color'
)


def validate_logo_file_size(value):
    """Validate that logo file size does not exceed 5MB."""
    max_size = 5 * 1024 * 1024  # 5MB in bytes
    if value.size > max_size:
        raise ValidationError(
            _('Logo file size must not exceed 5MB. Current size: %(size)s MB'),
            code='file_too_large',
            params={'size': round(value.size / (1024 * 1024), 2)}
        )


def get_logo_upload_path(instance, filename):
    """
    Generate upload path for theme logos.

    Path format: {ENVIRONMENT}/themes/{organization_id}/logo/{filename}
    """
    date = datetime.datetime.now()
    org_id = instance.organization_id if instance.organization_id else 'unknown'
    return f'{ENVIRONMENT}/themes/{org_id}/logo/{date.strftime("%Y%m%d_%H%M%S")}_{filename}'


# Default theme values
DEFAULT_PRIMARY_COLOR = '#3b82f6'  # Blue
DEFAULT_SECONDARY_COLOR = '#10b981'  # Green
DEFAULT_FONT_FAMILY = 'Inter'


class Theme(TimeStampedModel):
    """
    Theme model for white-label customization per organization.

    Stores branding configuration including logo, colors, and typography
    that can be applied to customize the tenant experience.

    Each organization can have at most one theme. If no theme exists,
    the application falls back to default theme values.
    """
    organization = models.OneToOneField(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='theme',
        help_text=_('Organization this theme belongs to')
    )

    # Logo field for brand image
    logo = models.FileField(
        upload_to=get_logo_upload_path,
        null=True,
        blank=True,
        max_length=510,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['png', 'jpg', 'jpeg', 'svg'],
                message=_('Logo must be a PNG, JPG, or SVG file')
            ),
            validate_logo_file_size,
        ],
        help_text=_('Organization logo (PNG, JPG, or SVG, max 5MB)')
    )

    # Color fields
    primary_color = models.CharField(
        max_length=7,
        default=DEFAULT_PRIMARY_COLOR,
        validators=[hex_color_validator],
        help_text=_('Primary brand color in hex format (e.g., #3b82f6)')
    )
    secondary_color = models.CharField(
        max_length=7,
        default=DEFAULT_SECONDARY_COLOR,
        validators=[hex_color_validator],
        help_text=_('Secondary brand color in hex format (e.g., #10b981)')
    )

    # Typography fields
    font_family = models.CharField(
        max_length=100,
        default=DEFAULT_FONT_FAMILY,
        blank=True,
        help_text=_('Primary font family for the application (e.g., Inter, Roboto)')
    )
    heading_font_family = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Font family for headings (defaults to font_family if not set)')
    )

    # Additional color options for more customization
    accent_color = models.CharField(
        max_length=7,
        blank=True,
        validators=[hex_color_validator],
        help_text=_('Accent color in hex format (optional)')
    )
    background_color = models.CharField(
        max_length=7,
        blank=True,
        validators=[hex_color_validator],
        help_text=_('Custom background color in hex format (optional)')
    )
    text_color = models.CharField(
        max_length=7,
        blank=True,
        validators=[hex_color_validator],
        help_text=_('Custom text color in hex format (optional)')
    )

    # Feature flag for theme activation
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this theme is currently active')
    )

    class Meta:
        verbose_name = _('Theme')
        verbose_name_plural = _('Themes')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['organization']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"Theme for {self.organization.name}"

    def clean(self):
        """Validate theme data before saving."""
        super().clean()

        # Normalize color codes to uppercase
        color_fields = [
            'primary_color', 'secondary_color', 'accent_color',
            'background_color', 'text_color'
        ]
        for field in color_fields:
            value = getattr(self, field, None)
            if value:
                setattr(self, field, value.upper())

    def save(self, *args, **kwargs):
        """Run full validation and save."""
        self.full_clean()
        super().save(*args, **kwargs)

    def get_logo_url(self):
        """Get the URL for the logo, or None if no logo is set."""
        if self.logo and hasattr(self.logo, 'url'):
            return self.logo.url
        return None

    def get_effective_heading_font(self):
        """Get the heading font family, falling back to main font if not set."""
        return self.heading_font_family or self.font_family

    def to_css_variables(self):
        """
        Convert theme to a dictionary of CSS custom property names and values.

        Returns:
            dict: CSS variable names (without --) mapped to their values
        """
        variables = {
            'color-primary': self.primary_color,
            'color-secondary': self.secondary_color,
            'font-family': self.font_family,
            'font-family-heading': self.get_effective_heading_font(),
        }

        # Add optional colors if set
        if self.accent_color:
            variables['color-accent'] = self.accent_color
        if self.background_color:
            variables['color-background'] = self.background_color
        if self.text_color:
            variables['color-text'] = self.text_color

        return variables

    @classmethod
    def get_default_theme_values(cls):
        """
        Get default theme values for organizations without a custom theme.

        Returns:
            dict: Default theme configuration
        """
        return {
            'primary_color': DEFAULT_PRIMARY_COLOR,
            'secondary_color': DEFAULT_SECONDARY_COLOR,
            'font_family': DEFAULT_FONT_FAMILY,
            'heading_font_family': DEFAULT_FONT_FAMILY,
            'accent_color': None,
            'background_color': None,
            'text_color': None,
            'logo': None,
        }
