"""
Tests for files app serializers.

This module tests the file-related serializers including:
- FileAttachmentListSerializer
- FileAttachmentDetailSerializer
- FileAttachmentCreateSerializer
- FileAttachmentUpdateSerializer
- BulkFileAttachmentCreateSerializer
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.test import APIRequestFactory

from files.models import FileAttachment, detect_file_type, FileType
from files.serializers.file import (
    FileAttachmentListSerializer,
    FileAttachmentDetailSerializer,
    FileAttachmentCreateSerializer,
    FileAttachmentUpdateSerializer,
    BulkFileAttachmentCreateSerializer,
)
from organizations.models import Organization


pytestmark = pytest.mark.django_db


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def request_factory():
    """Returns a DRF APIRequestFactory for creating mock requests."""
    return APIRequestFactory()


@pytest.fixture
def mock_request(request_factory, user):
    """Returns a mock request with an authenticated user."""
    request = request_factory.post('/')
    request.user = user
    return request


@pytest.fixture
def content_type_for_organization(db):
    """Returns the ContentType for Organization model."""
    return ContentType.objects.get_for_model(Organization)


# =============================================================================
# FileAttachmentListSerializer Tests
# =============================================================================

class TestFileAttachmentListSerializer:
    """Tests for the FileAttachmentListSerializer."""

    def test_serialize_file_attachment(self, file_attachment):
        """Test serializing a file attachment instance."""
        serializer = FileAttachmentListSerializer(file_attachment)
        data = serializer.data

        assert data['id'] == str(file_attachment.id)
        assert data['name'] == file_attachment.name
        assert data['is_active'] == file_attachment.is_active
        assert 'organization' in data
        assert 'created_at' in data
        assert 'updated_at' in data

    def test_serializer_includes_organization_name(self, file_attachment):
        """Test that organization name is included."""
        serializer = FileAttachmentListSerializer(file_attachment)
        data = serializer.data

        assert 'organization_name' in data
        assert data['organization_name'] == file_attachment.organization.name

    def test_serializer_includes_content_type_name(self, file_attachment):
        """Test that content type model name is included."""
        serializer = FileAttachmentListSerializer(file_attachment)
        data = serializer.data

        assert 'content_type_name' in data
        # ContentType name is the model name in lowercase
        assert data['content_type_name'] is not None

    def test_serializer_includes_file_type(self, file_attachment):
        """Test that file type is computed from file extension."""
        serializer = FileAttachmentListSerializer(file_attachment)
        data = serializer.data

        assert 'file_type' in data
        # PDF file should return 'pdf' file type
        assert data['file_type'] == FileType.PDF

    def test_serializer_includes_file_size(self, file_attachment):
        """Test that file size is included."""
        serializer = FileAttachmentListSerializer(file_attachment)
        data = serializer.data

        assert 'file_size' in data
        # File should have a size
        assert data['file_size'] is not None
        assert data['file_size'] > 0

    def test_serializer_includes_file_url(self, file_attachment):
        """Test that file URL is included."""
        serializer = FileAttachmentListSerializer(file_attachment)
        data = serializer.data

        assert 'file_url' in data
        assert data['file_url'] is not None

    def test_serializer_handles_null_file_path(self, db, organization, user, content_type_for_organization):
        """Test serializer handles file attachment without file path."""
        attachment = FileAttachment.objects.create(
            name='no_file.pdf',
            file_path=None,
            organization=organization,
            content_type=content_type_for_organization,
            object_id=organization.pk,
            created_by=user,
        )

        serializer = FileAttachmentListSerializer(attachment)
        data = serializer.data

        assert data['file_type'] is None
        assert data['file_size'] is None
        assert data['file_url'] is None

    def test_list_serializer_fields(self):
        """Test that FileAttachmentListSerializer has the correct fields."""
        serializer = FileAttachmentListSerializer()
        expected_fields = {
            'id', 'name', 'file_path', 'is_active',
            'organization', 'organization_name',
            'content_type', 'content_type_name', 'object_id',
            'file_type', 'file_size', 'file_url',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        }
        assert set(serializer.fields.keys()) == expected_fields

    def test_list_serializer_read_only_fields(self):
        """Test that read-only fields are correctly defined."""
        serializer = FileAttachmentListSerializer()
        read_only_fields = serializer.Meta.read_only_fields

        assert 'id' in read_only_fields
        assert 'organization' in read_only_fields
        assert 'content_type' in read_only_fields
        assert 'object_id' in read_only_fields
        assert 'created_at' in read_only_fields
        assert 'updated_at' in read_only_fields

    def test_serialize_multiple_attachments(self, multiple_file_attachments):
        """Test serializing multiple file attachments."""
        serializer = FileAttachmentListSerializer(
            multiple_file_attachments, many=True
        )
        data = serializer.data

        assert len(data) == 5
        for attachment_data in data:
            assert 'id' in attachment_data
            assert 'name' in attachment_data


# =============================================================================
# FileAttachmentDetailSerializer Tests
# =============================================================================

class TestFileAttachmentDetailSerializer:
    """Tests for the FileAttachmentDetailSerializer."""

    def test_serialize_file_attachment(self, file_attachment):
        """Test serializing a file attachment with full details."""
        serializer = FileAttachmentDetailSerializer(file_attachment)
        data = serializer.data

        assert data['id'] == str(file_attachment.id)
        assert data['name'] == file_attachment.name
        assert data['is_active'] == file_attachment.is_active

    def test_serializer_includes_organization_details(self, file_attachment):
        """Test that organization name and code are included."""
        serializer = FileAttachmentDetailSerializer(file_attachment)
        data = serializer.data

        assert 'organization_name' in data
        assert 'organization_code' in data
        assert data['organization_name'] == file_attachment.organization.name
        assert data['organization_code'] == file_attachment.organization.code

    def test_serializer_includes_creator_email(self, file_attachment):
        """Test that created_by email is included."""
        serializer = FileAttachmentDetailSerializer(file_attachment)
        data = serializer.data

        assert 'created_by_email' in data
        if file_attachment.created_by:
            assert data['created_by_email'] == file_attachment.created_by.email

    def test_serializer_includes_updater_email(self, db, file_attachment, user):
        """Test that updated_by email is included when set."""
        file_attachment.updated_by = user
        file_attachment.save()

        serializer = FileAttachmentDetailSerializer(file_attachment)
        data = serializer.data

        assert 'updated_by_email' in data
        assert data['updated_by_email'] == user.email

    def test_serializer_handles_null_created_by(
        self, db, organization, content_type_for_organization
    ):
        """Test serializer handles attachment without created_by."""
        attachment = FileAttachment.objects.create(
            name='anonymous.pdf',
            organization=organization,
            content_type=content_type_for_organization,
            object_id=organization.pk,
            created_by=None,
        )

        serializer = FileAttachmentDetailSerializer(attachment)
        data = serializer.data

        assert data['created_by'] is None
        assert data['created_by_email'] is None

    def test_detail_serializer_fields(self):
        """Test that FileAttachmentDetailSerializer has all expected fields."""
        serializer = FileAttachmentDetailSerializer()
        expected_fields = {
            'id', 'name', 'file_path', 'is_active',
            'organization', 'organization_name', 'organization_code',
            'content_type', 'content_type_name', 'object_id',
            'file_type', 'file_size', 'file_url',
            'created_at', 'updated_at',
            'created_by', 'created_by_email',
            'updated_by', 'updated_by_email'
        }
        assert set(serializer.fields.keys()) == expected_fields

    def test_get_file_type_with_different_extensions(
        self, db, file_attachment_factory
    ):
        """Test file type detection for various file extensions."""
        test_cases = [
            ('document.pdf', FileType.PDF),
            ('image.jpg', FileType.IMAGE),
            ('image.png', FileType.IMAGE),
            ('doc.docx', FileType.WORD),
            ('sheet.xlsx', FileType.EXCEL),
            ('text.txt', FileType.TEXT),
            ('unknown.xyz', FileType.OTHER),
        ]

        for filename, expected_type in test_cases:
            mock_file = SimpleUploadedFile(
                name=filename,
                content=b'test content',
                content_type='application/octet-stream'
            )
            attachment = file_attachment_factory(
                name=filename,
                file_path=mock_file
            )

            serializer = FileAttachmentDetailSerializer(attachment)
            data = serializer.data

            assert data['file_type'] == expected_type, \
                f"Expected {expected_type} for {filename}, got {data['file_type']}"


# =============================================================================
# FileAttachmentCreateSerializer Tests
# =============================================================================

class TestFileAttachmentCreateSerializer:
    """Tests for the FileAttachmentCreateSerializer."""

    def test_create_serializer_fields(self):
        """Test that FileAttachmentCreateSerializer has the correct fields."""
        serializer = FileAttachmentCreateSerializer()
        expected_fields = {'name', 'file_path', 'is_active', 'content_type', 'object_id'}
        assert set(serializer.fields.keys()) == expected_fields

    def test_file_path_is_required(self):
        """Test that file_path field is required."""
        serializer = FileAttachmentCreateSerializer()
        assert serializer.fields['file_path'].required is True

    def test_content_type_is_required(self):
        """Test that content_type field is required."""
        serializer = FileAttachmentCreateSerializer()
        assert serializer.fields['content_type'].required is True

    def test_object_id_is_required(self):
        """Test that object_id field is required."""
        serializer = FileAttachmentCreateSerializer()
        assert serializer.fields['object_id'].required is True

    def test_validate_file_path_accepts_valid_extensions(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test that valid file extensions are accepted."""
        data = {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_validate_file_path_rejects_forbidden_extensions(
        self, mock_request, organization, content_type_for_organization, mock_executable_file
    ):
        """Test that forbidden file extensions are rejected."""
        data = {
            'name': 'malicious.exe',
            'file_path': mock_executable_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert not serializer.is_valid()
        assert 'file_path' in serializer.errors

    def test_validate_file_path_rejects_script_files(
        self, mock_request, organization, content_type_for_organization, mock_script_file
    ):
        """Test that script files are rejected."""
        data = {
            'name': 'script.js',
            'file_path': mock_script_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert not serializer.is_valid()
        assert 'file_path' in serializer.errors

    def test_validate_checks_object_exists(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test that validation fails if object_id doesn't exist."""
        import uuid
        fake_uuid = str(uuid.uuid4())

        data = {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': fake_uuid,  # Non-existent organization ID
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert not serializer.is_valid()
        assert 'object_id' in serializer.errors

    def test_validate_checks_organization_match(
        self, mock_request, organization, other_organization,
        content_type_for_organization, mock_pdf_file
    ):
        """Test that validation fails if object belongs to different organization."""
        data = {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(other_organization.pk),  # Different organization
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert not serializer.is_valid()
        assert 'object_id' in serializer.errors

    def test_create_sets_organization_from_context(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test that create method sets organization from context."""
        data = {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        attachment = serializer.save()
        assert attachment.organization == organization

    def test_create_sets_created_by_from_request(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file, user
    ):
        """Test that create method sets created_by from request user."""
        data = {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        attachment = serializer.save()
        assert attachment.created_by == user

    def test_create_auto_detects_name_from_file(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test that name is auto-detected from file if not provided."""
        data = {
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        attachment = serializer.save()
        assert attachment.name == 'test_document.pdf'

    def test_create_requires_organization_context(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test that create fails without organization context."""
        data = {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request}  # No organization
        )
        # Validation passes but create should fail
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        with pytest.raises(DRFValidationError) as exc_info:
            serializer.save()
        assert 'organization' in str(exc_info.value)

    def test_validate_handles_invalid_content_type(
        self, mock_request, organization, mock_pdf_file
    ):
        """Test that invalid content type ID is rejected."""
        data = {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': 99999,  # Non-existent content type
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert not serializer.is_valid()
        assert 'content_type' in serializer.errors


# =============================================================================
# FileAttachmentUpdateSerializer Tests
# =============================================================================

class TestFileAttachmentUpdateSerializer:
    """Tests for the FileAttachmentUpdateSerializer."""

    def test_update_serializer_fields(self):
        """Test that FileAttachmentUpdateSerializer has the correct fields."""
        serializer = FileAttachmentUpdateSerializer()
        expected_fields = {'name', 'file_path', 'is_active'}
        assert set(serializer.fields.keys()) == expected_fields

    def test_file_path_is_optional(self):
        """Test that file_path field is optional for updates."""
        serializer = FileAttachmentUpdateSerializer()
        assert serializer.fields['file_path'].required is False
        assert serializer.fields['file_path'].allow_null is True

    def test_update_name_only(self, file_attachment, mock_request):
        """Test updating only the name field."""
        data = {'name': 'updated_name.pdf'}
        serializer = FileAttachmentUpdateSerializer(
            instance=file_attachment,
            data=data,
            partial=True,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_attachment = serializer.save()
        assert updated_attachment.name == 'updated_name.pdf'

    def test_update_is_active(self, file_attachment, mock_request):
        """Test updating the is_active field."""
        assert file_attachment.is_active is True

        data = {'is_active': False}
        serializer = FileAttachmentUpdateSerializer(
            instance=file_attachment,
            data=data,
            partial=True,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_attachment = serializer.save()
        assert updated_attachment.is_active is False

    def test_update_file_path(self, file_attachment, mock_request, mock_image_file):
        """Test updating the file_path with a new file."""
        original_file_name = file_attachment.name

        data = {
            'name': 'updated_image.jpg',
            'file_path': mock_image_file
        }
        serializer = FileAttachmentUpdateSerializer(
            instance=file_attachment,
            data=data,
            partial=True,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_attachment = serializer.save()
        assert updated_attachment.name == 'updated_image.jpg'
        assert 'test_image.jpg' in updated_attachment.file_path.name

    def test_update_sets_updated_by(self, file_attachment, mock_request, user):
        """Test that update sets updated_by from request user."""
        data = {'name': 'updated_name.pdf'}
        serializer = FileAttachmentUpdateSerializer(
            instance=file_attachment,
            data=data,
            partial=True,
            context={'request': mock_request}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        updated_attachment = serializer.save()
        assert updated_attachment.updated_by == user

    def test_validate_file_path_rejects_forbidden_extensions(
        self, file_attachment, mock_request, mock_executable_file
    ):
        """Test that forbidden file extensions are rejected during update."""
        data = {
            'name': 'malicious.exe',
            'file_path': mock_executable_file
        }
        serializer = FileAttachmentUpdateSerializer(
            instance=file_attachment,
            data=data,
            partial=True,
            context={'request': mock_request}
        )
        assert not serializer.is_valid()
        assert 'file_path' in serializer.errors

    def test_update_preserves_original_values(self, file_attachment, mock_request):
        """Test that partial update preserves non-updated fields."""
        original_name = file_attachment.name
        original_is_active = file_attachment.is_active

        # Only update name
        data = {'name': 'new_name.pdf'}
        serializer = FileAttachmentUpdateSerializer(
            instance=file_attachment,
            data=data,
            partial=True,
            context={'request': mock_request}
        )
        assert serializer.is_valid()
        updated = serializer.save()

        assert updated.name == 'new_name.pdf'
        assert updated.is_active == original_is_active


# =============================================================================
# BulkFileAttachmentCreateSerializer Tests
# =============================================================================

class TestBulkFileAttachmentCreateSerializer:
    """Tests for the BulkFileAttachmentCreateSerializer."""

    def test_bulk_serializer_fields(self):
        """Test that BulkFileAttachmentCreateSerializer has the correct fields."""
        serializer = BulkFileAttachmentCreateSerializer()
        expected_fields = {'files', 'content_type', 'object_id', 'is_active'}
        assert set(serializer.fields.keys()) == expected_fields

    def test_files_is_required(self):
        """Test that files field is required."""
        serializer = BulkFileAttachmentCreateSerializer()
        assert serializer.fields['files'].min_length == 1

    def test_files_has_max_limit(self):
        """Test that files field has a maximum limit."""
        serializer = BulkFileAttachmentCreateSerializer()
        assert serializer.fields['files'].max_length == 100

    def test_validate_files_accepts_valid_extensions(
        self, mock_request, organization, content_type_for_organization,
        mock_pdf_file, mock_image_file
    ):
        """Test that valid file extensions are accepted in bulk upload."""
        data = {
            'files': [mock_pdf_file, mock_image_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = BulkFileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_validate_files_rejects_forbidden_extensions(
        self, mock_request, organization, content_type_for_organization,
        mock_pdf_file, mock_executable_file
    ):
        """Test that forbidden extensions are rejected in bulk upload."""
        data = {
            'files': [mock_pdf_file, mock_executable_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = BulkFileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert not serializer.is_valid()
        assert 'files' in serializer.errors

    def test_validate_checks_object_exists(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test that validation fails if object_id doesn't exist."""
        import uuid
        fake_uuid = str(uuid.uuid4())

        data = {
            'files': [mock_pdf_file],
            'content_type': content_type_for_organization.pk,
            'object_id': fake_uuid,
        }
        serializer = BulkFileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert not serializer.is_valid()
        assert 'object_id' in serializer.errors

    def test_validate_checks_organization_match(
        self, mock_request, organization, other_organization,
        content_type_for_organization, mock_pdf_file
    ):
        """Test that validation fails if object belongs to different organization."""
        data = {
            'files': [mock_pdf_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(other_organization.pk),
        }
        serializer = BulkFileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert not serializer.is_valid()
        assert 'object_id' in serializer.errors

    def test_create_multiple_attachments(
        self, mock_request, organization, content_type_for_organization, user
    ):
        """Test creating multiple file attachments in bulk."""
        files = []
        for i in range(3):
            mock_file = SimpleUploadedFile(
                name=f'document_{i}.pdf',
                content=b'%PDF-1.4 test content',
                content_type='application/pdf'
            )
            files.append(mock_file)

        data = {
            'files': files,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = BulkFileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        attachments = serializer.save()
        assert len(attachments) == 3

        for i, attachment in enumerate(attachments):
            assert attachment.organization == organization
            assert attachment.created_by == user
            assert attachment.is_active is True

    def test_create_sets_is_active_from_data(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test that is_active can be set during bulk creation."""
        data = {
            'files': [mock_pdf_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
            'is_active': False,
        }
        serializer = BulkFileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        attachments = serializer.save()
        assert len(attachments) == 1
        assert attachments[0].is_active is False

    def test_create_requires_organization_context(
        self, mock_request, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test that create fails without organization context."""
        data = {
            'files': [mock_pdf_file],
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = BulkFileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request}  # No organization
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        with pytest.raises(DRFValidationError) as exc_info:
            serializer.save()
        assert 'organization' in str(exc_info.value)

    def test_is_active_defaults_to_true(self):
        """Test that is_active defaults to True."""
        serializer = BulkFileAttachmentCreateSerializer()
        assert serializer.fields['is_active'].default is True


# =============================================================================
# Edge Cases and Integration Tests
# =============================================================================

class TestSerializerEdgeCases:
    """Tests for edge cases and error handling in file serializers."""

    def test_serializer_handles_empty_file_name(
        self, mock_request, organization, content_type_for_organization
    ):
        """Test that empty name is auto-populated from file."""
        mock_file = SimpleUploadedFile(
            name='auto_named_file.pdf',
            content=b'%PDF-1.4 test',
            content_type='application/pdf'
        )
        data = {
            'name': '',  # Empty name
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        attachment = serializer.save()
        assert attachment.name == 'auto_named_file.pdf'

    def test_serializer_handles_special_characters_in_filename(
        self, mock_request, organization, content_type_for_organization
    ):
        """Test that filenames with special characters are handled."""
        mock_file = SimpleUploadedFile(
            name='file with spaces & symbols.pdf',
            content=b'%PDF-1.4 test',
            content_type='application/pdf'
        )
        data = {
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_serializer_handles_unicode_filename(
        self, mock_request, organization, content_type_for_organization
    ):
        """Test that unicode filenames are handled."""
        mock_file = SimpleUploadedFile(
            name='document.pdf',
            content=b'%PDF-1.4 test',
            content_type='application/pdf'
        )
        data = {
            'name': 'documento_con_acentos.pdf',
            'file_path': mock_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': mock_request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

    def test_inactive_attachment_serialization(self, inactive_file_attachment):
        """Test that inactive attachments are serialized correctly."""
        serializer = FileAttachmentListSerializer(inactive_file_attachment)
        data = serializer.data

        assert data['is_active'] is False
        assert data['name'] == inactive_file_attachment.name

    def test_serializer_with_all_file_types(self, file_attachment_factory):
        """Test serializing attachments with various file types."""
        file_configs = [
            ('document.pdf', 'application/pdf'),
            ('image.jpg', 'image/jpeg'),
            ('image.png', 'image/png'),
            ('spreadsheet.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
            ('document.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'),
            ('text.txt', 'text/plain'),
        ]

        for filename, content_type_str in file_configs:
            mock_file = SimpleUploadedFile(
                name=filename,
                content=b'test content',
                content_type=content_type_str
            )
            attachment = file_attachment_factory(
                name=filename,
                file_path=mock_file
            )

            serializer = FileAttachmentListSerializer(attachment)
            data = serializer.data

            assert data['name'] == filename
            assert data['file_type'] is not None

    def test_create_serializer_with_anonymous_request(
        self, request_factory, organization, content_type_for_organization, mock_pdf_file
    ):
        """Test create serializer with unauthenticated request."""
        from django.contrib.auth.models import AnonymousUser

        request = request_factory.post('/')
        request.user = AnonymousUser()

        data = {
            'name': 'test.pdf',
            'file_path': mock_pdf_file,
            'content_type': content_type_for_organization.pk,
            'object_id': str(organization.pk),
        }
        serializer = FileAttachmentCreateSerializer(
            data=data,
            context={'request': request, 'organization': organization}
        )
        assert serializer.is_valid(), f"Errors: {serializer.errors}"

        attachment = serializer.save()
        # created_by should be None for anonymous user
        assert attachment.created_by is None

    def test_update_serializer_with_anonymous_request(
        self, request_factory, file_attachment
    ):
        """Test update serializer with unauthenticated request."""
        from django.contrib.auth.models import AnonymousUser

        request = request_factory.post('/')
        request.user = AnonymousUser()

        data = {'name': 'updated.pdf'}
        serializer = FileAttachmentUpdateSerializer(
            instance=file_attachment,
            data=data,
            partial=True,
            context={'request': request}
        )
        assert serializer.is_valid()

        updated = serializer.save()
        # updated_by should remain unchanged or be None
        assert updated.name == 'updated.pdf'
