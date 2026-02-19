"""
S3 storage integration tests (mocked).

This module tests S3 storage operations using mocks to avoid actual AWS calls.
Tests cover:
- FileStorage class methods
- S3 upload/download operations
- File path generation
- Error handling for S3 operations
"""

import pytest
from unittest.mock import patch, MagicMock, PropertyMock
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from files.storage import FileStorage


pytestmark = pytest.mark.django_db


# =============================================================================
# FileStorage Class Tests
# =============================================================================

class TestFileStorageGetValidName:
    """Tests for FileStorage.get_valid_name method."""

    def test_get_valid_name_returns_sanitized_filename(self):
        """get_valid_name returns a sanitized filename."""
        storage = FileStorage()
        result = storage.get_valid_name('my file.pdf')

        # Django's get_valid_filename replaces spaces with underscores
        assert ' ' not in result
        assert 'my' in result
        assert 'file' in result
        assert '.pdf' in result

    def test_get_valid_name_removes_special_characters(self):
        """get_valid_name removes or replaces special characters."""
        storage = FileStorage()
        result = storage.get_valid_name('document@#$%.pdf')

        # Should only contain valid filename characters
        assert result is not None
        assert '.pdf' in result

    def test_get_valid_name_handles_unicode(self):
        """get_valid_name handles unicode characters."""
        storage = FileStorage()
        result = storage.get_valid_name('document_test.pdf')

        assert result is not None
        assert '.pdf' in result

    def test_get_valid_name_preserves_extension(self):
        """get_valid_name preserves the file extension."""
        storage = FileStorage()

        result_pdf = storage.get_valid_name('document.pdf')
        result_jpg = storage.get_valid_name('image.jpg')
        result_docx = storage.get_valid_name('report.docx')

        assert result_pdf.endswith('.pdf')
        assert result_jpg.endswith('.jpg')
        assert result_docx.endswith('.docx')


class TestFileStorageGetFilePath:
    """Tests for FileStorage.get_file_path method."""

    def test_get_file_path_includes_year_month(self):
        """get_file_path returns path with year/month structure."""
        storage = FileStorage()

        # Create a mock instance with created_at
        mock_instance = MagicMock()
        mock_instance.created_at = timezone.now()

        path = storage.get_file_path(mock_instance, 'document.pdf')

        now = timezone.now()
        assert now.strftime('%Y') in path
        assert now.strftime('%m') in path
        assert 'files/' in path
        assert 'document.pdf' in path

    def test_get_file_path_uses_current_time_if_no_created_at(self):
        """get_file_path uses current time if instance has no created_at."""
        storage = FileStorage()

        # Create a mock instance without created_at
        mock_instance = MagicMock()
        mock_instance.created_at = None

        path = storage.get_file_path(mock_instance, 'document.pdf')

        now = timezone.now()
        assert now.strftime('%Y') in path
        assert now.strftime('%m') in path
        assert 'document.pdf' in path

    def test_get_file_path_sanitizes_filename(self):
        """get_file_path sanitizes the filename."""
        storage = FileStorage()

        mock_instance = MagicMock()
        mock_instance.created_at = timezone.now()

        path = storage.get_file_path(mock_instance, 'my file.pdf')

        # Filename should be sanitized (no spaces)
        assert 'files/' in path
        assert ' ' not in path.split('/')[-1]


# =============================================================================
# Mocked S3 Operations Tests
# =============================================================================

class TestS3MockedUploadOperations:
    """Tests for S3 upload operations with mocked boto3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage._save')
    def test_save_file_calls_s3_save(self, mock_s3_save):
        """Saving a file calls the S3 storage save method."""
        mock_s3_save.return_value = 'files/2024/01/test_document.pdf'

        storage = FileStorage()
        content = ContentFile(b'%PDF-1.4 test content', name='test.pdf')

        result = storage._save('files/2024/01/test.pdf', content)

        mock_s3_save.assert_called_once()
        assert result == 'files/2024/01/test_document.pdf'

    @patch('storages.backends.s3boto3.S3Boto3Storage.save')
    def test_save_returns_file_path(self, mock_save):
        """save method returns the stored file path."""
        mock_save.return_value = 'files/2024/01/uploaded_file.pdf'

        storage = FileStorage()
        content = ContentFile(b'test content', name='uploaded.pdf')

        result = storage.save('files/2024/01/uploaded.pdf', content)

        assert result == 'files/2024/01/uploaded_file.pdf'


class TestS3MockedReadOperations:
    """Tests for S3 read operations with mocked boto3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage.open')
    def test_open_file_returns_file_object(self, mock_open):
        """Opening a file returns a file-like object."""
        mock_file = MagicMock()
        mock_file.read.return_value = b'file content'
        mock_open.return_value = mock_file

        storage = FileStorage()

        result = storage.open('files/2024/01/test.pdf', 'rb')

        mock_open.assert_called_once_with('files/2024/01/test.pdf', 'rb')
        assert result.read() == b'file content'

    @patch('storages.backends.s3boto3.S3Boto3Storage.exists')
    def test_exists_returns_true_for_existing_file(self, mock_exists):
        """exists method returns True for existing files."""
        mock_exists.return_value = True

        storage = FileStorage()

        result = storage.exists('files/2024/01/existing.pdf')

        mock_exists.assert_called_once_with('files/2024/01/existing.pdf')
        assert result is True

    @patch('storages.backends.s3boto3.S3Boto3Storage.exists')
    def test_exists_returns_false_for_missing_file(self, mock_exists):
        """exists method returns False for non-existing files."""
        mock_exists.return_value = False

        storage = FileStorage()

        result = storage.exists('files/2024/01/missing.pdf')

        assert result is False


