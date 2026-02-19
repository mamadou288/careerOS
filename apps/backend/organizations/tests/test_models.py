"""
Organization model tests.

This module tests the Organization model including:
- Model creation and field validation
- Unique constraint enforcement
- Code normalization (uppercase and strip)
- String representation
- Meta class configuration
- Inherited TimeStampedModel fields
"""

import pytest
import uuid
from datetime import datetime
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from organizations.models import Organization


pytestmark = pytest.mark.django_db


class TestOrganizationCreation:
    """Tests for basic organization creation."""

    def test_create_organization_with_required_fields(self):
        """Organization can be created with required fields only."""
        org = Organization.objects.create(
            name='Test Organization',
            code='TESTORG',
        )

        assert org.pk is not None
        assert org.name == 'Test Organization'
        assert org.code == 'TESTORG'

    def test_create_organization_all_fields(self):
        """Organization can be created with all fields specified."""
        org = Organization.objects.create(
            name='Full Organization',
            code='FULLORG',
            is_active=False,
            language='EN',
        )

        assert org.name == 'Full Organization'
        assert org.code == 'FULLORG'
        assert org.is_active is False
        assert org.language == 'EN'

    def test_organization_has_uuid_primary_key(self):
        """Organization uses UUID as primary key."""
        org = Organization.objects.create(
            name='UUID Organization',
            code='UUIDORG',
        )

        assert isinstance(org.id, uuid.UUID)
        assert org.pk == org.id


class TestOrganizationDefaults:
    """Tests for organization default values."""

    def test_is_active_defaults_to_true(self):
        """is_active field defaults to True."""
        org = Organization.objects.create(
            name='Default Active Org',
            code='DEFACTORG',
        )

        assert org.is_active is True

    def test_language_defaults_to_fr(self):
        """language field defaults to 'FR'."""
        org = Organization.objects.create(
            name='Default Language Org',
            code='DEFLANGORG',
        )

        assert org.language == 'FR'


class TestOrganizationCodeNormalization:
    """Tests for code field normalization in clean/save methods."""

    def test_code_is_uppercased_on_save(self):
        """Code is converted to uppercase when saved."""
        org = Organization.objects.create(
            name='Lowercase Code Org',
            code='lowercase',
        )

        assert org.code == 'LOWERCASE'

    def test_code_is_stripped_on_save(self):
        """Code is stripped of whitespace when saved."""
        org = Organization.objects.create(
            name='Whitespace Code Org',
            code='  SPACEDCODE  ',
        )

        assert org.code == 'SPACEDCODE'

    def test_code_mixed_case_and_whitespace(self):
        """Code with mixed case and whitespace is normalized."""
        org = Organization.objects.create(
            name='Mixed Code Org',
            code='  MixEd CaSe  ',
        )

        # Code is uppercased and stripped but internal spaces remain
        assert org.code == 'MIXED CASE'

    def test_code_normalization_on_update(self):
        """Code normalization also applies when updating."""
        org = Organization.objects.create(
            name='Update Org',
            code='INITIALCODE',
        )

        org.code = '  newcode  '
        org.save()

        org.refresh_from_db()
        assert org.code == 'NEWCODE'


class TestOrganizationUniqueConstraints:
    """Tests for unique constraint enforcement."""

    def test_name_must_be_unique(self):
        """Organization name must be unique."""
        Organization.objects.create(
            name='Unique Name Org',
            code='UNIQUENAME1',
        )

        with pytest.raises(IntegrityError):
            Organization.objects.create(
                name='Unique Name Org',
                code='UNIQUENAME2',
            )

    def test_code_must_be_unique(self):
        """Organization code must be unique."""
        Organization.objects.create(
            name='First Org',
            code='UNIQUECODE',
        )

        with pytest.raises(IntegrityError):
            Organization.objects.create(
                name='Second Org',
                code='UNIQUECODE',
            )

    def test_code_uniqueness_is_case_insensitive_after_normalization(self):
        """Code uniqueness check applies after normalization to uppercase."""
        Organization.objects.create(
            name='Original Org',
            code='TESTCODE',
        )

        # Lowercase version should conflict after normalization
        with pytest.raises(IntegrityError):
            Organization.objects.create(
                name='Duplicate Code Org',
                code='testcode',
            )


class TestOrganizationStringRepresentation:
    """Tests for string representation."""

    def test_str_returns_name(self):
        """__str__ returns the organization name."""
        org = Organization.objects.create(
            name='String Repr Org',
            code='STRREPRORG',
        )

        assert str(org) == 'String Repr Org'

    def test_str_with_special_characters(self):
        """__str__ works with special characters in name."""
        org = Organization.objects.create(
            name="Organisation d'Exemple",
            code='FRENCHORG',
        )

        assert str(org) == "Organisation d'Exemple"


