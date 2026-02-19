from django.db import transaction
from django.utils import timezone
from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveUpdateDestroyAPIView, GenericAPIView
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.conf import settings
import logging

from app_users.models import AppUser, Role
from app_users.serializers import (
    AppUserSerializer, AppUserCreateSerializer,
    UserRoleAssignmentSerializer, RoleAssignmentSerializer
)
from app_users.permissions import DynamicResourcePermission
from mails.services import SimpleEmailService

logger = logging.getLogger(__name__)


class RegisterAPIView(APIView):
    """API view for user registration with invitation validation."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = AppUserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            # Send appropriate email based on verification status
            email_service = SimpleEmailService()

            if not user.email_verified and settings.REQUIRE_EMAIL_VERIFICATION:
                # User needs email verification - send verification email only
                token = default_token_generator.make_token(user)
                uid = urlsafe_base64_encode(force_bytes(user.pk))

                # Create the verification URL for the frontend to handle
                # The frontend should call the API endpoint with the uid and token
                verification_url = f"{settings.FRONTEND_URL}/verify-email?uid={uid}&token={token}"

                # Log the verification URL for debugging
                logger.info(
                    f"Generated verification URL for user {user.email}: {verification_url}")

                # Send verification email (not welcome email)
                email_service.send_verification_email(
                    user=user,
                    verification_url=verification_url
                )

                # Log after sending
                logger.info(f"Verification email sent to {user.email}")
            else:
                print("User is already verified, sending welcome email")
                # User is already verified (e.g., from invitation) - send welcome email
                logger.info(
                    f"User {user.email} is already verified, sending welcome email")
                email_service.send_welcome_email(
                    user=user
                )

            return Response(
                {
                    "message": "User registered successfully.",
                    "user": AppUserSerializer(user).data,
                    "email_verification_required": settings.REQUIRE_EMAIL_VERIFICATION and not user.email_verified
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileAPIView(APIView):
    """API view for users to see their own profile."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = AppUserSerializer(
            request.user,
            context={'organization': getattr(request, 'organization', None)}
        )
        return Response(serializer.data)


class UserListAPIView(ListAPIView):
    """API view for listing users."""
    serializer_class = AppUserSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = AppUser

    def get_queryset(self):
        """Filter users by organization - only show users with role assignments in the current organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return AppUser.objects.none()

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

        return AppUser.objects.filter(id__in=user_ids)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        return context


class UserDetailAPIView(RetrieveUpdateDestroyAPIView):
    """API view for retrieving, updating and deleting a user."""
    serializer_class = AppUserSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = AppUser

    def get_queryset(self):
        """Filter users by organization - only show users with role assignments in the current organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return AppUser.objects.none()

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

        return AppUser.objects.filter(id__in=user_ids)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        return context


class UserRoleAssignAPIView(GenericAPIView):
    """API view for assigning a role to a user in an organization."""
    serializer_class = RoleAssignmentSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = AppUser

    def get_queryset(self):
        """Filter users by organization - only show users with role assignments in the current organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return AppUser.objects.none()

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

        return AppUser.objects.filter(id__in=user_ids)

    def post(self, request, pk=None):
        user = self.get_object()
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            role_id = serializer.validated_data['role_id']
            organization_id = serializer.validated_data.get('organization_id')
            start_date = serializer.validated_data.get(
                'start_date', timezone.now())
            end_date = serializer.validated_data.get('end_date', None)

            # Get organization from request (set by middleware) - required for multi-tenant
            organization = getattr(request, 'organization', None)
            if not organization:
                return Response(
                    {'error': 'Organization context is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # If organization_id is provided, ensure it matches the request organization
            if organization_id and str(organization.id) != str(organization_id):
                return Response(
                    {'error': 'Organization ID must match the organization in request context'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                role = Role.objects.get(id=role_id)
                with transaction.atomic():
                    user_role_assignment = user.assign_role(
                        role,
                        organization,
                        assigned_by=request.user,
                        start_date=start_date,
                        end_date=end_date
                    )
                    return Response(
                        UserRoleAssignmentSerializer(
                            user_role_assignment).data,
                        status=status.HTTP_201_CREATED
                    )
            except Role.DoesNotExist:
                return Response(
                    {'error': 'Role not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            except Exception as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserRoleRemoveAPIView(GenericAPIView):
    """API view for removing a role from a user in an organization."""
    serializer_class = RoleAssignmentSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = AppUser

    def get_queryset(self):
        """Filter users by organization - only show users with role assignments in the current organization."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return AppUser.objects.none()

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

        return AppUser.objects.filter(id__in=user_ids)

    def post(self, request, pk=None):
        user = self.get_object()
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            role_id = serializer.validated_data['role_id']
            organization_id = serializer.validated_data.get('organization_id')

            # Get organization from request (set by middleware) - required for multi-tenant
            organization = getattr(request, 'organization', None)
            if not organization:
                return Response(
                    {'error': 'Organization context is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # If organization_id is provided, ensure it matches the request organization
            if organization_id and str(organization.id) != str(organization_id):
                return Response(
                    {'error': 'Organization ID must match the organization in request context'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                role = Role.objects.get(id=role_id)
                with transaction.atomic():
                    user.remove_role(role, organization=organization)
                    return Response(status=status.HTTP_204_NO_CONTENT)
            except Role.DoesNotExist:
                return Response(
                    {'error': 'Role not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            except Exception as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