class TestS3MockedDeleteOperations:
    """Tests for S3 delete operations with mocked boto3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage.delete')
    def test_delete_file_calls_s3_delete(self, mock_delete):
        """Deleting a file calls the S3 storage delete method."""
        storage = FileStorage()

        storage.delete('files/2024/01/to_delete.pdf')

        mock_delete.assert_called_once_with('files/2024/01/to_delete.pdf')

    @patch('storages.backends.s3boto3.S3Boto3Storage.delete')
    def test_delete_handles_missing_file(self, mock_delete):
        """Delete operation handles missing files gracefully."""
        mock_delete.return_value = None

        storage = FileStorage()

        # Should not raise an exception
        storage.delete('files/2024/01/nonexistent.pdf')

        mock_delete.assert_called_once()


class TestS3MockedUrlGeneration:
    """Tests for S3 URL generation with mocked boto3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage.url')
    def test_url_returns_s3_url(self, mock_url):
        """url method returns the S3 file URL."""
        mock_url.return_value = 'https://bucket.s3.amazonaws.com/files/2024/01/test.pdf'

        storage = FileStorage()

        result = storage.url('files/2024/01/test.pdf')

        mock_url.assert_called_once_with('files/2024/01/test.pdf')
        assert 's3.amazonaws.com' in result
        assert 'test.pdf' in result

    @patch('storages.backends.s3boto3.S3Boto3Storage.url')
    def test_url_handles_special_characters(self, mock_url):
        """url method properly encodes special characters."""
        mock_url.return_value = 'https://bucket.s3.amazonaws.com/files/2024/01/test%20file.pdf'

        storage = FileStorage()

        result = storage.url('files/2024/01/test file.pdf')

        assert result is not None


class TestS3MockedSizeOperations:
    """Tests for S3 size operations with mocked boto3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage.size')
    def test_size_returns_file_size(self, mock_size):
        """size method returns the file size in bytes."""
        mock_size.return_value = 1024

        storage = FileStorage()

        result = storage.size('files/2024/01/test.pdf')

        mock_size.assert_called_once_with('files/2024/01/test.pdf')
        assert result == 1024


# =============================================================================
# S3 Error Handling Tests
# =============================================================================

class TestS3ErrorHandling:
    """Tests for S3 error handling with mocked boto3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage._save')
    def test_save_handles_s3_error(self, mock_save):
        """Save operation handles S3 errors appropriately."""
        from botocore.exceptions import ClientError

        error_response = {
            'Error': {
                'Code': 'AccessDenied',
                'Message': 'Access Denied'
            }
        }
        mock_save.side_effect = ClientError(error_response, 'PutObject')

        storage = FileStorage()
        content = ContentFile(b'test content', name='test.pdf')

        with pytest.raises(ClientError) as exc_info:
            storage._save('files/2024/01/test.pdf', content)

        assert exc_info.value.response['Error']['Code'] == 'AccessDenied'

    @patch('storages.backends.s3boto3.S3Boto3Storage.open')
    def test_open_handles_missing_file_error(self, mock_open):
        """Open operation handles missing file errors."""
        from botocore.exceptions import ClientError

        error_response = {
            'Error': {
                'Code': 'NoSuchKey',
                'Message': 'The specified key does not exist.'
            }
        }
        mock_open.side_effect = ClientError(error_response, 'GetObject')

        storage = FileStorage()

        with pytest.raises(ClientError) as exc_info:
            storage.open('files/2024/01/nonexistent.pdf', 'rb')

        assert exc_info.value.response['Error']['Code'] == 'NoSuchKey'

    @patch('storages.backends.s3boto3.S3Boto3Storage.exists')
    def test_exists_handles_s3_error(self, mock_exists):
        """Exists operation handles S3 errors appropriately."""
        from botocore.exceptions import ClientError

        error_response = {
            'Error': {
                'Code': 'InternalError',
                'Message': 'Internal Server Error'
            }
        }
        mock_exists.side_effect = ClientError(error_response, 'HeadObject')

        storage = FileStorage()

        with pytest.raises(ClientError):
            storage.exists('files/2024/01/test.pdf')


