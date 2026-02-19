from rest_framework import viewsets, permissions, status
from rest_framework.response import Response

from organizations.models import Theme
from organizations.serializers import (
    ThemeSerializer,
    ThemeCreateSerializer,
    ThemeUpdateSerializer,
)
from app_users.permissions import DynamicResourcePermission


class ThemeViewSet(viewsets.ModelViewSet):
    """
    API ViewSet for Theme CRUD operations.

    Themes are filtered by organization (multi-tenant).
    Each organization can have at most one theme due to OneToOne relationship.

    Endpoints:
        GET /api/themes/ - List theme for current organization
        POST /api/themes/ - Create theme for current organization
        GET /api/themes/{id}/ - Retrieve a specific theme
        PUT /api/themes/{id}/ - Update a theme
        PATCH /api/themes/{id}/ - Partial update a theme
        DELETE /api/themes/{id}/ - Delete a theme
    """
    permission_classes = [permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Theme
    lookup_field = 'id'
    lookup_url_kwarg = 'id'

    def get_queryset(self):
        """Filter themes by organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return Theme.objects.none()

        return Theme.objects.filter(
            organization=organization
        ).select_related('organization')

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return ThemeCreateSerializer
        if self.action in ['update', 'partial_update']:
            return ThemeUpdateSerializer
        return ThemeSerializer

    def get_serializer_context(self):
        """Add organization and request to serializer context."""
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        context['request'] = self.request
        return context

    def create(self, request, *args, **kwargs):
        """
        Create a new theme for the organization.

        Returns 400 if organization already has a theme (OneToOne constraint).
        """
        organization = getattr(request, 'organization', None)
        if not organization:
            return Response(
                {'error': 'Organization context is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if organization already has a theme
        if Theme.objects.filter(organization=organization).exists():
            return Response(
                {'error': 'Organization already has a theme. Use PUT/PATCH to update.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        return super().create(request, *args, **kwargs)

    def perform_destroy(self, instance):
        """Hard delete the theme."""
        instance.delete()
