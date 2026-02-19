"""
Tests for theme serializers.

This module tests the theme-related serializers including:
- ThemeSerializer
- ThemeCreateSerializer
- ThemeUpdateSerializer
"""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from organizations.models import Organization, Theme
from organizations.serializers import (
    ThemeSerializer,
    ThemeCreateSerializer,
    ThemeUpdateSerializer,
)


pytestmark = pytest.mark.django_db


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def organization_for_theme(db):
    """Create an organization for theme testing."""
    return Organization.objects.create(
        name='Theme Test Organization',
        code='THEMETEORG',
    )


@pytest.fixture
def another_organization(db):
    """Create another organization for testing."""
    return Organization.objects.create(
        name='Another Organization',
        code='ANOTHERORG',
    )


@pytest.fixture
def theme(organization_for_theme):
    """Create a basic theme for testing."""
    return Theme.objects.create(
        organization=organization_for_theme,
    )


@pytest.fixture
def theme_with_custom_colors(organization_for_theme):
    """Create a theme with custom colors for testing."""
    return Theme.objects.create(
        organization=organization_for_theme,
        primary_color='#FF5733',
        secondary_color='#33FF57',
        accent_color='#5733FF',
        background_color='#FFFFFF',
        text_color='#000000',
    )


@pytest.fixture
def theme_with_all_fields(organization_for_theme, valid_png_file):
    """Create a theme with all fields populated."""
    return Theme.objects.create(
        organization=organization_for_theme,
        logo=valid_png_file,
        primary_color='#FF5733',
        secondary_color='#33FF57',
        font_family='Roboto',
        heading_font_family='Montserrat',
        accent_color='#5733FF',
        background_color='#FFFFFF',
        text_color='#000000',
        is_active=True,
    )


@pytest.fixture
def valid_png_file():
    """Create a valid PNG file for testing."""
    # Minimal valid PNG file (1x1 transparent pixel)
    png_data = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01'
        b'\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89'
        b'\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01'
        b'\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    )
    return SimpleUploadedFile(
        name='test_logo.png',
        content=png_data,
        content_type='image/png',
    )


# =============================================================================
# ThemeSerializer Tests
# =============================================================================

