from rest_framework import serializers
from django.contrib.contenttypes.models import ContentType
from files.models import FileAttachment, detect_file_type


class FileAttachmentListSerializer(serializers.ModelSerializer):
    """Serializer for listing file attachments."""
    organization_name = serializers.CharField(
        source='organization.name', read_only=True
    )
    content_type_name = serializers.CharField(
        source='content_type.model', read_only=True
    )
    file_type = serializers.SerializerMethodField()
    file_size = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = FileAttachment
        fields = [
            'id', 'name', 'file_path', 'is_active',
            'organization', 'organization_name',
            'content_type', 'content_type_name', 'object_id',
            'file_type', 'file_size', 'file_url',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = [
            'id', 'organization', 'content_type', 'object_id',
            'created_at', 'updated_at',
            'created_by', 'updated_by', 'file_type', 'file_size', 'file_url'
        ]

    def get_file_type(self, obj):
        """Get the file type based on the file extension."""
        if obj.file_path:
            return detect_file_type(obj.file_path.name)
        return None

    def get_file_size(self, obj):
        """Get the file size in bytes."""
        if obj.file_path and hasattr(obj.file_path, 'size'):
            return obj.file_path.size
        return None

    def get_file_url(self, obj):
        """Get the file URL - Django handles URL generation via storage backend."""
        if obj.file_path:
            return obj.file_path.url
        return None


class FileAttachmentDetailSerializer(serializers.ModelSerializer):
    """Serializer for retrieving file attachment details."""
    organization_name = serializers.CharField(
        source='organization.name', read_only=True
    )
    organization_code = serializers.CharField(
        source='organization.code', read_only=True
    )
    content_type_name = serializers.CharField(
        source='content_type.model', read_only=True
    )
    file_type = serializers.SerializerMethodField()
    file_size = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()
    created_by_email = serializers.EmailField(
        source='created_by.email', read_only=True
    )
    updated_by_email = serializers.EmailField(
        source='updated_by.email', read_only=True
    )

    class Meta:
        model = FileAttachment
        fields = [
            'id', 'name', 'file_path', 'is_active',
            'organization', 'organization_name', 'organization_code',
            'content_type', 'content_type_name', 'object_id',
            'file_type', 'file_size', 'file_url',
            'created_at', 'updated_at',
            'created_by', 'created_by_email',
            'updated_by', 'updated_by_email'
        ]
        read_only_fields = [
            'id', 'organization', 'content_type', 'object_id',
            'created_at', 'updated_at',
            'created_by', 'updated_by', 'file_type', 'file_size', 'file_url'
        ]

    def get_file_type(self, obj):
        """Get the file type based on the file extension."""
        if obj.file_path:
            return detect_file_type(obj.file_path.name)
        return None

    def get_file_size(self, obj):
        """Get the file size in bytes."""
        if obj.file_path and hasattr(obj.file_path, 'size'):
            return obj.file_path.size
        return None

    def get_file_url(self, obj):
        """Get the file URL - Django handles URL generation via storage backend."""
        if obj.file_path:
            return obj.file_path.url
        return None


class FileAttachmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating file attachments."""
    file_path = serializers.FileField(required=True)
    content_type = serializers.PrimaryKeyRelatedField(
        queryset=ContentType.objects.all(),
        required=True,
        help_text='ContentType of the object this file is attached to'
    )
    object_id = serializers.UUIDField(
        required=True,
        help_text='ID of the object this file is attached to'
    )

    class Meta:
        model = FileAttachment
        fields = ['name', 'file_path', 'is_active',
                  'content_type', 'object_id']
        read_only_fields = []

    def validate_file_path(self, value):
        """Validate the uploaded file."""
        if value:
            # Validate file extension
            from files.models.file import validate_file_extension
            validate_file_extension(value.name)
        return value

    def validate(self, attrs):
        """Validate that the content_object exists and belongs to the organization."""
        content_type = attrs.get('content_type')
        object_id = attrs.get('object_id')
        organization = self.context.get('organization')

        if content_type and object_id:
            try:
                model_class = content_type.model_class()
                if not model_class:
                    raise serializers.ValidationError({
                        'content_type': 'Invalid content type'
                    })

                # Get the object
                content_object = model_class.objects.get(pk=object_id)

                # Verify organization if the model has organization field
                if hasattr(content_object, 'organization'):
                    if content_object.organization != organization:
                        raise serializers.ValidationError({
                            'object_id': 'Object does not belong to the current organization'
                        })
                elif organization:
                    # If organization is required but object doesn't have it
                    raise serializers.ValidationError({
                        'object_id': 'Object must belong to an organization'
                    })

            except model_class.DoesNotExist:
                raise serializers.ValidationError({
                    'object_id': 'Object not found'
                })

        return attrs

    def create(self, validated_data):
        """Create a new file attachment with organization context."""
        # Get organization from request context (set by middleware)
        organization = self.context.get('organization')
        if not organization:
            raise serializers.ValidationError(
                {'organization': 'Organization context is required'}
            )

        # Set the organization
        validated_data['organization'] = organization

        # Set created_by from request user
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['created_by'] = request.user

        # Auto-detect file name if not provided
        if not validated_data.get('name'):
            validated_data['name'] = validated_data['file_path'].name

        return super().create(validated_data)


class FileAttachmentUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating file attachments."""
    file_path = serializers.FileField(required=False, allow_null=True)

    class Meta:
        model = FileAttachment
        fields = ['name', 'file_path', 'is_active']
        read_only_fields = []

    def validate_file_path(self, value):
        """Validate the uploaded file."""
        if value:
            # Validate file extension
            from files.models.file import validate_file_extension
            validate_file_extension(value.name)
        return value

    def update(self, instance, validated_data):
        """Update the file attachment."""
        # Set updated_by from request user
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['updated_by'] = request.user

        return super().update(instance, validated_data)


class BulkFileAttachmentCreateSerializer(serializers.Serializer):
    """Serializer for bulk file attachment creation."""
    files = serializers.ListField(
        child=serializers.FileField(),
        min_length=1,
        max_length=100,  # Limit bulk uploads
        help_text='List of files to upload'
    )
    content_type = serializers.PrimaryKeyRelatedField(
        queryset=ContentType.objects.all(),
        required=True,
        help_text='ContentType of the object these files are attached to'
    )
    object_id = serializers.UUIDField(
        required=True,
        help_text='ID of the object these files are attached to'
    )
    is_active = serializers.BooleanField(default=True)

    def validate_files(self, value):
        """Validate all files in the bulk upload."""
        from files.models.file import validate_file_extension

        for file in value:
            validate_file_extension(file.name)

        return value

    def validate(self, attrs):
        """Validate that the content_object exists and belongs to the organization."""
        content_type = attrs.get('content_type')
        object_id = attrs.get('object_id')
        organization = self.context.get('organization')

        if content_type and object_id:
            try:
                model_class = content_type.model_class()
                if not model_class:
                    raise serializers.ValidationError({
                        'content_type': 'Invalid content type'
                    })

                # Get the object
                content_object = model_class.objects.get(pk=object_id)

                # Verify organization if the model has organization field
                if hasattr(content_object, 'organization'):
                    if content_object.organization != organization:
                        raise serializers.ValidationError({
                            'object_id': 'Object does not belong to the current organization'
                        })
                elif organization:
                    # If organization is required but object doesn't have it
                    raise serializers.ValidationError({
                        'object_id': 'Object must belong to an organization'
                    })

            except model_class.DoesNotExist:
                raise serializers.ValidationError({
                    'object_id': 'Object not found'
                })

        return attrs

    def create(self, validated_data):
        """Create multiple file attachments."""
        files_data = validated_data.pop('files')
        content_type = validated_data.pop('content_type')
        object_id = validated_data.pop('object_id')
        is_active = validated_data.get('is_active', True)

        # Get organization from request context
        organization = self.context.get('organization')
        if not organization:
            raise serializers.ValidationError(
                {'organization': 'Organization context is required'}
            )

        # Get user from request
        request = self.context.get('request')
        created_by = request.user if request and request.user.is_authenticated else None

        created_attachments = []
        for file_data in files_data:
            attachment = FileAttachment.objects.create(
                name=file_data.name,
                file_path=file_data,
                content_type=content_type,
                object_id=object_id,
                organization=organization,
                is_active=is_active,
                created_by=created_by
            )
            created_attachments.append(attachment)

        return created_attachments
