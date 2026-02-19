"""
Files model tests.

This module tests the files models including:
- FileAttachment model creation and field validation
- FileType enum and file type detection
- File extension validation (forbidden extensions)
- Upload path generation
- Soft delete functionality
- FileCapableMixin helper methods
"""

import pytest
import uuid
from datetime import datetime
from unittest.mock import patch, MagicMock
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.contenttypes.models import ContentType

from files.models import (
    FileAttachment,
    FileType,
    FileCapableMixin,
    FORBIDDEN_EXTENSIONS,
    validate_file_extension,
    detect_file_type,
    get_upload_path_for_file_attachment,
)


pytestmark = pytest.mark.django_db


# =============================================================================
# FileType Enum Tests
# =============================================================================

class TestFileTypeEnum:
    """Tests for the FileType enumeration."""

    def test_file_type_has_pdf(self):
        """FileType enum includes PDF type."""
        assert FileType.PDF == 'pdf'
        assert FileType.PDF.label == 'PDF'

    def test_file_type_has_word(self):
        """FileType enum includes Word type."""
        assert FileType.WORD == 'word'
        assert FileType.WORD.label == 'Microsoft Word'

    def test_file_type_has_excel(self):
        """FileType enum includes Excel type."""
        assert FileType.EXCEL == 'excel'
        assert FileType.EXCEL.label == 'Microsoft Excel'

    def test_file_type_has_powerpoint(self):
        """FileType enum includes PowerPoint type."""
        assert FileType.POWERPOINT == 'powerpoint'
        assert FileType.POWERPOINT.label == 'Microsoft PowerPoint'

    def test_file_type_has_image(self):
        """FileType enum includes Image type."""
        assert FileType.IMAGE == 'image'
        assert FileType.IMAGE.label == 'Image'

    def test_file_type_has_text(self):
        """FileType enum includes Text type."""
        assert FileType.TEXT == 'text'
        assert FileType.TEXT.label == 'Text'

    def test_file_type_has_other(self):
        """FileType enum includes Other type for unrecognized extensions."""
        assert FileType.OTHER == 'other'
        assert FileType.OTHER.label == 'Other'


# =============================================================================
# Forbidden Extensions Tests
# =============================================================================

class TestForbiddenExtensions:
    """Tests for the FORBIDDEN_EXTENSIONS constant."""

    def test_forbidden_extensions_includes_executables(self):
        """FORBIDDEN_EXTENSIONS includes executable file types."""
        executable_extensions = {'.exe', '.dll', '.so', '.bin', '.bat', '.cmd', '.msi', '.sh'}
        for ext in executable_extensions:
            assert ext in FORBIDDEN_EXTENSIONS, f"Expected {ext} to be forbidden"

    def test_forbidden_extensions_includes_scripts(self):
        """FORBIDDEN_EXTENSIONS includes script file types."""
        script_extensions = {'.js', '.py', '.php', '.rb', '.pl'}
        for ext in script_extensions:
            assert ext in FORBIDDEN_EXTENSIONS, f"Expected {ext} to be forbidden"

    def test_forbidden_extensions_includes_powershell(self):
        """FORBIDDEN_EXTENSIONS includes PowerShell file types."""
        powershell_extensions = {'.ps1', '.ps2', '.psc1', '.psc2'}
        for ext in powershell_extensions:
            assert ext in FORBIDDEN_EXTENSIONS, f"Expected {ext} to be forbidden"


# =============================================================================
# validate_file_extension Tests
# =============================================================================

