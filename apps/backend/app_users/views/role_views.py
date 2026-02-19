from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView

from app_users.models import Role
from app_users.models.permission import ResourcePermission
from app_users.serializers import (
    RoleSerializer, ResourcePermissionSerializer,
    PermissionCheckSerializer, RoleCheckSerializer
)
from app_users.permissions import DynamicResourcePermission


class RoleListAPIView(ListAPIView):
    """API view for listing roles."""
    serializer_class = RoleSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Role

    def get_queryset(self):
        """Return all active roles. Roles are global system-wide definitions."""
        return Role.objects.filter(is_active=True)


class RoleDetailAPIView(RetrieveAPIView):
    """API view for retrieving a role."""
    serializer_class = RoleSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Role

    def get_queryset(self):
        """Return all active roles."""
        return Role.objects.filter(is_active=True)


class ResourcePermissionListAPIView(ListAPIView):
    """API view for listing resource permissions."""
    serializer_class = ResourcePermissionSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = ResourcePermission

    def get_queryset(self):
        """Return all resource permissions. Permissions are global."""
        return ResourcePermission.objects.all()


class ResourcePermissionDetailAPIView(RetrieveAPIView):
    """API view for retrieving a resource permission."""
    serializer_class = ResourcePermissionSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = ResourcePermission

    def get_queryset(self):
        """Return all resource permissions. Permissions are global."""
        return ResourcePermission.objects.all()


class CheckPermissionAPIView(APIView):
    """API view to check if the current user has a specific permission."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PermissionCheckSerializer(data=request.data)

        if serializer.is_valid():
            permission_codename = serializer.validated_data['permission_codename']

            # Get organization from request (set by middleware)
            organization = getattr(request, 'organization', None)
            if not organization:
                return Response(
                    {'error': 'Organization context is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            has_permission = request.user.has_permission(
                permission_codename,
                organization=organization
            )

            return Response({
                'permission_codename': permission_codename,
                'has_permission': has_permission
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CheckRoleAPIView(APIView):
    """API view to check if the current user has a specific role."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = RoleCheckSerializer(data=request.data)

        if serializer.is_valid():
            role_name = serializer.validated_data['role_name']

            # Get organization from request (set by middleware)
            organization = getattr(request, 'organization', None)

            has_role = request.user.has_role(
                role_name, organization=organization)

            return Response({
                'role_name': role_name,
                'has_role': has_role
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