class TestOrganizationLanguageChoices:
    """Tests for language field choices."""

    def test_can_set_language_to_en(self):
        """Language can be set to 'EN' (English)."""
        org = Organization.objects.create(
            name='English Org',
            code='ENORG',
            language='EN',
        )

        assert org.language == 'EN'

    def test_can_set_language_to_fr(self):
        """Language can be set to 'FR' (French)."""
        org = Organization.objects.create(
            name='French Org',
            code='FRORG',
            language='FR',
        )

        assert org.language == 'FR'

    def test_invalid_language_raises_validation_error(self):
        """Invalid language choice raises ValidationError."""
        org = Organization(
            name='Invalid Lang Org',
            code='INVALIDLANG',
            language='XX',
        )

        with pytest.raises(ValidationError) as exc_info:
            org.full_clean()

        assert 'language' in str(exc_info.value)


class TestOrganizationTimestamps:
    """Tests for inherited TimeStampedModel fields."""

    def test_created_at_is_set_on_create(self):
        """created_at timestamp is set when organization is created."""
        org = Organization.objects.create(
            name='Timestamp Org',
            code='TIMESTAMPORG',
        )

        assert org.created_at is not None
        assert isinstance(org.created_at, datetime)

    def test_updated_at_is_set_on_create(self):
        """updated_at timestamp is set when organization is created."""
        org = Organization.objects.create(
            name='Updated At Org',
            code='UPDATEDATORG',
        )

        assert org.updated_at is not None
        assert isinstance(org.updated_at, datetime)

    def test_updated_at_changes_on_save(self):
        """updated_at timestamp changes when organization is updated."""
        org = Organization.objects.create(
            name='Update Test Org',
            code='UPDATETESTORG',
        )

        original_updated_at = org.updated_at

        org.name = 'Updated Name'
        org.save()

        # Refresh from database to get updated timestamp
        org.refresh_from_db()
        assert org.updated_at >= original_updated_at


class TestOrganizationMetaConfiguration:
    """Tests for Meta class configuration."""

    def test_ordering_by_name(self):
        """Organizations are ordered by name."""
        # Create organizations in non-alphabetical order
        Organization.objects.create(name='Zebra Org', code='ZEBRAORG')
        Organization.objects.create(name='Alpha Org', code='ALPHAORG')
        Organization.objects.create(name='Middle Org', code='MIDDLEORG')

        orgs = list(Organization.objects.values_list('name', flat=True))

        assert orgs == ['Alpha Org', 'Middle Org', 'Zebra Org']

    def test_verbose_name(self):
        """Model has correct verbose_name."""
        assert Organization._meta.verbose_name == 'Organization'

    def test_verbose_name_plural(self):
        """Model has correct verbose_name_plural."""
        assert Organization._meta.verbose_name_plural == 'Organizations'


class TestOrganizationFieldValidation:
    """Tests for field-level validation."""

    def test_name_max_length(self):
        """Name field enforces max_length of 255."""
        long_name = 'A' * 256

        org = Organization(
            name=long_name,
            code='LONGNAMEORG',
        )

        with pytest.raises(ValidationError) as exc_info:
            org.full_clean()

        assert 'name' in str(exc_info.value)

    def test_code_max_length(self):
        """Code field enforces max_length of 50."""
        long_code = 'A' * 51

        org = Organization(
            name='Long Code Org',
            code=long_code,
        )

        with pytest.raises(ValidationError) as exc_info:
            org.full_clean()

        assert 'code' in str(exc_info.value)

    def test_name_cannot_be_empty(self):
        """Name field cannot be empty."""
        org = Organization(
            name='',
            code='EMPTYNAMEORG',
        )

        with pytest.raises(ValidationError) as exc_info:
            org.full_clean()

        assert 'name' in str(exc_info.value)

    def test_code_cannot_be_empty(self):
        """Code field cannot be empty."""
        org = Organization(
            name='Empty Code Org',
            code='',
        )

        with pytest.raises(ValidationError) as exc_info:
            org.full_clean()

        assert 'code' in str(exc_info.value)


class TestOrganizationQueries:
    """Tests for common query patterns."""

    def test_filter_by_active_status(self, multiple_organizations):
        """Can filter organizations by is_active status."""
        active_orgs = Organization.objects.filter(is_active=True)
        inactive_orgs = Organization.objects.filter(is_active=False)

        assert active_orgs.count() == 3  # 0, 2, 4 are active
        assert inactive_orgs.count() == 2  # 1, 3 are inactive

    def test_filter_by_language(self, multiple_organizations):
        """Can filter organizations by language."""
        en_orgs = Organization.objects.filter(language='EN')
        fr_orgs = Organization.objects.filter(language='FR')

        assert en_orgs.count() == 3  # 0, 1, 2 have EN
        assert fr_orgs.count() == 2  # 3, 4 have FR

    def test_get_by_code(self, organization_factory):
        """Can retrieve organization by code."""
        org = organization_factory(code='FINDME')

        found_org = Organization.objects.get(code='FINDME')

        assert found_org.id == org.id


class TestOrganizationFullCleanOnSave:
    """Tests for full_clean being called on save."""

    def test_save_calls_full_clean(self):
        """save() method calls full_clean() for validation."""
        org = Organization(
            name='',  # Invalid: empty name
            code='INVALIDORG',
        )

        with pytest.raises(ValidationError):
            org.save()

    def test_save_normalizes_code_before_validation(self):
        """Code is normalized before validation in save."""
        org = Organization(
            name='Normalize Test Org',
            code='   normalizedcode   ',
        )

        org.save()

        assert org.code == 'NORMALIZEDCODE'