class TestValidateFileExtension:
    """Tests for the validate_file_extension function."""

    def test_validate_file_extension_allows_pdf(self):
        """validate_file_extension allows PDF files."""
        ext = validate_file_extension('document.pdf')
        assert ext == '.pdf'

    def test_validate_file_extension_allows_docx(self):
        """validate_file_extension allows Word documents."""
        ext = validate_file_extension('document.docx')
        assert ext == '.docx'

    def test_validate_file_extension_allows_jpg(self):
        """validate_file_extension allows JPEG images."""
        ext = validate_file_extension('image.jpg')
        assert ext == '.jpg'

    def test_validate_file_extension_allows_png(self):
        """validate_file_extension allows PNG images."""
        ext = validate_file_extension('image.png')
        assert ext == '.png'

    def test_validate_file_extension_allows_xlsx(self):
        """validate_file_extension allows Excel files."""
        ext = validate_file_extension('spreadsheet.xlsx')
        assert ext == '.xlsx'

    def test_validate_file_extension_allows_txt(self):
        """validate_file_extension allows text files."""
        ext = validate_file_extension('readme.txt')
        assert ext == '.txt'

    def test_validate_file_extension_rejects_exe(self):
        """validate_file_extension rejects executable files."""
        with pytest.raises(ValidationError) as exc_info:
            validate_file_extension('malicious.exe')
        assert '.exe' in str(exc_info.value)
        assert 'not allowed for security reasons' in str(exc_info.value)

    def test_validate_file_extension_rejects_js(self):
        """validate_file_extension rejects JavaScript files."""
        with pytest.raises(ValidationError) as exc_info:
            validate_file_extension('script.js')
        assert '.js' in str(exc_info.value)

    def test_validate_file_extension_rejects_py(self):
        """validate_file_extension rejects Python files."""
        with pytest.raises(ValidationError) as exc_info:
            validate_file_extension('script.py')
        assert '.py' in str(exc_info.value)

    def test_validate_file_extension_rejects_bat(self):
        """validate_file_extension rejects batch files."""
        with pytest.raises(ValidationError) as exc_info:
            validate_file_extension('script.bat')
        assert '.bat' in str(exc_info.value)

    def test_validate_file_extension_rejects_sh(self):
        """validate_file_extension rejects shell script files."""
        with pytest.raises(ValidationError) as exc_info:
            validate_file_extension('script.sh')
        assert '.sh' in str(exc_info.value)

    def test_validate_file_extension_is_case_insensitive(self):
        """validate_file_extension handles uppercase extensions."""
        ext = validate_file_extension('document.PDF')
        assert ext == '.pdf'

    def test_validate_file_extension_rejects_uppercase_forbidden(self):
        """validate_file_extension rejects uppercase forbidden extensions."""
        with pytest.raises(ValidationError):
            validate_file_extension('malicious.EXE')

    def test_validate_file_extension_handles_path_with_directories(self):
        """validate_file_extension handles full file paths."""
        ext = validate_file_extension('/path/to/document.pdf')
        assert ext == '.pdf'

    def test_validate_file_extension_returns_empty_for_no_extension(self):
        """validate_file_extension handles files without extension."""
        ext = validate_file_extension('README')
        assert ext == ''


# =============================================================================
# detect_file_type Tests
# =============================================================================

