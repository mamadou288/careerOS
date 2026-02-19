"""
Tests for organizations serializers.

This module tests the organization-related serializers including:
- OrganizationSerializer
"""

import pytest
from django.utils import timezone

from organizations.models import Organization
from organizations.serializers import OrganizationSerializer


# =============================================================================
# OrganizationSerializer Tests
# =============================================================================

class TestOrganizationSerializer:
    """Tests for the OrganizationSerializer."""

    def test_serialize_organization(self, organization):
        """Test serializing an organization instance."""
        serializer = OrganizationSerializer(organization)
        data = serializer.data

        assert data['id'] == str(organization.id)
        assert data['name'] == organization.name
        assert data['code'] == organization.code
        assert data['is_active'] == organization.is_active
        assert data['language'] == organization.language
        assert 'created_at' in data
        assert 'updated_at' in data

    def test_serializer_fields(self):
        """Test that OrganizationSerializer has the correct fields."""
        serializer = OrganizationSerializer()
        expected_fields = {
            'id', 'name', 'code', 'is_active',
            'language', 'created_at', 'updated_at'
        }
        assert set(serializer.fields.keys()) == expected_fields

    def test_read_only_fields(self):
        """Test that read-only fields are not writable."""
        serializer = OrganizationSerializer()
        read_only_fields = serializer.Meta.read_only_fields

        assert 'id' in read_only_fields
        assert 'created_at' in read_only_fields
        assert 'updated_at' in read_only_fields

    def test_deserialize_valid_data(self, db):
        """Test deserializing valid organization data."""
        data = {
            'name': 'New Organization',
            'code': 'NEWORG',
            'is_active': True,
            'language': 'EN',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['name'] == 'New Organization'
        assert serializer.validated_data['code'] == 'NEWORG'
        assert serializer.validated_data['is_active'] is True
        assert serializer.validated_data['language'] == 'EN'

    def test_deserialize_minimal_data(self, db):
        """Test deserializing with only required fields."""
        data = {
            'name': 'Minimal Organization',
            'code': 'MINORG',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['name'] == 'Minimal Organization'
        assert serializer.validated_data['code'] == 'MINORG'

    def test_create_organization(self, db):
        """Test creating an organization through the serializer."""
        data = {
            'name': 'Created Organization',
            'code': 'CREATEDORG',
            'is_active': True,
            'language': 'FR',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        organization = serializer.save()
        assert organization.pk is not None
        assert organization.name == 'Created Organization'
        assert organization.code == 'CREATEDORG'
        assert organization.is_active is True
        assert organization.language == 'FR'

    def test_update_organization(self, organization):
        """Test updating an organization through the serializer."""
        data = {
            'name': 'Updated Organization',
            'code': 'UPDORG',
            'is_active': False,
            'language': 'EN',
        }
        serializer = OrganizationSerializer(organization, data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_org = serializer.save()
        assert updated_org.name == 'Updated Organization'
        assert updated_org.code == 'UPDORG'
        assert updated_org.is_active is False
        assert updated_org.language == 'EN'

    def test_partial_update_organization(self, organization):
        """Test partial update of an organization."""
        original_name = organization.name
        data = {
            'is_active': False,
        }
        serializer = OrganizationSerializer(
            organization, data=data, partial=True
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_org = serializer.save()
        assert updated_org.name == original_name  # Unchanged
        assert updated_org.is_active is False  # Changed

    def test_serialize_active_organization(self, organization):
        """Test serializing an active organization."""
        organization.is_active = True
        organization.save()

        serializer = OrganizationSerializer(organization)
        data = serializer.data

        assert data['is_active'] is True

    def test_serialize_inactive_organization(self, inactive_organization):
        """Test serializing an inactive organization."""
        serializer = OrganizationSerializer(inactive_organization)
        data = serializer.data

        assert data['is_active'] is False


# =============================================================================
# OrganizationSerializer Language Tests
# =============================================================================

class TestOrganizationSerializerLanguage:
    """Tests for language handling in OrganizationSerializer."""

    def test_serialize_english_language(self, organization_with_language_en):
        """Test serializing an organization with English language."""
        serializer = OrganizationSerializer(organization_with_language_en)
        data = serializer.data

        assert data['language'] == 'EN'

    def test_serialize_french_language(self, organization_with_language_fr):
        """Test serializing an organization with French language."""
        serializer = OrganizationSerializer(organization_with_language_fr)
        data = serializer.data

        assert data['language'] == 'FR'

    def test_deserialize_valid_language_en(self, db):
        """Test deserializing with English language."""
        data = {
            'name': 'English Org',
            'code': 'ENGTEST',
            'language': 'EN',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['language'] == 'EN'

    def test_deserialize_valid_language_fr(self, db):
        """Test deserializing with French language."""
        data = {
            'name': 'French Org',
            'code': 'FRTEST',
            'language': 'FR',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"
        assert serializer.validated_data['language'] == 'FR'

    def test_deserialize_invalid_language(self, db):
        """Test that invalid language codes are rejected."""
        data = {
            'name': 'Invalid Lang Org',
            'code': 'INVLANG',
            'language': 'XX',  # Invalid language code
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'language' in serializer.errors


# =============================================================================
# OrganizationSerializer Validation Tests
# =============================================================================

class TestOrganizationSerializerValidation:
    """Tests for validation in OrganizationSerializer."""

    def test_name_required(self, db):
        """Test that name field is required."""
        data = {
            'code': 'NONAME',
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'name' in serializer.errors

    def test_code_required(self, db):
        """Test that code field is required."""
        data = {
            'name': 'No Code Organization',
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'code' in serializer.errors

    def test_name_max_length(self, db):
        """Test that name field respects max_length."""
        data = {
            'name': 'x' * 256,  # Exceeds max_length of 255
            'code': 'LONGNAME',
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'name' in serializer.errors

    def test_code_max_length(self, db):
        """Test that code field respects max_length."""
        data = {
            'name': 'Long Code Organization',
            'code': 'x' * 51,  # Exceeds max_length of 50
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'code' in serializer.errors

    def test_empty_name_rejected(self, db):
        """Test that empty name is rejected."""
        data = {
            'name': '',
            'code': 'EMPTYNAME',
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'name' in serializer.errors

    def test_empty_code_rejected(self, db):
        """Test that empty code is rejected."""
        data = {
            'name': 'Empty Code Organization',
            'code': '',
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'code' in serializer.errors


# =============================================================================
# OrganizationSerializer Uniqueness Tests
# =============================================================================

class TestOrganizationSerializerUniqueness:
    """Tests for uniqueness constraints in OrganizationSerializer."""

    def test_duplicate_name_rejected(self, organization, db):
        """Test that duplicate organization names are rejected."""
        data = {
            'name': organization.name,  # Same name as existing org
            'code': 'DUPNAME',
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'name' in serializer.errors

    def test_duplicate_code_rejected(self, organization, db):
        """Test that duplicate organization codes are rejected."""
        data = {
            'name': 'Different Name',
            'code': organization.code,  # Same code as existing org
        }
        serializer = OrganizationSerializer(data=data)
        assert not serializer.is_valid()
        assert 'code' in serializer.errors

    def test_update_with_same_values_allowed(self, organization):
        """Test that updating an org with its own values is allowed."""
        data = {
            'name': organization.name,
            'code': organization.code,
            'is_active': organization.is_active,
            'language': organization.language,
        }
        serializer = OrganizationSerializer(organization, data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"


# =============================================================================
# OrganizationSerializer Multiple Organizations Tests
# =============================================================================

class TestOrganizationSerializerMultiple:
    """Tests for serializing multiple organizations."""

    def test_serialize_multiple_organizations(self, multiple_organizations):
        """Test serializing a list of organizations."""
        serializer = OrganizationSerializer(multiple_organizations, many=True)
        data = serializer.data

        assert len(data) == 5
        for i, org_data in enumerate(data):
            assert org_data['name'] == f'Organization {i}'
            assert org_data['code'] == f'ORG{i}'
            assert org_data['is_active'] == (i % 2 == 0)

    def test_serialize_filtered_organizations(self, db, organization_factory):
        """Test serializing a filtered queryset of organizations."""
        # Create organizations with different statuses
        active_orgs = [
            organization_factory(
                name=f'Active Org {i}',
                code=f'ACTIVE{i}',
                is_active=True
            )
            for i in range(3)
        ]
        organization_factory(name='Inactive Org', code='INACTIVE', is_active=False)

        # Serialize only active organizations
        active_qs = Organization.objects.filter(is_active=True)
        serializer = OrganizationSerializer(active_qs, many=True)
        data = serializer.data

        assert len(data) >= 3
        for org_data in data:
            assert org_data['is_active'] is True


# =============================================================================
# OrganizationSerializer Timestamp Tests
# =============================================================================

class TestOrganizationSerializerTimestamps:
    """Tests for timestamp handling in OrganizationSerializer."""

    def test_created_at_is_serialized(self, organization):
        """Test that created_at is included in serialized data."""
        serializer = OrganizationSerializer(organization)
        data = serializer.data

        assert 'created_at' in data
        assert data['created_at'] is not None

    def test_updated_at_is_serialized(self, organization):
        """Test that updated_at is included in serialized data."""
        serializer = OrganizationSerializer(organization)
        data = serializer.data

        assert 'updated_at' in data
        assert data['updated_at'] is not None

    def test_created_at_is_read_only(self, organization):
        """Test that created_at cannot be modified through serializer."""
        original_created_at = organization.created_at
        data = {
            'name': organization.name,
            'code': organization.code,
            'created_at': '2000-01-01T00:00:00Z',  # Try to change it
        }
        serializer = OrganizationSerializer(organization, data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_org = serializer.save()
        assert updated_org.created_at == original_created_at

    def test_updated_at_is_read_only(self, organization):
        """Test that updated_at cannot be set explicitly through serializer."""
        data = {
            'name': organization.name,
            'code': organization.code,
            'updated_at': '2000-01-01T00:00:00Z',  # Try to set it
        }
        serializer = OrganizationSerializer(organization, data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        # updated_at should be auto-updated by the model
        updated_org = serializer.save()
        assert updated_org.updated_at is not None


# =============================================================================
# OrganizationSerializer Edge Cases
# =============================================================================

class TestOrganizationSerializerEdgeCases:
    """Tests for edge cases in OrganizationSerializer."""

    def test_name_with_special_characters(self, db):
        """Test that special characters in name are handled correctly."""
        data = {
            'name': "Organization & Partners (Acme's)",
            'code': 'SPECIAL',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        org = serializer.save()
        assert org.name == "Organization & Partners (Acme's)"

    def test_name_with_unicode(self, db):
        """Test that unicode characters in name are handled correctly."""
        data = {
            'name': 'Organisation Française',
            'code': 'UNICODE',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        org = serializer.save()
        assert org.name == 'Organisation Française'

    def test_code_with_lowercase_converted(self, db):
        """Test that lowercase codes are handled (model converts to uppercase)."""
        data = {
            'name': 'Lowercase Code Org',
            'code': 'lowercase',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        org = serializer.save()
        # Model should convert code to uppercase
        assert org.code == 'LOWERCASE'

    def test_whitespace_in_name(self, db):
        """Test that whitespace in name is preserved."""
        data = {
            'name': '  Organization Name  ',
            'code': 'WHITESPACE',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_serializer_context(self, organization):
        """Test that serializer accepts context."""
        context = {'request': None, 'view': None}
        serializer = OrganizationSerializer(organization, context=context)
        data = serializer.data

        assert data['id'] == str(organization.id)

    def test_is_active_default(self, db):
        """Test the default value for is_active when not provided."""
        data = {
            'name': 'Default Active Org',
            'code': 'DEFACTIVE',
        }
        serializer = OrganizationSerializer(data=data)
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        org = serializer.save()
        # Default from model should be True
        assert org.is_active is True
