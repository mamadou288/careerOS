from django.core.files.storage import Storage
from django.utils.text import get_valid_filename
from django.utils import timezone
from storages.backends.s3boto3 import S3Boto3Storage


class FileStorage(S3Boto3Storage):
    """Base storage class for file uploads."""
    
    def get_valid_name(self, name):
        """
        Return a filename that's suitable for use in the target storage system.
        """
        return get_valid_filename(name)

    def get_file_path(self, instance, filename):
        """
        Generate a file path for the file.
        Default implementation uses year/month structure.
        Override this in subclasses for custom path generation.
        """
        date = instance.created_at or timezone.now()
        year = date.strftime('%Y')
        month = date.strftime('%m')
        
        clean_filename = self.get_valid_name(filename)
        return f'files/{year}/{month}/{clean_filename}' 