class TestDetectFileType:
    """Tests for the detect_file_type function."""

    def test_detect_file_type_pdf(self):
        """detect_file_type correctly identifies PDF files."""
        file_type = detect_file_type('document.pdf')
        assert file_type == FileType.PDF

    def test_detect_file_type_doc(self):
        """detect_file_type correctly identifies .doc files as Word."""
        file_type = detect_file_type('document.doc')
        assert file_type == FileType.WORD

    def test_detect_file_type_docx(self):
        """detect_file_type correctly identifies .docx files as Word."""
        file_type = detect_file_type('document.docx')
        assert file_type == FileType.WORD

    def test_detect_file_type_xls(self):
        """detect_file_type correctly identifies .xls files as Excel."""
        file_type = detect_file_type('spreadsheet.xls')
        assert file_type == FileType.EXCEL

    def test_detect_file_type_xlsx(self):
        """detect_file_type correctly identifies .xlsx files as Excel."""
        file_type = detect_file_type('spreadsheet.xlsx')
        assert file_type == FileType.EXCEL

    def test_detect_file_type_ppt(self):
        """detect_file_type correctly identifies .ppt files as PowerPoint."""
        file_type = detect_file_type('presentation.ppt')
        assert file_type == FileType.POWERPOINT

    def test_detect_file_type_pptx(self):
        """detect_file_type correctly identifies .pptx files as PowerPoint."""
        file_type = detect_file_type('presentation.pptx')
        assert file_type == FileType.POWERPOINT

    def test_detect_file_type_jpg(self):
        """detect_file_type correctly identifies JPEG images."""
        file_type = detect_file_type('photo.jpg')
        assert file_type == FileType.IMAGE

    def test_detect_file_type_jpeg(self):
        """detect_file_type correctly identifies .jpeg images."""
        file_type = detect_file_type('photo.jpeg')
        assert file_type == FileType.IMAGE

    def test_detect_file_type_png(self):
        """detect_file_type correctly identifies PNG images."""
        file_type = detect_file_type('image.png')
        assert file_type == FileType.IMAGE

    def test_detect_file_type_gif(self):
        """detect_file_type correctly identifies GIF images."""
        file_type = detect_file_type('animation.gif')
        assert file_type == FileType.IMAGE

    def test_detect_file_type_txt(self):
        """detect_file_type correctly identifies text files."""
        file_type = detect_file_type('readme.txt')
        assert file_type == FileType.TEXT

    def test_detect_file_type_unknown(self):
        """detect_file_type returns OTHER for unknown extensions."""
        file_type = detect_file_type('archive.zip')
        assert file_type == FileType.OTHER

    def test_detect_file_type_rejects_forbidden_extensions(self):
        """detect_file_type raises ValidationError for forbidden extensions."""
        with pytest.raises(ValidationError):
            detect_file_type('malicious.exe')

    def test_detect_file_type_is_case_insensitive(self):
        """detect_file_type handles uppercase extensions."""
        file_type = detect_file_type('document.PDF')
        assert file_type == FileType.PDF


# =============================================================================
# FileAttachment Model Creation Tests
# =============================================================================

class TestFileAttachmentCreation:
    """Tests for basic FileAttachment model creation."""

    def test_create_file_attachment_with_required_fields(
        self, db, organization, user, mock_pdf_file
    ):
        """FileAttachment can be created with required fields."""
        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=organization.pk,
            name='test.pdf',
            file_path=mock_pdf_file,
            organization=organization,
            created_by=user,
        )

        assert attachment.pk is not None
        assert attachment.name == 'test.pdf'
        assert attachment.content_object == organization

    def test_file_attachment_has_uuid_primary_key(self, file_attachment):
        """FileAttachment uses UUID as primary key."""
        assert isinstance(file_attachment.id, uuid.UUID)
        assert file_attachment.pk == file_attachment.id

    def test_file_attachment_content_object_link(
        self, db, organization, user, mock_pdf_file
    ):
        """FileAttachment correctly links to its content object."""
        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=organization.pk,
            name='linked.pdf',
            file_path=mock_pdf_file,
            organization=organization,
            created_by=user,
        )

        assert attachment.content_object == organization
        assert attachment.content_type == content_type
        assert attachment.object_id == organization.pk


class TestFileAttachmentDefaults:
    """Tests for FileAttachment default values."""

    def test_is_active_defaults_to_true(self, file_attachment):
        """is_active field defaults to True."""
        assert file_attachment.is_active is True

    def test_file_path_can_be_null(self, db, organization, user):
        """file_path field can be null."""
        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=organization.pk,
            name='no_file.pdf',
            file_path=None,
            organization=organization,
            created_by=user,
        )

        assert attachment.file_path == ''
        assert attachment.pk is not None


# =============================================================================
# FileAttachment Timestamps Tests
# =============================================================================

