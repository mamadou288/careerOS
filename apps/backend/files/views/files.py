from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    GenericAPIView
)
from django.http import HttpResponse, Http404

from files.models import FileAttachment
from files.serializers import (
    FileAttachmentListSerializer,
    FileAttachmentDetailSerializer,
    FileAttachmentCreateSerializer,
    FileAttachmentUpdateSerializer,
    BulkFileAttachmentCreateSerializer
)
from app_users.permissions import DynamicResourcePermission


class FileAttachmentListCreateView(ListCreateAPIView):
    """
    API view for listing and creating file attachments.
    File attachments are filtered by organization (multi-tenant).
    """
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = FileAttachment

    def get_queryset(self):
        """Filter file attachments by organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return FileAttachment.objects.none()

        queryset = FileAttachment.objects.filter(
            organization=organization,
            is_active=True
        ).select_related('organization', 'content_type', 'created_by', 'updated_by')

        # Optional: Filter by content_type and object_id if provided
        content_type_id = self.request.query_params.get('content_type_id')
        object_id = self.request.query_params.get('object_id')

        if content_type_id:
            queryset = queryset.filter(content_type_id=content_type_id)
        if object_id:
            queryset = queryset.filter(object_id=object_id)

        return queryset

    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return FileAttachmentCreateSerializer
        return FileAttachmentListSerializer

    def get_serializer_context(self):
        """Add organization and request to serializer context."""
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        context['request'] = self.request
        return context


class FileAttachmentDetailView(RetrieveUpdateDestroyAPIView):
    """
    API view for retrieving, updating, and deleting a file attachment.
    File attachments are filtered by organization (multi-tenant).
    """
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = FileAttachment
    lookup_field = 'id'
    lookup_url_kwarg = 'id'

    def get_queryset(self):
        """Filter file attachments by organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return FileAttachment.objects.none()

        return FileAttachment.objects.filter(
            organization=organization,
            is_active=True
        ).select_related('organization', 'content_type', 'created_by', 'updated_by')

    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method in ['PUT', 'PATCH']:
            return FileAttachmentUpdateSerializer
        return FileAttachmentDetailSerializer

    def get_serializer_context(self):
        """Add organization and request to serializer context."""
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        context['request'] = self.request
        return context

    def perform_destroy(self, instance):
        """Soft delete the file attachment instead of hard delete."""
        request = self.request
        deleted_by = request.user if request.user.is_authenticated else None
        instance.soft_delete(deleted_by=deleted_by)


class FileAttachmentDownloadView(GenericAPIView):
    """
    API view for downloading file attachments.
    File attachments are filtered by organization (multi-tenant).
    """
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = FileAttachment
    lookup_field = 'id'
    lookup_url_kwarg = 'id'

    def get_queryset(self):
        """Filter file attachments by organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return FileAttachment.objects.none()

        return FileAttachment.objects.filter(
            organization=organization,
            is_active=True
        )

    def get(self, request, *args, **kwargs):
        """Download the file attachment."""
        attachment = self.get_object()

        if not attachment.file_path:
            raise Http404("File not found")

        # Open the file
        try:
            file_content = attachment.file_path.read()
            response = HttpResponse(
                file_content,
                content_type='application/octet-stream'
            )
            response['Content-Disposition'] = f'attachment; filename="{attachment.name}"'
            return response
        except Exception as e:
            return Response(
                {'error': f'Error reading file: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class BulkFileAttachmentCreateView(APIView):
    """
    API view for bulk file attachment creation.
    File attachments are scoped to organization (multi-tenant).
    """
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = FileAttachment

    def post(self, request):
        """Create multiple file attachments in bulk."""
        serializer = BulkFileAttachmentCreateSerializer(
            data=request.data,
            context={
                'organization': getattr(request, 'organization', None),
                'request': request
            }
        )

        if serializer.is_valid():
            created_attachments = serializer.save()
            attachment_serializer = FileAttachmentListSerializer(
                created_attachments,
                many=True,
                context={
                    'organization': getattr(request, 'organization', None),
                    'request': request
                }
            )
            return Response(
                {
                    'message': f'{len(created_attachments)} file attachment(s) created successfully',
                    'attachments': attachment_serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FileAttachmentVersionCreateView(GenericAPIView):
    """
    API view for creating file attachment versions.

    Note: This is a placeholder for future file versioning functionality.
    Currently, file attachments don't have versioning implemented.
    """
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = FileAttachment
    lookup_field = 'attachment_id'
    lookup_url_kwarg = 'attachment_id'

    def get_queryset(self):
        """Filter file attachments by organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return FileAttachment.objects.none()

        return FileAttachment.objects.filter(
            organization=organization,
            is_active=True
        )

    def post(self, request, *args, **kwargs):
        """Create a new version of a file attachment."""
        # Get the original file attachment
        original_attachment = self.get_object()

        # For now, return a message that versioning is not implemented
        return Response(
            {
                'message': 'File attachment versioning is not yet implemented',
                'attachment_id': str(original_attachment.id)
            },
            status=status.HTTP_501_NOT_IMPLEMENTED
        )
