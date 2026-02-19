"""
Files app test fixtures.

This module provides fixtures specific to the files app, including:
- FileAttachment fixtures with various configurations
- Factory functions for creating test file attachments
- Mock file objects for testing file uploads
"""

import pytest
import io
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.contenttypes.models import ContentType

from files.models import FileAttachment


# =============================================================================
# Mock File Fixtures
# =============================================================================

@pytest.fixture
def mock_pdf_file():
    """
    Returns a mock PDF file for testing uploads.

    The file has valid PDF-like content (magic bytes) and
    a .pdf extension for proper file type detection.
    """
    content = b'%PDF-1.4 mock pdf content'
    return SimpleUploadedFile(
        name='test_document.pdf',
        content=content,
        content_type='application/pdf'
    )


@pytest.fixture
def mock_image_file():
    """
    Returns a mock image file (JPEG) for testing uploads.

    The file has valid JPEG-like content and a .jpg extension.
    """
    # Minimal JPEG header
    content = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00'
    return SimpleUploadedFile(
        name='test_image.jpg',
        content=content,
        content_type='image/jpeg'
    )


@pytest.fixture
def mock_png_file():
    """
    Returns a mock PNG image file for testing uploads.
    """
    # PNG magic bytes
    content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'
    return SimpleUploadedFile(
        name='test_image.png',
        content=content,
        content_type='image/png'
    )


@pytest.fixture
def mock_word_file():
    """
    Returns a mock Word document (.docx) for testing uploads.
    """
    content = b'PK\x03\x04 mock docx content'
    return SimpleUploadedFile(
        name='test_document.docx',
        content=content,
        content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    )


@pytest.fixture
def mock_excel_file():
    """
    Returns a mock Excel file (.xlsx) for testing uploads.
    """
    content = b'PK\x03\x04 mock xlsx content'
    return SimpleUploadedFile(
        name='test_spreadsheet.xlsx',
        content=content,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )


@pytest.fixture
def mock_text_file():
    """
    Returns a mock text file (.txt) for testing uploads.
    """
    content = b'This is a test text file content.'
    return SimpleUploadedFile(
        name='test_file.txt',
        content=content,
        content_type='text/plain'
    )


@pytest.fixture
def mock_executable_file():
    """
    Returns a mock executable file (.exe) for testing forbidden extension validation.

    This file should be rejected by the security validation.
    """
    content = b'MZ executable mock content'
    return SimpleUploadedFile(
        name='malicious.exe',
        content=content,
        content_type='application/octet-stream'
    )


@pytest.fixture
def mock_script_file():
    """
    Returns a mock JavaScript file for testing forbidden extension validation.

    Script files should be rejected by the security validation.
    """
    content = b'console.log("test");'
    return SimpleUploadedFile(
        name='script.js',
        content=content,
        content_type='application/javascript'
    )


# =============================================================================
# File Attachment Factory Fixtures
# =============================================================================

@pytest.fixture
def file_attachment_factory(db, organization, user):
    """
    Factory fixture for creating file attachments with customizable attributes.

    Requires an organization fixture and creates attachments attached to that organization.

    Example:
        def test_multiple_attachments(file_attachment_factory):
            attachment1 = file_attachment_factory(name='Document 1')
            attachment2 = file_attachment_factory(name='Document 2')
            assert attachment1.id != attachment2.id
    """
    created_attachments = []

    def create_file_attachment(
        content_object=None,
        name='test_file.pdf',
        file_path=None,
        is_active=True,
        created_by=None,
        **extra_fields
    ):
        # Use the organization as the default content_object
        if content_object is None:
            content_object = organization

        content_type = ContentType.objects.get_for_model(content_object)

        # Create a default file if none provided
        if file_path is None:
            file_path = SimpleUploadedFile(
                name=name,
                content=b'%PDF-1.4 test content',
                content_type='application/pdf'
            )

        attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=content_object.pk,
            name=name,
            file_path=file_path,
            is_active=is_active,
            organization=organization,
            created_by=created_by or user,
            **extra_fields
        )
        created_attachments.append(attachment)
        return attachment

    yield create_file_attachment

    # Cleanup
    for attachment in created_attachments:
        try:
            # Delete the actual file if it exists
            if attachment.file_path:
                attachment.file_path.delete(save=False)
            attachment.delete()
        except Exception:
            pass


@pytest.fixture
def file_attachment(db, file_attachment_factory, mock_pdf_file):
    """
    Creates a basic file attachment for testing.

    Returns a FileAttachment instance with a mock PDF file attached.
    """
    return file_attachment_factory(
        name='test_document.pdf',
        file_path=mock_pdf_file
    )


@pytest.fixture
def inactive_file_attachment(db, file_attachment_factory, mock_pdf_file):
    """
    Creates an inactive (soft-deleted) file attachment for testing.
    """
    return file_attachment_factory(
        name='deleted_document.pdf',
        file_path=mock_pdf_file,
        is_active=False
    )


@pytest.fixture
def multiple_file_attachments(db, file_attachment_factory):
    """
    Creates a set of file attachments for testing bulk operations and filtering.

    Returns:
        list: List of 5 file attachments with varying properties.
    """
    attachments = []

    file_configs = [
        ('document.pdf', True),
        ('image.jpg', True),
        ('spreadsheet.xlsx', True),
        ('deleted_file.pdf', False),
        ('old_document.docx', True),
    ]

    for name, is_active in file_configs:
        mock_file = SimpleUploadedFile(
            name=name,
            content=b'mock content',
            content_type='application/octet-stream'
        )
        attachment = file_attachment_factory(
            name=name,
            file_path=mock_file,
            is_active=is_active
        )
        attachments.append(attachment)

    return attachments


# =============================================================================
# Unique Name Generation
# =============================================================================

@pytest.fixture
def unique_filename():
    """
    Returns a function that generates unique filenames.

    Use this to ensure unique filenames when creating multiple attachments.

    Example:
        def test_unique_files(unique_filename):
            name1 = unique_filename()
            name2 = unique_filename()
            assert name1 != name2
    """
    counter = 0

    def generate(extension='pdf'):
        nonlocal counter
        counter += 1
        return f'unique_file_{counter}.{extension}'
    return generate