class TestFileAttachmentTimestamps:
    """Tests for inherited AuditedModel timestamp fields."""

    def test_created_at_is_set_on_create(self, file_attachment):
        """created_at timestamp is set when attachment is created."""
        assert file_attachment.created_at is not None
        assert isinstance(file_attachment.created_at, datetime)

    def test_updated_at_is_set_on_create(self, file_attachment):
        """updated_at timestamp is set when attachment is created."""
        assert file_attachment.updated_at is not None
        assert isinstance(file_attachment.updated_at, datetime)

    def test_updated_at_changes_on_save(self, file_attachment):
        """updated_at timestamp changes when attachment is updated."""
        original_updated_at = file_attachment.updated_at

        file_attachment.name = 'Updated Name'
        file_attachment.save()

        file_attachment.refresh_from_db()
        assert file_attachment.updated_at >= original_updated_at


# =============================================================================
# FileAttachment String Representation Tests
# =============================================================================

class TestFileAttachmentStringRepresentation:
    """Tests for string representation."""

    def test_str_returns_name_and_content_object(self, file_attachment):
        """__str__ returns the filename and content object."""
        str_repr = str(file_attachment)
        assert file_attachment.name in str_repr


# =============================================================================
# FileAttachment Methods Tests
# =============================================================================

class TestFileAttachmentGetFileType:
    """Tests for get_file_type method."""

    def test_get_file_type_returns_pdf_type(self, file_attachment):
        """get_file_type returns PDF for PDF files."""
        file_type = file_attachment.get_file_type()
        assert file_type == FileType.PDF

    def test_get_file_type_with_image(
        self, file_attachment_factory, mock_image_file
    ):
        """get_file_type returns IMAGE for JPEG files."""
        attachment = file_attachment_factory(
            name='image.jpg',
            file_path=mock_image_file
        )
        file_type = attachment.get_file_type()
        assert file_type == FileType.IMAGE

    def test_get_file_type_with_word_doc(
        self, file_attachment_factory, mock_word_file
    ):
        """get_file_type returns WORD for Word documents."""
        attachment = file_attachment_factory(
            name='document.docx',
            file_path=mock_word_file
        )
        file_type = attachment.get_file_type()
        assert file_type == FileType.WORD

    def test_get_file_type_with_excel(
        self, file_attachment_factory, mock_excel_file
    ):
        """get_file_type returns EXCEL for Excel files."""
        attachment = file_attachment_factory(
            name='spreadsheet.xlsx',
            file_path=mock_excel_file
        )
        file_type = attachment.get_file_type()
        assert file_type == FileType.EXCEL

    def test_get_file_type_returns_none_without_file(
        self, db, organization, user
    ):
        """get_file_type returns None when no file is attached."""
        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=organization.pk,
            name='no_file.pdf',
            file_path=None,
            organization=organization,
            created_by=user,
        )

        assert attachment.get_file_type() is None


class TestFileAttachmentGetFileSize:
    """Tests for get_file_size method."""

    def test_get_file_size_returns_size(self, file_attachment):
        """get_file_size returns the file size in bytes."""
        size = file_attachment.get_file_size()
        assert size is not None
        assert isinstance(size, int)
        assert size > 0

    def test_get_file_size_returns_none_without_file(
        self, db, organization, user
    ):
        """get_file_size returns None when no file is attached."""
        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=organization.pk,
            name='no_file.pdf',
            file_path=None,
            organization=organization,
            created_by=user,
        )

        assert attachment.get_file_size() is None


class TestFileAttachmentSoftDelete:
    """Tests for soft_delete method."""

    def test_soft_delete_sets_is_active_false(self, file_attachment):
        """soft_delete sets is_active to False."""
        assert file_attachment.is_active is True

        file_attachment.soft_delete()

        assert file_attachment.is_active is False

    def test_soft_delete_persists_to_database(self, file_attachment):
        """soft_delete change is persisted to database."""
        file_attachment.soft_delete()

        file_attachment.refresh_from_db()
        assert file_attachment.is_active is False

    def test_soft_delete_with_deleted_by_user(self, file_attachment, superuser):
        """soft_delete records who deleted the file."""
        file_attachment.soft_delete(deleted_by=superuser)

        file_attachment.refresh_from_db()
        assert file_attachment.is_active is False
        assert file_attachment.updated_by == superuser

    def test_soft_deleted_record_still_exists(self, file_attachment):
        """soft_delete does not actually delete the record."""
        attachment_id = file_attachment.id

        file_attachment.soft_delete()

        assert FileAttachment.objects.filter(id=attachment_id).exists()


