import datetime
from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from core.models import OrganizationScopedMixin, AuditedModel
import os
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from app.settings import ENVIRONMENT


FORBIDDEN_EXTENSIONS = {
    # Executables
    '.exe', '.dll', '.so', '.bin', '.bat', '.cmd', '.msi', '.sh',
    # Scripts
    '.js', '.py', '.php', '.rb', '.pl',
    # Autres fichiers potentiellement dangereux
    '.app', '.jar', '.com', '.gadget', '.ws', '.wsf', '.vb', '.vbs',
    '.ps1', '.ps1xml', '.ps2', '.ps2xml', '.psc1', '.psc2',
    '.msh', '.msh1', '.msh2', '.mshxml', '.msh1xml', '.msh2xml',
}


def validate_file_extension(file_path):
    """Validate file extension against forbidden extensions."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext in FORBIDDEN_EXTENSIONS:
        raise ValidationError(
            f"Files with extension {ext} are not allowed for security reasons."
        )
    return ext


class FileType(models.TextChoices):
    PDF = 'pdf', 'PDF'
    WORD = 'word', 'Microsoft Word'
    EXCEL = 'excel', 'Microsoft Excel'
    POWERPOINT = 'powerpoint', 'Microsoft PowerPoint'
    IMAGE = 'image', 'Image'
    TEXT = 'text', 'Text'
    OTHER = 'other', 'Other'


def detect_file_type(file_path):
    """Detect file type based on its extension."""
    # Validate extension first
    ext = validate_file_extension(file_path)

    # Mapping of extensions to file types
    extension_mapping = {
        '.pdf': FileType.PDF,
        '.doc': FileType.WORD,
        '.docx': FileType.WORD,
        '.xls': FileType.EXCEL,
        '.xlsx': FileType.EXCEL,
        '.ppt': FileType.POWERPOINT,
        '.pptx': FileType.POWERPOINT,
        '.jpg': FileType.IMAGE,
        '.jpeg': FileType.IMAGE,
        '.png': FileType.IMAGE,
        '.gif': FileType.IMAGE,
        '.txt': FileType.TEXT,
    }

    return extension_mapping.get(ext, FileType.OTHER)


def get_upload_path_for_file_attachment(instance, filename):
    """
    Helper function for FileField upload_to that calls the instance's get_upload_path method.

    This allows FileAttachment to customize upload paths based on the attached object.
    """
    # Call the instance's get_upload_path method (which checks content_object)
    if hasattr(instance, 'get_upload_path'):
        return instance.get_upload_path(filename)
    # Fallback to default if method doesn't exist
    date = datetime.datetime.now()
    return f'{ENVIRONMENT}/files/{date.strftime("%Y/%m")}/{filename}'


class FileAttachment(OrganizationScopedMixin, AuditedModel):
    """
    File attachment model using composition pattern.

    This model can be attached to any model using GenericForeignKey,
    avoiding field name conflicts that would occur with inheritance.

    Example usage:
        # Attach a file to any model
        project = Project.objects.get(id=project_id)
        attachment = FileAttachment.objects.create(
            content_object=project,
            name="document.pdf",
            file_path=uploaded_file,
            organization=project.organization
        )

        # Access attachments from the model
        attachments = project.file_attachments.filter(is_active=True)
    """
    # GenericForeignKey fields
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        help_text=_('The type of the object this file is attached to')
    )
    object_id = models.UUIDField(
        help_text=_('The ID of the object this file is attached to')
    )
    content_object = GenericForeignKey('content_type', 'object_id')

    # File fields
    name = models.CharField(
        max_length=255,
        help_text=_('Name of the file')
    )
    file_path = models.FileField(
        max_length=510,
        null=True,
        blank=True,
        upload_to=get_upload_path_for_file_attachment,
        help_text=_('Path to the uploaded file')
    )
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this file attachment is active')
    )

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['content_type', 'object_id']),
            models.Index(fields=['is_active']),
            models.Index(fields=['name']),
            models.Index(fields=['organization', 'is_active']),
        ]
        verbose_name = _('File Attachment')
        verbose_name_plural = _('File Attachments')

    def get_upload_path(self, filename):
        """
        Get the upload path for files.

        This method can be customized by the attached object if it implements
        get_file_upload_path() method.

        Args:
            filename: The original filename

        Returns:
            str: The upload path
        """
        # Try to get the content_object to check for custom upload path
        # Note: During initial creation, content_object might not be accessible
        # via GenericForeignKey, so we manually resolve it if needed
        try:
            content_object = self.content_object
            if content_object and hasattr(content_object, 'get_file_upload_path'):
                return content_object.get_file_upload_path(filename)
        except (AttributeError, ValueError):
            # If GenericForeignKey doesn't work, try to resolve manually
            try:
                if hasattr(self, 'content_type_id') and hasattr(self, 'object_id'):
                    if self.content_type_id and self.object_id:
                        model_class = self.content_type.model_class()
                        if model_class:
                            content_object = model_class.objects.get(
                                pk=self.object_id)
                            if hasattr(content_object, 'get_file_upload_path'):
                                return content_object.get_file_upload_path(filename)
            except (AttributeError, ValueError):
                # content_object not accessible or doesn't exist yet
                pass

        # Default path: environment/files/YYYY/MM/filename
        date = datetime.datetime.now()
        return f'{ENVIRONMENT}/files/{date.strftime("%Y/%m")}/{filename}'

    def get_file_type(self):
        """Get the file type based on the file extension."""
        if self.file_path:
            return detect_file_type(self.file_path.name)
        return None

    def get_file_size(self):
        """Get the file size in bytes."""
        if self.file_path and hasattr(self.file_path, 'size'):
            return self.file_path.size
        return None

    def soft_delete(self, deleted_by=None):
        """
        Soft delete the file attachment by setting is_active to False.

        Args:
            deleted_by: User who deleted the file (optional)
        """
        self.is_active = False
        if deleted_by:
            self.updated_by = deleted_by
        self.save()

    def __str__(self):
        return f"{self.name} ({self.content_object})"


class FileCapableMixin:
    """
    Mixin that provides file capability helper methods to any model via composition.

    This mixin does NOT add any fields to the model, avoiding field name conflicts.
    Instead, it provides helper methods to work with FileAttachment relationships.

    Models using this mixin should:
    1. Add a related_name to FileAttachment if needed (via GenericRelation)
    2. Implement get_file_upload_path() to customize upload paths (optional)

    Example:
        from django.contrib.contenttypes.fields import GenericRelation

        class Project(OrganizationScopedMixin, AuditedModel, FileCapableMixin):
            name = models.CharField(max_length=255)
            # Add GenericRelation for easy access
            file_attachments = GenericRelation(
                FileAttachment,
                related_query_name='project'
            )

            def get_file_upload_path(self, filename):
                return f'{ENVIRONMENT}/projects/{self.id}/files/{filename}'

        # Usage:
        project = Project.objects.get(id=project_id)
        attachment = project.add_file_attachment(
            name="document.pdf",
            file_path=uploaded_file
        )
        files = project.get_file_attachments()
    """

    def get_file_attachments(self, active_only=True):
        """
        Get file attachments for this model instance.

        Args:
            active_only: If True, only return active attachments

        Returns:
            QuerySet: FileAttachment queryset
        """
        from files.models import FileAttachment
        from django.contrib.contenttypes.models import ContentType

        content_type = ContentType.objects.get_for_model(self)
        queryset = FileAttachment.objects.filter(
            content_type=content_type,
            object_id=self.pk,
            organization=self.organization if hasattr(
                self, 'organization') else None
        )

        if active_only:
            queryset = queryset.filter(is_active=True)

        return queryset

    def add_file_attachment(self, name, file_path, created_by=None, is_active=True):
        """
        Add a file attachment to this model instance.

        Args:
            name: Name of the file
            file_path: The file to attach
            created_by: User who created the attachment (optional)
            is_active: Whether the attachment is active (default: True)

        Returns:
            FileAttachment: The created file attachment instance
        """
        from files.models import FileAttachment
        from django.contrib.contenttypes.models import ContentType

        organization = getattr(self, 'organization', None)
        if not organization:
            raise ValueError(
                "Model instance must have an organization attribute")

        content_type = ContentType.objects.get_for_model(self)
        attachment = FileAttachment.objects.create(
            content_type=content_type,
            object_id=self.pk,
            name=name,
            file_path=file_path,
            organization=organization,
            is_active=is_active,
            created_by=created_by
        )
        return attachment

    def get_file_upload_path(self, filename):
        """
        Get the upload path for files attached to this model.

        Override this method in your model to customize the upload path.

        Args:
            filename: The original filename

        Returns:
            str: The upload path

        Example:
            def get_file_upload_path(self, filename):
                date = datetime.datetime.now()
                return f'{ENVIRONMENT}/projects/{self.id}/{date.strftime("%Y/%m")}/{filename}'
        """
        date = datetime.datetime.now()
        # Default path: environment/files/YYYY/MM/filename
        return f'{ENVIRONMENT}/files/{date.strftime("%Y/%m")}/{filename}'