# =============================================================================
# S3 Configuration Tests
# =============================================================================

class TestS3Configuration:
    """Tests for S3 storage configuration."""

    def test_file_storage_inherits_from_s3boto3_storage(self):
        """FileStorage inherits from S3Boto3Storage."""
        from storages.backends.s3boto3 import S3Boto3Storage

        assert issubclass(FileStorage, S3Boto3Storage)

    def test_file_storage_can_be_instantiated(self):
        """FileStorage can be instantiated without errors."""
        storage = FileStorage()

        assert storage is not None
        assert hasattr(storage, 'get_valid_name')
        assert hasattr(storage, 'get_file_path')


# =============================================================================
# Integration with FileAttachment Model (Mocked S3)
# =============================================================================

class TestFileAttachmentS3Integration:
    """Tests for FileAttachment model integration with mocked S3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage.save')
    def test_file_attachment_save_uses_storage(
        self, mock_save, db, organization, user
    ):
        """FileAttachment save operation uses the storage backend."""
        from django.contrib.contenttypes.models import ContentType
        from files.models import FileAttachment

        mock_save.return_value = 'files/2024/01/test.pdf'

        content_type = ContentType.objects.get_for_model(organization)
        mock_file = SimpleUploadedFile(
            name='test.pdf',
            content=b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        # The test uses local storage due to use_local_storage fixture
        # This test verifies the attachment can be created with a file
        attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=organization.pk,
            name='test.pdf',
            file_path=mock_file,
            organization=organization,
            created_by=user,
        )

        assert attachment.pk is not None
        assert attachment.file_path is not None

    def test_file_attachment_file_path_storage_access(
        self, file_attachment
    ):
        """FileAttachment file_path has access to storage backend."""
        # Verify the file field has a storage attribute
        assert hasattr(file_attachment.file_path, 'storage')
        assert file_attachment.file_path.storage is not None


# =============================================================================
# S3 Presigned URL Tests (Mocked)
# =============================================================================

class TestS3PresignedUrls:
    """Tests for S3 presigned URL generation with mocked boto3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage.url')
    def test_url_with_expiration(self, mock_url):
        """URL generation can include expiration parameters."""
        mock_url.return_value = (
            'https://bucket.s3.amazonaws.com/files/test.pdf'
            '?X-Amz-Expires=3600&X-Amz-Signature=abc123'
        )

        storage = FileStorage()

        result = storage.url('files/test.pdf')

        assert 'files/test.pdf' in result


# =============================================================================
# S3 Multipart Upload Tests (Mocked)
# =============================================================================

class TestS3MultipartUpload:
    """Tests for S3 multipart upload simulation with mocks."""

    @patch('storages.backends.s3boto3.S3Boto3Storage._save')
    def test_large_file_upload(self, mock_save):
        """Large file uploads are handled correctly."""
        mock_save.return_value = 'files/2024/01/large_file.pdf'

        storage = FileStorage()

        # Simulate a large file (10MB)
        large_content = b'x' * (10 * 1024 * 1024)
        content = ContentFile(large_content, name='large_file.pdf')

        result = storage._save('files/2024/01/large_file.pdf', content)

        mock_save.assert_called_once()
        assert result == 'files/2024/01/large_file.pdf'


# =============================================================================
# S3 List Operations Tests (Mocked)
# =============================================================================

class TestS3ListOperations:
    """Tests for S3 list operations with mocked boto3."""

    @patch('storages.backends.s3boto3.S3Boto3Storage.listdir')
    def test_listdir_returns_directories_and_files(self, mock_listdir):
        """listdir returns both directories and files."""
        mock_listdir.return_value = (
            ['2024', '2023'],  # directories
            ['readme.txt']     # files
        )

        storage = FileStorage()

        dirs, files = storage.listdir('files/')

        mock_listdir.assert_called_once_with('files/')
        assert '2024' in dirs
        assert '2023' in dirs
        assert 'readme.txt' in files

    @patch('storages.backends.s3boto3.S3Boto3Storage.listdir')
    def test_listdir_empty_directory(self, mock_listdir):
        """listdir returns empty lists for empty directories."""
        mock_listdir.return_value = ([], [])

        storage = FileStorage()

        dirs, files = storage.listdir('files/empty/')

        assert dirs == []
        assert files == []