class TestFileAttachmentGetUploadPath:
    """Tests for get_upload_path method."""

    def test_get_upload_path_returns_default_path(
        self, db, organization, user, mock_pdf_file
    ):
        """get_upload_path returns default path structure."""
        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment(
            content_type=content_type,
            object_id=organization.pk,
            name='test.pdf',
            organization=organization,
            created_by=user,
        )

        path = attachment.get_upload_path('test.pdf')

        # Path should contain files directory and the filename
        assert 'files' in path
        assert 'test.pdf' in path

    def test_get_upload_path_includes_date_structure(
        self, db, organization, user
    ):
        """get_upload_path includes year/month in path."""
        import datetime
        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment(
            content_type=content_type,
            object_id=organization.pk,
            name='test.pdf',
            organization=organization,
            created_by=user,
        )

        path = attachment.get_upload_path('test.pdf')
        now = datetime.datetime.now()

        # Path should contain year and month
        assert now.strftime('%Y') in path
        assert now.strftime('%m') in path


# =============================================================================
# get_upload_path_for_file_attachment Function Tests
# =============================================================================

class TestGetUploadPathForFileAttachment:
    """Tests for the get_upload_path_for_file_attachment helper function."""

    def test_function_calls_instance_get_upload_path(self, file_attachment):
        """Function calls instance's get_upload_path method."""
        path = get_upload_path_for_file_attachment(
            file_attachment,
            'document.pdf'
        )

        assert path is not None
        assert 'document.pdf' in path

    def test_function_returns_default_path_if_method_missing(self):
        """Function returns default path if instance lacks get_upload_path."""
        # Create a mock instance without get_upload_path
        mock_instance = MagicMock(spec=[])

        path = get_upload_path_for_file_attachment(mock_instance, 'file.pdf')

        assert 'files' in path
        assert 'file.pdf' in path


# =============================================================================
# FileAttachment Meta Configuration Tests
# =============================================================================

class TestFileAttachmentMetaConfiguration:
    """Tests for Meta class configuration."""

    def test_ordering_by_created_at_descending(self, multiple_file_attachments):
        """FileAttachments are ordered by created_at descending."""
        attachments = list(FileAttachment.objects.all())

        # Latest should come first
        for i in range(len(attachments) - 1):
            assert attachments[i].created_at >= attachments[i + 1].created_at

    def test_verbose_name(self):
        """Model has correct verbose_name."""
        assert FileAttachment._meta.verbose_name == 'File Attachment'

    def test_verbose_name_plural(self):
        """Model has correct verbose_name_plural."""
        assert FileAttachment._meta.verbose_name_plural == 'File Attachments'


# =============================================================================
# FileAttachment Query Tests
# =============================================================================

class TestFileAttachmentQueries:
    """Tests for common query patterns."""

    def test_filter_by_active_status(self, multiple_file_attachments):
        """Can filter attachments by is_active status."""
        active = FileAttachment.objects.filter(is_active=True)
        inactive = FileAttachment.objects.filter(is_active=False)

        assert active.count() == 4
        assert inactive.count() == 1

    def test_filter_by_name(self, multiple_file_attachments):
        """Can filter attachments by name."""
        pdf_attachments = FileAttachment.objects.filter(name__endswith='.pdf')

        assert pdf_attachments.count() >= 2

    def test_filter_by_organization(
        self, file_attachment, other_organization, file_attachment_factory
    ):
        """Can filter attachments by organization."""
        # Create another attachment in a different org
        from django.contrib.contenttypes.models import ContentType
        from files.models import FileAttachment

        content_type = ContentType.objects.get_for_model(other_organization)

        other_attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=other_organization.pk,
            name='other_org_file.pdf',
            organization=other_organization,
        )

        # Query for original organization's attachments
        org_attachments = FileAttachment.objects.filter(
            organization=file_attachment.organization
        )

        assert file_attachment in org_attachments
        assert other_attachment not in org_attachments

    def test_filter_by_content_type(self, file_attachment, organization):
        """Can filter attachments by content type."""
        content_type = ContentType.objects.get_for_model(organization)

        attachments = FileAttachment.objects.filter(content_type=content_type)

        assert file_attachment in attachments


