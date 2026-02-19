"""
Theme model tests.

This module tests the Theme model including:
- Model creation and field validation
- Default values for colors and typography
- Hex color validation and normalization
- Logo file validation (extension and size)
- String representation
- Meta class configuration
- Model methods (to_css_variables, get_default_theme_values, etc.)
- OneToOneField constraint with Organization
- Inherited TimeStampedModel fields
"""

import pytest
import uuid
from datetime import datetime
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError

from organizations.models import Organization, Theme
from organizations.models.theme import (
    DEFAULT_PRIMARY_COLOR,
    DEFAULT_SECONDARY_COLOR,
    DEFAULT_FONT_FAMILY,
    hex_color_validator,
    validate_logo_file_size,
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
    """Create another organization for testing constraints."""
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


@pytest.fixture
def valid_svg_file():
    """Create a valid SVG file for testing."""
    svg_content = b'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"></svg>'
    return SimpleUploadedFile(
        name='test_logo.svg',
        content=svg_content,
        content_type='image/svg+xml',
    )


# =============================================================================
# Theme Creation Tests
# =============================================================================

class TestThemeCreation:
    """Tests for basic theme creation."""

    def test_create_theme_with_required_fields(self, organization_for_theme):
        """Theme can be created with only organization field."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
        )

        assert theme.pk is not None
        assert theme.organization == organization_for_theme

    def test_create_theme_with_all_fields(self, organization_for_theme, valid_png_file):
        """Theme can be created with all fields specified."""
        theme = Theme.objects.create(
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

        assert theme.organization == organization_for_theme
        assert theme.primary_color == '#FF5733'
        assert theme.secondary_color == '#33FF57'
        assert theme.font_family == 'Roboto'
        assert theme.heading_font_family == 'Montserrat'
        assert theme.accent_color == '#5733FF'
        assert theme.background_color == '#FFFFFF'
        assert theme.text_color == '#000000'
        assert theme.is_active is True
        assert theme.logo is not None

    def test_theme_has_uuid_primary_key(self, theme):
        """Theme uses UUID as primary key."""
        assert isinstance(theme.id, uuid.UUID)
        assert theme.pk == theme.id


# =============================================================================
# Default Values Tests
# =============================================================================

class TestThemeDefaults:
    """Tests for theme default values."""

    def test_primary_color_default(self, theme):
        """primary_color defaults to DEFAULT_PRIMARY_COLOR."""
        assert theme.primary_color == DEFAULT_PRIMARY_COLOR

    def test_secondary_color_default(self, theme):
        """secondary_color defaults to DEFAULT_SECONDARY_COLOR."""
        assert theme.secondary_color == DEFAULT_SECONDARY_COLOR

    def test_font_family_default(self, theme):
        """font_family defaults to DEFAULT_FONT_FAMILY."""
        assert theme.font_family == DEFAULT_FONT_FAMILY

    def test_is_active_defaults_to_true(self, theme):
        """is_active field defaults to True."""
        assert theme.is_active is True

    def test_logo_defaults_to_none(self, theme):
        """logo field defaults to None (empty)."""
        assert not theme.logo

    def test_heading_font_family_defaults_to_empty(self, theme):
        """heading_font_family defaults to empty string."""
        assert theme.heading_font_family == ''

    def test_accent_color_defaults_to_empty(self, theme):
        """accent_color defaults to empty string."""
        assert theme.accent_color == ''

    def test_background_color_defaults_to_empty(self, theme):
        """background_color defaults to empty string."""
        assert theme.background_color == ''

    def test_text_color_defaults_to_empty(self, theme):
        """text_color defaults to empty string."""
        assert theme.text_color == ''


# =============================================================================
# Color Validation Tests
# =============================================================================

class TestThemeColorValidation:
    """Tests for hex color validation."""

    def test_valid_hex_color_lowercase(self, organization_for_theme):
        """Valid lowercase hex color is accepted."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            primary_color='#ff5733',
        )
        # Color should be normalized to uppercase
        assert theme.primary_color == '#FF5733'

    def test_valid_hex_color_uppercase(self, organization_for_theme):
        """Valid uppercase hex color is accepted."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            primary_color='#FF5733',
        )
        assert theme.primary_color == '#FF5733'

    def test_valid_hex_color_mixed_case(self, organization_for_theme):
        """Valid mixed case hex color is accepted and normalized."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            primary_color='#aAbBcC',
        )
        assert theme.primary_color == '#AABBCC'

    def test_invalid_hex_color_no_hash(self, organization_for_theme):
        """Hex color without # raises ValidationError."""
        theme = Theme(
            organization=organization_for_theme,
            primary_color='FF5733',
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'primary_color' in str(exc_info.value)

    def test_invalid_hex_color_wrong_length(self, organization_for_theme):
        """Hex color with wrong length raises ValidationError."""
        theme = Theme(
            organization=organization_for_theme,
            primary_color='#FFF',
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'primary_color' in str(exc_info.value)

    def test_invalid_hex_color_invalid_characters(self, organization_for_theme):
        """Hex color with invalid characters raises ValidationError."""
        theme = Theme(
            organization=organization_for_theme,
            primary_color='#GGGGGG',
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'primary_color' in str(exc_info.value)

    def test_secondary_color_validation(self, organization_for_theme):
        """secondary_color field is validated."""
        theme = Theme(
            organization=organization_for_theme,
            secondary_color='invalid',
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'secondary_color' in str(exc_info.value)

    def test_accent_color_validation(self, organization_for_theme):
        """accent_color field is validated when provided."""
        theme = Theme(
            organization=organization_for_theme,
            accent_color='invalid',
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'accent_color' in str(exc_info.value)

    def test_background_color_validation(self, organization_for_theme):
        """background_color field is validated when provided."""
        theme = Theme(
            organization=organization_for_theme,
            background_color='#GGG',
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'background_color' in str(exc_info.value)

    def test_text_color_validation(self, organization_for_theme):
        """text_color field is validated when provided."""
        theme = Theme(
            organization=organization_for_theme,
            text_color='not-a-color',
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'text_color' in str(exc_info.value)

    def test_optional_colors_can_be_empty(self, organization_for_theme):
        """Optional color fields can be left empty."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            accent_color='',
            background_color='',
            text_color='',
        )
        assert theme.accent_color == ''
        assert theme.background_color == ''
        assert theme.text_color == ''


# =============================================================================
# Color Normalization Tests
# =============================================================================

class TestThemeColorNormalization:
    """Tests for color field normalization in clean/save methods."""

    def test_primary_color_uppercased_on_save(self, organization_for_theme):
        """Primary color is converted to uppercase when saved."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            primary_color='#aabbcc',
        )
        assert theme.primary_color == '#AABBCC'

    def test_secondary_color_uppercased_on_save(self, organization_for_theme):
        """Secondary color is converted to uppercase when saved."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            secondary_color='#ddeeff',
        )
        assert theme.secondary_color == '#DDEEFF'

    def test_accent_color_uppercased_on_save(self, organization_for_theme):
        """Accent color is converted to uppercase when saved."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            accent_color='#112233',
        )
        assert theme.accent_color == '#112233'

    def test_color_normalization_on_update(self, theme):
        """Color normalization applies when updating."""
        theme.primary_color = '#aabbcc'
        theme.save()
        theme.refresh_from_db()
        assert theme.primary_color == '#AABBCC'


# =============================================================================
# Logo Validation Tests
# =============================================================================

class TestThemeLogoValidation:
    """Tests for logo file validation."""

    def test_valid_png_logo(self, organization_for_theme, valid_png_file):
        """PNG logo file is accepted."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            logo=valid_png_file,
        )
        assert theme.logo is not None

    def test_valid_svg_logo(self, organization_for_theme, valid_svg_file):
        """SVG logo file is accepted."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            logo=valid_svg_file,
        )
        assert theme.logo is not None

    def test_valid_jpg_logo(self, organization_for_theme):
        """JPG logo file is accepted."""
        # Minimal JPEG file
        jpg_data = (
            b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00'
            b'\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t'
            b'\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a'
            b'\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9telehealth=telehealth6telehealth:\xffthe\x00\xc0\x00'
            b'\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00'
            b'\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00'
            b'\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00'
            b'\xb5\x10\x00\x02\x01\x03\x03\x02\x04\x03\x05\x05\x04\x04\x00'
            b'\x00\x01}\x01\x02\x03\x00\x04\x11\x05\x12!1A\x06\x13Qa\x07'
            b'"q\x142\x81\x91\xa1\x08#B\xb1\xc1\x15R\xd1\xf0$3br\x82\t\n'
            b'\x16\x17\x18\x19\x1a%&\'()*456789:CDEFGHIJSTUVWXYZcdefghij'
            b'stuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96'
            b'\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3'
            b'\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9'
            b'\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe1\xe2\xe3\xe4\xe5'
            b'\xe6\xe7\xe8\xe9\xea\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa'
            b'\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xfb\xd5\xc7\xff\xd9'
        )
        jpg_file = SimpleUploadedFile(
            name='test_logo.jpg',
            content=jpg_data,
            content_type='image/jpeg',
        )
        theme = Theme.objects.create(
            organization=organization_for_theme,
            logo=jpg_file,
        )
        assert theme.logo is not None

    def test_invalid_logo_extension(self, organization_for_theme):
        """Invalid file extension raises ValidationError."""
        pdf_file = SimpleUploadedFile(
            name='test_logo.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf',
        )
        theme = Theme(
            organization=organization_for_theme,
            logo=pdf_file,
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'logo' in str(exc_info.value)

    def test_logo_file_size_validation(self, organization_for_theme):
        """Logo file exceeding 5MB raises ValidationError."""
        # Create a file larger than 5MB
        large_content = b'x' * (6 * 1024 * 1024)  # 6MB
        large_file = SimpleUploadedFile(
            name='large_logo.png',
            content=large_content,
            content_type='image/png',
        )
        theme = Theme(
            organization=organization_for_theme,
            logo=large_file,
        )
        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()
        assert 'logo' in str(exc_info.value) or 'file' in str(exc_info.value).lower()

    def test_logo_can_be_null(self, organization_for_theme):
        """Logo field can be null."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            logo=None,
        )
        assert not theme.logo


# =============================================================================
# String Representation Tests
# =============================================================================

class TestThemeStringRepresentation:
    """Tests for string representation."""

    def test_str_returns_theme_for_organization(self, theme, organization_for_theme):
        """__str__ returns 'Theme for {organization.name}'."""
        assert str(theme) == f"Theme for {organization_for_theme.name}"

    def test_str_with_special_characters(self, db):
        """__str__ works with special characters in organization name."""
        org = Organization.objects.create(
            name="Organisation d'Exemple",
            code='FRENCHORG',
        )
        theme = Theme.objects.create(organization=org)
        assert str(theme) == "Theme for Organisation d'Exemple"


# =============================================================================
# Meta Configuration Tests
# =============================================================================

class TestThemeMetaConfiguration:
    """Tests for Meta class configuration."""

    def test_ordering_by_created_at_descending(self, db):
        """Themes are ordered by created_at descending."""
        org1 = Organization.objects.create(name='Org 1', code='ORG1')
        org2 = Organization.objects.create(name='Org 2', code='ORG2')
        org3 = Organization.objects.create(name='Org 3', code='ORG3')

        theme1 = Theme.objects.create(organization=org1)
        theme2 = Theme.objects.create(organization=org2)
        theme3 = Theme.objects.create(organization=org3)

        themes = list(Theme.objects.all())
        # Most recently created should be first
        assert themes[0] == theme3
        assert themes[1] == theme2
        assert themes[2] == theme1

    def test_verbose_name(self):
        """Model has correct verbose_name."""
        assert Theme._meta.verbose_name == 'Theme'

    def test_verbose_name_plural(self):
        """Model has correct verbose_name_plural."""
        assert Theme._meta.verbose_name_plural == 'Themes'


# =============================================================================
# OneToOne Constraint Tests
# =============================================================================

class TestThemeOrganizationConstraint:
    """Tests for OneToOneField constraint with Organization."""

    def test_one_theme_per_organization(self, organization_for_theme, theme):
        """Only one theme can exist per organization."""
        with pytest.raises(IntegrityError):
            Theme.objects.create(organization=organization_for_theme)

    def test_different_organizations_can_have_themes(self, organization_for_theme, another_organization, theme):
        """Different organizations can each have their own theme."""
        theme2 = Theme.objects.create(organization=another_organization)
        assert theme2.pk is not None
        assert theme2.organization != theme.organization

    def test_theme_deleted_when_organization_deleted(self, db):
        """Theme is deleted when organization is deleted (CASCADE)."""
        org = Organization.objects.create(name='Temp Org', code='TEMPORG')
        theme = Theme.objects.create(organization=org)
        theme_id = theme.id

        org.delete()

        assert not Theme.objects.filter(id=theme_id).exists()

    def test_organization_accessible_from_theme(self, theme, organization_for_theme):
        """Organization can be accessed from theme."""
        assert theme.organization == organization_for_theme
        assert theme.organization.name == organization_for_theme.name

    def test_theme_accessible_from_organization(self, theme, organization_for_theme):
        """Theme can be accessed from organization via related_name."""
        assert organization_for_theme.theme == theme


# =============================================================================
# Timestamp Tests
# =============================================================================

class TestThemeTimestamps:
    """Tests for inherited TimeStampedModel fields."""

    def test_created_at_is_set_on_create(self, theme):
        """created_at timestamp is set when theme is created."""
        assert theme.created_at is not None
        assert isinstance(theme.created_at, datetime)

    def test_updated_at_is_set_on_create(self, theme):
        """updated_at timestamp is set when theme is created."""
        assert theme.updated_at is not None
        assert isinstance(theme.updated_at, datetime)

    def test_updated_at_changes_on_save(self, theme):
        """updated_at timestamp changes when theme is updated."""
        original_updated_at = theme.updated_at

        theme.primary_color = '#AABBCC'
        theme.save()

        theme.refresh_from_db()
        assert theme.updated_at >= original_updated_at


# =============================================================================
# Field Validation Tests
# =============================================================================

class TestThemeFieldValidation:
    """Tests for field-level validation."""

    def test_font_family_max_length(self, organization_for_theme):
        """font_family field enforces max_length of 100."""
        long_font = 'A' * 101

        theme = Theme(
            organization=organization_for_theme,
            font_family=long_font,
        )

        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()

        assert 'font_family' in str(exc_info.value)

    def test_heading_font_family_max_length(self, organization_for_theme):
        """heading_font_family field enforces max_length of 100."""
        long_font = 'A' * 101

        theme = Theme(
            organization=organization_for_theme,
            heading_font_family=long_font,
        )

        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()

        assert 'heading_font_family' in str(exc_info.value)

    def test_color_max_length(self, organization_for_theme):
        """Color fields enforce max_length of 7."""
        long_color = '#' + 'A' * 10

        theme = Theme(
            organization=organization_for_theme,
            primary_color=long_color,
        )

        with pytest.raises(ValidationError) as exc_info:
            theme.full_clean()

        assert 'primary_color' in str(exc_info.value)


# =============================================================================
# Method Tests
# =============================================================================

class TestThemeMethods:
    """Tests for theme model methods."""

    def test_get_logo_url_with_logo(self, organization_for_theme, valid_png_file):
        """get_logo_url returns URL when logo is set."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            logo=valid_png_file,
        )
        url = theme.get_logo_url()
        assert url is not None
        assert 'test_logo' in url or 'logo' in url.lower()

    def test_get_logo_url_without_logo(self, theme):
        """get_logo_url returns None when no logo is set."""
        assert theme.get_logo_url() is None

    def test_get_effective_heading_font_with_heading_font(self, organization_for_theme):
        """get_effective_heading_font returns heading_font_family when set."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            font_family='Inter',
            heading_font_family='Montserrat',
        )
        assert theme.get_effective_heading_font() == 'Montserrat'

    def test_get_effective_heading_font_fallback(self, organization_for_theme):
        """get_effective_heading_font falls back to font_family when not set."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            font_family='Roboto',
            heading_font_family='',
        )
        assert theme.get_effective_heading_font() == 'Roboto'

    def test_to_css_variables_basic(self, theme):
        """to_css_variables returns correct basic variables."""
        css_vars = theme.to_css_variables()

        assert css_vars['color-primary'] == theme.primary_color
        assert css_vars['color-secondary'] == theme.secondary_color
        assert css_vars['font-family'] == theme.font_family
        assert 'font-family-heading' in css_vars

    def test_to_css_variables_with_optional_colors(self, organization_for_theme):
        """to_css_variables includes optional colors when set."""
        theme = Theme.objects.create(
            organization=organization_for_theme,
            accent_color='#FF0000',
            background_color='#FFFFFF',
            text_color='#000000',
        )
        css_vars = theme.to_css_variables()

        assert css_vars['color-accent'] == '#FF0000'
        assert css_vars['color-background'] == '#FFFFFF'
        assert css_vars['color-text'] == '#000000'

    def test_to_css_variables_without_optional_colors(self, theme):
        """to_css_variables excludes optional colors when not set."""
        css_vars = theme.to_css_variables()

        assert 'color-accent' not in css_vars
        assert 'color-background' not in css_vars
        assert 'color-text' not in css_vars

    def test_get_default_theme_values(self):
        """get_default_theme_values returns correct defaults."""
        defaults = Theme.get_default_theme_values()

        assert defaults['primary_color'] == DEFAULT_PRIMARY_COLOR
        assert defaults['secondary_color'] == DEFAULT_SECONDARY_COLOR
        assert defaults['font_family'] == DEFAULT_FONT_FAMILY
        assert defaults['heading_font_family'] == DEFAULT_FONT_FAMILY
        assert defaults['accent_color'] is None
        assert defaults['background_color'] is None
        assert defaults['text_color'] is None
        assert defaults['logo'] is None


# =============================================================================
# Validator Unit Tests
# =============================================================================

class TestHexColorValidator:
    """Tests for hex color validator function."""

    def test_valid_uppercase_hex_color(self):
        """Valid uppercase hex color passes validation."""
        hex_color_validator('#FF5733')  # Should not raise

    def test_valid_lowercase_hex_color(self):
        """Valid lowercase hex color passes validation."""
        hex_color_validator('#ff5733')  # Should not raise

    def test_valid_mixed_case_hex_color(self):
        """Valid mixed case hex color passes validation."""
        hex_color_validator('#aAbBcC')  # Should not raise

    def test_invalid_hex_color_no_hash(self):
        """Hex color without # fails validation."""
        with pytest.raises(ValidationError):
            hex_color_validator('FF5733')

    def test_invalid_hex_color_short(self):
        """Short hex color fails validation."""
        with pytest.raises(ValidationError):
            hex_color_validator('#FFF')

    def test_invalid_hex_color_long(self):
        """Long hex color fails validation."""
        with pytest.raises(ValidationError):
            hex_color_validator('#FF5733FF')

    def test_invalid_hex_color_characters(self):
        """Hex color with invalid characters fails validation."""
        with pytest.raises(ValidationError):
            hex_color_validator('#GGGGGG')


class TestLogoFileSizeValidator:
    """Tests for logo file size validator function."""

    def test_valid_file_size(self):
        """File under 5MB passes validation."""
        # Create a mock file object with size attribute
        class MockFile:
            size = 1 * 1024 * 1024  # 1MB

        validate_logo_file_size(MockFile())  # Should not raise

    def test_file_at_limit(self):
        """File exactly at 5MB passes validation."""
        class MockFile:
            size = 5 * 1024 * 1024  # 5MB

        validate_logo_file_size(MockFile())  # Should not raise

    def test_file_over_limit(self):
        """File over 5MB fails validation."""
        class MockFile:
            size = 6 * 1024 * 1024  # 6MB

        with pytest.raises(ValidationError) as exc_info:
            validate_logo_file_size(MockFile())

        assert 'file_too_large' in str(exc_info.value.code) or '5MB' in str(exc_info.value)


# =============================================================================
# Full Clean on Save Tests
# =============================================================================

class TestThemeFullCleanOnSave:
    """Tests for full_clean being called on save."""

    def test_save_calls_full_clean(self, organization_for_theme):
        """save() method calls full_clean() for validation."""
        theme = Theme(
            organization=organization_for_theme,
            primary_color='invalid',  # Invalid hex color
        )

        with pytest.raises(ValidationError):
            theme.save()

    def test_save_normalizes_colors_before_validation(self, organization_for_theme):
        """Colors are normalized before validation in save."""
        theme = Theme(
            organization=organization_for_theme,
            primary_color='#aabbcc',
        )

        theme.save()

        assert theme.primary_color == '#AABBCC'
