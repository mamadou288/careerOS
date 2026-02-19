from rest_framework import serializers
from files.models import FileAttachment


class FileAttachmentItemSerializer(serializers.ModelSerializer):
    """Lightweight serializer for file attachment items in lists or nested contexts."""
    file_type = serializers.SerializerMethodField()
    file_size = serializers.SerializerMethodField()

    class Meta:
        model = FileAttachment
        fields = [
            'id', 'name', 'file_path', 'is_active',
            'file_type', 'file_size', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'file_type', 'file_size', 'created_at', 'updated_at'
        ]

    def get_file_type(self, obj):
        """Get the file type based on the file extension."""
        if obj.file_path:
            from files.models import detect_file_type
            return detect_file_type(obj.file_path.name)
        return None

    def get_file_size(self, obj):
        """Get the file size in bytes."""
        if obj.file_path and hasattr(obj.file_path, 'size'):
            return obj.file_path.size
        return None
