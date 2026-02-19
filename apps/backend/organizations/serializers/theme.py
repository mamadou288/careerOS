import re

from rest_framework import serializers
from organizations.models import Theme


# Hex color regex for validation
HEX_COLOR_REGEX = r'^#[0-9A-Fa-f]{6}$'


class ThemeSerializer(serializers.ModelSerializer):
    """Serializer for Theme model with logo URL and color validation."""
    logo_url = serializers.SerializerMethodField()
    organization_name = serializers.CharField(
        source='organization.name', read_only=True
    )

    class Meta:
        model = Theme
        fields = [
            'id', 'organization', 'organization_name',
            'logo', 'logo_url',
            'primary_color', 'secondary_color',
            'accent_color', 'background_color', 'text_color',
            'font_family', 'heading_font_family',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'organization', 'created_at', 'updated_at']
        extra_kwargs = {
            'logo': {'write_only': True, 'required': False},
        }

    def get_logo_url(self, obj):
        """Get the logo URL - Django handles URL generation via storage backend."""
        if obj.logo and hasattr(obj.logo, 'url'):
            return obj.logo.url
        return None

    def validate_primary_color(self, value):
        """Validate primary color is a valid hex color code."""
        return self._validate_hex_color(value, 'primary_color')

    def validate_secondary_color(self, value):
        """Validate secondary color is a valid hex color code."""
        return self._validate_hex_color(value, 'secondary_color')

    def validate_accent_color(self, value):
        """Validate accent color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'accent_color')

    def validate_background_color(self, value):
        """Validate background color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'background_color')

    def validate_text_color(self, value):
        """Validate text color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'text_color')

    def _validate_hex_color(self, value, field_name):
        """
        Validate that a value is a valid hex color code.

        Args:
            value: The color value to validate
            field_name: The name of the field being validated (for error messages)

        Returns:
            The normalized (uppercase) hex color value

        Raises:
            serializers.ValidationError: If the value is not a valid hex color
        """
        if not re.match(HEX_COLOR_REGEX, value):
            raise serializers.ValidationError(
                f'Enter a valid hex color code (e.g., #FF5733)'
            )
        # Normalize to uppercase
        return value.upper()


class ThemeCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a Theme."""

    class Meta:
        model = Theme
        fields = [
            'logo',
            'primary_color', 'secondary_color',
            'accent_color', 'background_color', 'text_color',
            'font_family', 'heading_font_family',
            'is_active'
        ]

    def validate_primary_color(self, value):
        """Validate primary color is a valid hex color code."""
        return self._validate_hex_color(value, 'primary_color')

    def validate_secondary_color(self, value):
        """Validate secondary color is a valid hex color code."""
        return self._validate_hex_color(value, 'secondary_color')

    def validate_accent_color(self, value):
        """Validate accent color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'accent_color')

    def validate_background_color(self, value):
        """Validate background color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'background_color')

    def validate_text_color(self, value):
        """Validate text color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'text_color')

    def _validate_hex_color(self, value, field_name):
        """Validate hex color and normalize to uppercase."""
        if not re.match(HEX_COLOR_REGEX, value):
            raise serializers.ValidationError(
                f'Enter a valid hex color code (e.g., #FF5733)'
            )
        return value.upper()

    def create(self, validated_data):
        """Create a new theme with organization context."""
        organization = self.context.get('organization')
        if not organization:
            raise serializers.ValidationError(
                {'organization': 'Organization context is required'}
            )
        validated_data['organization'] = organization
        return super().create(validated_data)


class ThemeUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating a Theme."""
    logo = serializers.FileField(required=False, allow_null=True)

    class Meta:
        model = Theme
        fields = [
            'logo',
            'primary_color', 'secondary_color',
            'accent_color', 'background_color', 'text_color',
            'font_family', 'heading_font_family',
            'is_active'
        ]

    def validate_primary_color(self, value):
        """Validate primary color is a valid hex color code."""
        return self._validate_hex_color(value, 'primary_color')

    def validate_secondary_color(self, value):
        """Validate secondary color is a valid hex color code."""
        return self._validate_hex_color(value, 'secondary_color')

    def validate_accent_color(self, value):
        """Validate accent color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'accent_color')

    def validate_background_color(self, value):
        """Validate background color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'background_color')

    def validate_text_color(self, value):
        """Validate text color is a valid hex color code."""
        if not value:
            return value
        return self._validate_hex_color(value, 'text_color')

    def _validate_hex_color(self, value, field_name):
        """Validate hex color and normalize to uppercase."""
        if not re.match(HEX_COLOR_REGEX, value):
            raise serializers.ValidationError(
                f'Enter a valid hex color code (e.g., #FF5733)'
            )
        return value.upper()
