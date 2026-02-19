from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, GenericAPIView
from django.utils import timezone
from django.conf import settings

from app_users.serializers import (
    InvitationSerializer,
    InvitationCreateSerializer,
    InvitationVerifySerializer
)
from app_users.permissions import DynamicResourcePermission
from app_users.models import Invitation
from mails.services import SimpleEmailService


class InvitationListCreateAPIView(ListCreateAPIView):
    """
    API view for listing and creating invitations.
    """
    queryset = Invitation.objects.all().order_by('-created_at')
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Invitation

    def get_queryset(self):
        """Filter invitations by organization."""
        queryset = super().get_queryset()
        if hasattr(self.request, 'organization'):
            queryset = queryset.filter(organization=self.request.organization)
        return queryset

    def get_serializer_class(self):
        """
        Return appropriate serializer class based on the request method.
        """
        if self.request.method == 'POST':
            return InvitationCreateSerializer
        return InvitationSerializer

    def perform_create(self, serializer):
        """Create a new invitation and send invitation email."""
        # Organization is set in serializer.create() from request.organization
        if not hasattr(self.request, 'organization') or not self.request.organization:
            return Response(
                {'error': 'Organization context is required to create invitations.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        invitation = serializer.save()

        # Generate invitation URL with organization context
        invitation_url = (
            f"{settings.FRONTEND_URL}/register?"
            f"token={invitation.token}&"
            f"email={invitation.email}&"
            f"organization_id={invitation.organization.id}"
        )

        # Send invitation email
        email_service = SimpleEmailService()
        email_service.send_invitation_email(invitation, invitation_url)


class InvitationDetailAPIView(RetrieveUpdateDestroyAPIView):
    """
    API view for retrieving, updating and deleting an invitation.
    """
    queryset = Invitation.objects.all()
    serializer_class = InvitationSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Invitation

    def get_queryset(self):
        """Filter invitations by organization."""
        queryset = super().get_queryset()
        if hasattr(self.request, 'organization'):
            queryset = queryset.filter(organization=self.request.organization)
        return queryset


class InvitationVerifyAPIView(APIView):
    """
    API view for verifying if an email has a valid invitation.
    This endpoint is public (AllowAny) to allow users to verify invitations before registration.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """
        Verify if an email has a valid invitation.
        Accepts email, optional token, and optional organization_id.
        """
        serializer = InvitationVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        invitation = serializer.validated_data.get('invitation')

        if invitation and invitation.is_valid():
            return Response({
                "valid": True,
                "role": invitation.role.name,
                "role_id": str(invitation.role.id),
                "organization": {
                    "id": str(invitation.organization.id),
                    "name": invitation.organization.name,
                    "code": invitation.organization.code
                },
                "expires_at": invitation.expires_at.isoformat(),
                "message": "Valid invitation found."
            })
        else:
            return Response({
                "valid": False,
                "message": "Your invitation has expired or is no longer valid."
            }, status=status.HTTP_400_BAD_REQUEST)


class InvitationRevokeAPIView(GenericAPIView):
    """
    API view for revoking an invitation.
    """
    queryset = Invitation.objects.all()
    serializer_class = InvitationSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Invitation

    def get_queryset(self):
        """Filter invitations by organization."""
        queryset = super().get_queryset()
        if hasattr(self.request, 'organization'):
            queryset = queryset.filter(organization=self.request.organization)
        return queryset

    def post(self, request, pk=None):
        """
        Revoke an invitation.
        """
        invitation = self.get_object()

        if invitation.status != 'pending':
            return Response(
                {"detail": "Only pending invitations can be revoked."},
                status=status.HTTP_400_BAD_REQUEST
            )

        invitation.revoke(revoked_by=request.user)

        return Response(
            {"detail": "Invitation revoked successfully."},
            status=status.HTTP_200_OK
        )


class InvitationResendAPIView(GenericAPIView):
    """
    API view for resending an invitation.
    """
    queryset = Invitation.objects.all()
    serializer_class = InvitationSerializer
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Invitation

    def get_queryset(self):
        """Filter invitations by organization."""
        queryset = super().get_queryset()
        if hasattr(self.request, 'organization'):
            queryset = queryset.filter(organization=self.request.organization)
        return queryset

    def post(self, request, pk=None):
        """
        Resend an invitation.
        """
        invitation = self.get_object()

        if invitation.status != 'pending':
            return Response(
                {"detail": "Only pending invitations can be resent."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update expiration date
        invitation.expires_at = timezone.now() + timezone.timedelta(days=7)
        invitation.save()

        # Generate invitation URL with organization context
        invitation_url = (
            f"{settings.FRONTEND_URL}/register?"
            f"token={invitation.token}&"
            f"email={invitation.email}&"
            f"organization_id={invitation.organization.id}"
        )

        # Send invitation email
        email_service = SimpleEmailService()
        email_service.send_invitation_email(invitation, invitation_url)

        return Response(
            {"detail": "Invitation resent successfully."},
            status=status.HTTP_200_OK
        )