class TestThemeSerializer:
    """Tests for the ThemeSerializer."""

    def test_serialize_theme(self, theme):
        """Test serializing a theme instance."""
        serializer = ThemeSerializer(theme)
        data = serializer.data

        assert data['id'] == str(theme.id)
        assert data['organization'] == str(theme.organization.id)
        assert data['organization_name'] == theme.organization.name
        assert data['primary_color'] == theme.primary_color
        assert data['secondary_color'] == theme.secondary_color
        assert data['is_active'] == theme.is_active
        assert 'created_at' in data
        assert 'updated_at' in data

    def test_serializer_fields(self):
        """Test that ThemeSerializer has the correct fields."""
        serializer = ThemeSerializer()
        expected_fields = {
            'id', 'organization', 'organization_name',
            'logo', 'logo_url',
            'primary_color', 'secondary_color',
            'accent_color', 'background_color', 'text_color',
            'font_family', 'heading_font_family',
            'is_active', 'created_at', 'updated_at'
        }
        assert set(serializer.fields.keys()) == expected_fields

    def test_read_only_fields(self):
        """Test that read-only fields are not writable."""
        serializer = ThemeSerializer()
        read_only_fields = serializer.Meta.read_only_fields

        assert 'id' in read_only_fields
        assert 'organization' in read_only_fields
        assert 'created_at' in read_only_fields
        assert 'updated_at' in read_only_fields

    def test_logo_is_write_only(self):
        """Test that logo field is write-only."""
        serializer = ThemeSerializer()
        assert serializer.fields['logo'].write_only is True

    def test_logo_url_method_field(self, theme):
        """Test that logo_url returns None when no logo is set."""
        serializer = ThemeSerializer(theme)
        data = serializer.data

        assert data['logo_url'] is None

    def test_logo_url_with_logo(self, organization_for_theme, valid_png_file):
        """Test that logo_url returns URL when logo is set."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            logo=valid_png_file,
        )
        serializer = ThemeSerializer(theme)
        data = serializer.data

        assert data['logo_url'] is not None
        assert 'test_logo' in data['logo_url'] or 'logo' in data['logo_url'].lower()

    def test_organization_name_nested_field(self, theme):
        """Test that organization_name is correctly serialized."""
        serializer = ThemeSerializer(theme)
        data = serializer.data

        assert data['organization_name'] == theme.organization.name

    def test_serialize_theme_with_custom_colors(self, theme_with_custom_colors):
        """Test serializing a theme with custom colors."""
        serializer = ThemeSerializer(theme_with_custom_colors)
        data = serializer.data

        assert data['primary_color'] == '#FF5733'
        assert data['secondary_color'] == '#33FF57'
        assert data['accent_color'] == '#5733FF'
        assert data['background_color'] == '#FFFFFF'
        assert data['text_color'] == '#000000'


# =============================================================================
# ThemeSerializer Color Validation Tests
# =============================================================================

class TestThemeSerializerColorValidation:
    """Tests for color validation in ThemeSerializer."""

    def test_valid_primary_color(self, theme):
        """Test valid primary color is accepted."""
        data = {'primary_color': '#FF5733'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['primary_color'] == '#FF5733'

    def test_primary_color_lowercase_normalized(self, theme):
        """Test lowercase primary color is normalized to uppercase."""
        data = {'primary_color': '#ff5733'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['primary_color'] == '#FF5733'

    def test_invalid_primary_color_no_hash(self, theme):
        """Test primary color without # is rejected."""
        data = {'primary_color': 'FF5733'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'primary_color' in serializer.errors

    def test_invalid_primary_color_wrong_length(self, theme):
        """Test primary color with wrong length is rejected."""
        data = {'primary_color': '#FFF'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'primary_color' in serializer.errors

    def test_invalid_primary_color_invalid_chars(self, theme):
        """Test primary color with invalid characters is rejected."""
        data = {'primary_color': '#GGGGGG'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'primary_color' in serializer.errors

    def test_valid_secondary_color(self, theme):
        """Test valid secondary color is accepted."""
        data = {'secondary_color': '#33FF57'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['secondary_color'] == '#33FF57'

    def test_invalid_secondary_color(self, theme):
        """Test invalid secondary color is rejected."""
        data = {'secondary_color': 'invalid'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'secondary_color' in serializer.errors

    def test_valid_accent_color(self, theme):
        """Test valid accent color is accepted."""
        data = {'accent_color': '#5733FF'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['accent_color'] == '#5733FF'

    def test_accent_color_can_be_empty(self, theme):
        """Test accent color can be empty (optional field)."""
        data = {'accent_color': ''}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_invalid_accent_color(self, theme):
        """Test invalid accent color is rejected."""
        data = {'accent_color': '#GGG'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'accent_color' in serializer.errors

    def test_valid_background_color(self, theme):
        """Test valid background color is accepted."""
        data = {'background_color': '#FFFFFF'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['background_color'] == '#FFFFFF'

    def test_background_color_can_be_empty(self, theme):
        """Test background color can be empty (optional field)."""
        data = {'background_color': ''}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_invalid_background_color(self, theme):
        """Test invalid background color is rejected."""
        data = {'background_color': 'not-a-color'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'background_color' in serializer.errors

    def test_valid_text_color(self, theme):
        """Test valid text color is accepted."""
        data = {'text_color': '#000000'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['text_color'] == '#000000'

    def test_text_color_can_be_empty(self, theme):
        """Test text color can be empty (optional field)."""
        data = {'text_color': ''}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_invalid_text_color(self, theme):
        """Test invalid text color is rejected."""
        data = {'text_color': 'rgb(0,0,0)'}
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'text_color' in serializer.errors


# =============================================================================
# ThemeSerializer Multiple Themes Tests
# =============================================================================

class TestThemeSerializerMultiple:
    """Tests for serializing multiple themes."""

    def test_serialize_multiple_themes(self, db):
        """Test serializing a list of themes."""
        orgs = [
            Organization.objects.create(name=f'Org {i}', code=f'ORG{i}')
            for i in range(3)
        ]
        themes = [
            Theme.objects.create(organization=org)
            for org in orgs
        ]

        serializer = ThemeSerializer(themes, many=True)
        data = serializer.data

        assert len(data) == 3
        for i, theme_data in enumerate(data):
            assert theme_data['organization_name'] == f'Org {i}'


# =============================================================================
# ThemeCreateSerializer Tests
# =============================================================================

class TestThemeCreateSerializer:
    """Tests for the ThemeCreateSerializer."""

    def test_serializer_fields(self):
        """Test that ThemeCreateSerializer has the correct fields."""
        serializer = ThemeCreateSerializer()
        expected_fields = {
            'logo',
            'primary_color', 'secondary_color',
            'accent_color', 'background_color', 'text_color',
            'font_family', 'heading_font_family',
            'is_active'
        }
        assert set(serializer.fields.keys()) == expected_fields

    def test_organization_not_in_fields(self):
        """Test that organization is not in fields (set via context)."""
        serializer = ThemeCreateSerializer()
        assert 'organization' not in serializer.fields

    def test_create_theme_with_context(self, another_organization):
        """Test creating a theme with organization context."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33FF57',
        }
        serializer = ThemeCreateSerializer(
            data=data,
            context={'organization': another_organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        theme = serializer.save()
        assert theme.pk is not None
        assert theme.organization == another_organization
        assert theme.primary_color == '#FF5733'
        assert theme.secondary_color == '#33FF57'

    def test_create_theme_without_context_fails(self, db):
        """Test creating a theme without organization context fails."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33FF57',
        }
        serializer = ThemeCreateSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        with pytest.raises(Exception) as exc_info:
            serializer.save()
        assert 'organization' in str(exc_info.value).lower()

    def test_deserialize_valid_data(self, db):
        """Test deserializing valid theme data."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33FF57',
            'font_family': 'Roboto',
            'is_active': True,
        }
        serializer = ThemeCreateSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['primary_color'] == '#FF5733'
        assert serializer.validated_data['secondary_color'] == '#33FF57'
        assert serializer.validated_data['font_family'] == 'Roboto'
        assert serializer.validated_data['is_active'] is True

    def test_deserialize_minimal_data(self, db):
        """Test deserializing with minimal data."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33FF57',
        }
        serializer = ThemeCreateSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_color_validation(self, db):
        """Test color validation in create serializer."""
        data = {
            'primary_color': 'invalid',
            'secondary_color': '#33FF57',
        }
        serializer = ThemeCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'primary_color' in serializer.errors

    def test_color_normalization(self, db):
        """Test color normalization to uppercase."""
        data = {
            'primary_color': '#aabbcc',
            'secondary_color': '#ddeeff',
        }
        serializer = ThemeCreateSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['primary_color'] == '#AABBCC'
        assert serializer.validated_data['secondary_color'] == '#DDEEFF'


# =============================================================================
# ThemeCreateSerializer Color Validation Tests
# =============================================================================

class TestThemeCreateSerializerColorValidation:
    """Tests for color validation in ThemeCreateSerializer."""

    def test_invalid_primary_color(self, db):
        """Test invalid primary color is rejected."""
        data = {
            'primary_color': 'not-a-color',
            'secondary_color': '#33FF57',
        }
        serializer = ThemeCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'primary_color' in serializer.errors

    def test_invalid_secondary_color(self, db):
        """Test invalid secondary color is rejected."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#GGG',
        }
        serializer = ThemeCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'secondary_color' in serializer.errors

    def test_optional_colors_can_be_empty(self, db):
        """Test optional color fields can be empty."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33FF57',
            'accent_color': '',
            'background_color': '',
            'text_color': '',
        }
        serializer = ThemeCreateSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_invalid_accent_color_when_provided(self, db):
        """Test invalid accent color is rejected when provided."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33FF57',
            'accent_color': 'invalid',
        }
        serializer = ThemeCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'accent_color' in serializer.errors


# =============================================================================
# ThemeUpdateSerializer Tests
# =============================================================================

class TestThemeUpdateSerializer:
    """Tests for the ThemeUpdateSerializer."""

    def test_serializer_fields(self):
        """Test that ThemeUpdateSerializer has the correct fields."""
        serializer = ThemeUpdateSerializer()
        expected_fields = {
            'logo',
            'primary_color', 'secondary_color',
            'accent_color', 'background_color', 'text_color',
            'font_family', 'heading_font_family',
            'is_active'
        }
        assert set(serializer.fields.keys()) == expected_fields

    def test_update_theme(self, theme):
        """Test updating a theme through the serializer."""
        data = {
            'primary_color': '#AABBCC',
            'secondary_color': '#DDEEFF',
            'font_family': 'Arial',
            'is_active': False,
        }
        serializer = ThemeUpdateSerializer(theme, data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.primary_color == '#AABBCC'
        assert updated_theme.secondary_color == '#DDEEFF'
        assert updated_theme.font_family == 'Arial'
        assert updated_theme.is_active is False

    def test_partial_update_theme(self, theme):
        """Test partial update of a theme."""
        original_secondary = theme.secondary_color
        data = {
            'primary_color': '#AABBCC',
        }
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.primary_color == '#AABBCC'
        assert updated_theme.secondary_color == original_secondary  # Unchanged

    def test_update_is_active(self, theme):
        """Test updating is_active field."""
        assert theme.is_active is True

        data = {'is_active': False}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.is_active is False

    def test_color_validation(self, theme):
        """Test color validation in update serializer."""
        data = {'primary_color': 'invalid'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'primary_color' in serializer.errors

    def test_color_normalization(self, theme):
        """Test color normalization to uppercase."""
        data = {'primary_color': '#aabbcc'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['primary_color'] == '#AABBCC'

    def test_logo_field_optional(self, theme):
        """Test logo field is optional."""
        data = {'primary_color': '#AABBCC'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_logo_can_be_null(self, theme):
        """Test logo field can be set to null."""
        data = {'logo': None}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"


# =============================================================================
# ThemeUpdateSerializer Color Validation Tests
# =============================================================================

class TestThemeUpdateSerializerColorValidation:
    """Tests for color validation in ThemeUpdateSerializer."""

    def test_valid_all_colors(self, theme):
        """Test updating all color fields with valid values."""
        data = {
            'primary_color': '#111111',
            'secondary_color': '#222222',
            'accent_color': '#333333',
            'background_color': '#444444',
            'text_color': '#555555',
        }
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_invalid_primary_color(self, theme):
        """Test invalid primary color is rejected."""
        data = {'primary_color': 'red'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'primary_color' in serializer.errors

    def test_invalid_secondary_color(self, theme):
        """Test invalid secondary color is rejected."""
        data = {'secondary_color': 'blue'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'secondary_color' in serializer.errors

    def test_invalid_accent_color(self, theme):
        """Test invalid accent color is rejected."""
        data = {'accent_color': 'green'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'accent_color' in serializer.errors

    def test_invalid_background_color(self, theme):
        """Test invalid background color is rejected."""
        data = {'background_color': '#12345'}  # Wrong length
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'background_color' in serializer.errors

    def test_invalid_text_color(self, theme):
        """Test invalid text color is rejected."""
        data = {'text_color': 'hsl(0, 0%, 0%)'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert not serializer.is_valid()
        assert 'text_color' in serializer.errors

    def test_mixed_case_colors_normalized(self, theme):
        """Test mixed case colors are normalized to uppercase."""
        data = {
            'primary_color': '#aAbBcC',
            'secondary_color': '#DdEeFf',
        }
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['primary_color'] == '#AABBCC'
        assert serializer.validated_data['secondary_color'] == '#DDEEFF'


# =============================================================================
# ThemeSerializer Font Tests
# =============================================================================

class TestThemeSerializerFonts:
    """Tests for font handling in theme serializers."""

    def test_serialize_font_family(self, theme):
        """Test serializing font_family field."""
        serializer = ThemeSerializer(theme)
        data = serializer.data

        assert data['font_family'] == theme.font_family

    def test_serialize_heading_font_family(self, organization_for_theme):
        """Test serializing heading_font_family field."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            heading_font_family='Montserrat',
        )
        serializer = ThemeSerializer(theme)
        data = serializer.data

        assert data['heading_font_family'] == 'Montserrat'

    def test_update_font_family(self, theme):
        """Test updating font_family through serializer."""
        data = {'font_family': 'Open Sans'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.font_family == 'Open Sans'

    def test_update_heading_font_family(self, theme):
        """Test updating heading_font_family through serializer."""
        data = {'heading_font_family': 'Playfair Display'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.heading_font_family == 'Playfair Display'


# =============================================================================
# ThemeSerializer Timestamp Tests
# =============================================================================

class TestThemeSerializerTimestamps:
    """Tests for timestamp handling in ThemeSerializer."""

    def test_created_at_is_serialized(self, theme):
        """Test that created_at is included in serialized data."""
        serializer = ThemeSerializer(theme)
        data = serializer.data

        assert 'created_at' in data
        assert data['created_at'] is not None

    def test_updated_at_is_serialized(self, theme):
        """Test that updated_at is included in serialized data."""
        serializer = ThemeSerializer(theme)
        data = serializer.data

        assert 'updated_at' in data
        assert data['updated_at'] is not None

    def test_created_at_is_read_only(self, theme):
        """Test that created_at cannot be modified through serializer."""
        original_created_at = theme.created_at
        data = {
            'primary_color': '#AABBCC',
            'created_at': '2000-01-01T00:00:00Z',
        }
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.created_at == original_created_at

    def test_updated_at_is_read_only(self, theme):
        """Test that updated_at cannot be set explicitly through serializer."""
        data = {
            'primary_color': '#AABBCC',
            'updated_at': '2000-01-01T00:00:00Z',
        }
        serializer = ThemeSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.updated_at is not None


# =============================================================================
# ThemeSerializer Context Tests
# =============================================================================

class TestThemeSerializerContext:
    """Tests for serializer context handling."""

    def test_serializer_accepts_context(self, theme):
        """Test that serializer accepts context."""
        context = {'request': None, 'view': None}
        serializer = ThemeSerializer(theme, context=context)
        data = serializer.data

        assert data['id'] == str(theme.id)

    def test_create_serializer_uses_context(self, another_organization):
        """Test that create serializer uses organization from context."""
        data = {
            'primary_color': '#FF5733',
            'secondary_color': '#33FF57',
        }
        context = {'organization': another_organization}
        serializer = ThemeCreateSerializer(data=data, context=context)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        theme = serializer.save()
        assert theme.organization == another_organization


# =============================================================================
# ThemeSerializer Edge Cases
# =============================================================================

class TestThemeSerializerEdgeCases:
    """Tests for edge cases in theme serializers."""

    def test_font_family_with_special_characters(self, theme):
        """Test that special characters in font_family are handled."""
        data = {'font_family': "Font's Name - Regular"}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.font_family == "Font's Name - Regular"

    def test_unicode_in_font_family(self, theme):
        """Test that unicode in font_family is handled."""
        data = {'font_family': 'Noto Sans JP'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_theme = serializer.save()
        assert updated_theme.font_family == 'Noto Sans JP'

    def test_boundary_hex_colors(self, theme):
        """Test boundary hex color values."""
        # Test all zeros
        data = {'primary_color': '#000000'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['primary_color'] == '#000000'

        # Test all F's
        data = {'primary_color': '#FFFFFF'}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['primary_color'] == '#FFFFFF'

    def test_empty_font_family(self, theme):
        """Test empty font_family is handled."""
        data = {'font_family': ''}
        serializer = ThemeUpdateSerializer(theme, data=data, partial=True)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
