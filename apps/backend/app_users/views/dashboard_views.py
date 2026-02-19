from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from app_users.models import AppUser, Role
from app_users.permissions import HasRole


class AdminDashboardAPIView(APIView):
    """API view for the admin dashboard."""
    permission_classes = [permissions.IsAuthenticated, HasRole]
    role_required = 'Administrator'

    def get(self, request):
        """Get dashboard statistics filtered by organization."""
        organization = getattr(request, 'organization', None)
        if not organization:
            return Response(
                {'error': 'Organization context is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get users who have active role assignments in this organization
        from app_users.models.role_assignment import UserRoleAssignment
        from django.utils import timezone

        now = timezone.now()
        user_ids = UserRoleAssignment.objects.filter(
            organization=organization,
            is_active=True,
            start_date__lte=now
        ).exclude(
            end_date__isnull=False,
            end_date__lte=now
        ).values_list('user_id', flat=True).distinct()

        user_count = AppUser.objects.filter(
            id__in=user_ids,
            is_active=True
        ).count()

        # Roles are global, but count unique roles assigned in this organization
        role_count = UserRoleAssignment.objects.filter(
            organization=organization,
            is_active=True,
            start_date__lte=now
        ).exclude(
            end_date__isnull=False,
            end_date__lte=now
        ).values_list('role_id', flat=True).distinct().count()

        return Response({
            'user_count': user_count,
            'role_count': role_count,
            'organization_id': str(organization.id),
            'organization_name': organization.name
        })