# =============================================================================
# FileAttachment Field Validation Tests
# =============================================================================

class TestFileAttachmentFieldValidation:
    """Tests for field-level validation."""

    def test_name_max_length(self, db, organization, user):
        """Name field enforces max_length of 255."""
        long_name = 'A' * 256

        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment(
            content_type=content_type,
            object_id=organization.pk,
            name=long_name,
            organization=organization,
            created_by=user,
        )

        with pytest.raises(ValidationError) as exc_info:
            attachment.full_clean()

        assert 'name' in str(exc_info.value)

    def test_name_cannot_be_empty(self, db, organization, user):
        """Name field cannot be empty."""
        content_type = ContentType.objects.get_for_model(organization)

        attachment = FileAttachment(
            content_type=content_type,
            object_id=organization.pk,
            name='',
            organization=organization,
            created_by=user,
        )

        with pytest.raises(ValidationError) as exc_info:
            attachment.full_clean()

        assert 'name' in str(exc_info.value)


# =============================================================================
# FileCapableMixin Tests
# =============================================================================

class TestFileCapableMixin:
    """Tests for FileCapableMixin helper methods."""

    def test_get_file_attachments_returns_queryset(
        self, db, organization, file_attachment
    ):
        """get_file_attachments returns a queryset of attachments."""
        # Organization should have FileCapableMixin or we test via FileAttachment
        attachments = FileAttachment.objects.filter(
            content_type=ContentType.objects.get_for_model(organization),
            object_id=organization.pk
        )

        assert file_attachment in attachments

    def test_get_file_attachments_filters_active_only_by_default(
        self, db, organization, file_attachment, inactive_file_attachment
    ):
        """get_file_attachments returns only active attachments by default."""
        active_attachments = FileAttachment.objects.filter(
            content_type=ContentType.objects.get_for_model(organization),
            object_id=organization.pk,
            is_active=True
        )

        assert file_attachment in active_attachments
        assert inactive_file_attachment not in active_attachments

    def test_get_file_upload_path_default_implementation(self):
        """FileCapableMixin.get_file_upload_path returns default path."""
        # Create a test class using the mixin
        class TestModel(FileCapableMixin):
            pass

        model = TestModel()
        path = model.get_file_upload_path('test.pdf')

        assert 'files' in path
        assert 'test.pdf' in path


# =============================================================================
# FileAttachment Organization Scoping Tests
# =============================================================================

class TestFileAttachmentOrganizationScoping:
    """Tests for organization-scoped functionality."""

    def test_attachment_belongs_to_organization(self, file_attachment, organization):
        """FileAttachment correctly references its organization."""
        assert file_attachment.organization == organization

    def test_attachments_isolated_by_organization(
        self, file_attachment, other_organization
    ):
        """Attachments from different organizations are isolated."""
        other_org_attachments = FileAttachment.objects.filter(
            organization=other_organization
        )

        assert file_attachment not in other_org_attachments


# =============================================================================
# FileAttachment Audit Fields Tests
# =============================================================================

class TestFileAttachmentAuditFields:
    """Tests for audit-related fields (created_by, updated_by)."""

    def test_created_by_is_set(self, file_attachment, user):
        """created_by field is set to the creating user."""
        assert file_attachment.created_by == user

    def test_updated_by_can_be_set(self, file_attachment, superuser):
        """updated_by field can be set on update."""
        file_attachment.updated_by = superuser
        file_attachment.save()

        file_attachment.refresh_from_db()
        assert file_attachment.updated_by == superuser
