from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.conf import settings
import logging

from app_users.models import AppUser
from app_users.serializers.user_serializers import PasswordChangeSerializer, PasswordResetSerializer, PasswordResetConfirmSerializer
from mails.services import SimpleEmailService

logger = logging.getLogger(__name__)

class PasswordResetRequestAPIView(APIView):
    """
    API view to request a password reset.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                user = AppUser.objects.get(email=email)
                
                # Generate token
                token = default_token_generator.make_token(user)
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                
                # Create reset URL
                reset_url = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}/"
                
                # Send email
                email_service = SimpleEmailService()
                email_service.send_password_reset_email(
                    recipient_email=user.email,
                    recipient_name=user.get_full_name(),
                    reset_url=reset_url
                )
                
                return Response(
                    {"detail": _("Password reset email has been sent.")},
                    status=status.HTTP_200_OK
                )
            except AppUser.DoesNotExist:
                # Return success even if user doesn't exist for security reasons
                return Response(
                    {"detail": _("Password reset email has been sent.")},
                    status=status.HTTP_200_OK
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetConfirmAPIView(APIView):
    """
    API view to confirm a password reset.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            uid = serializer.validated_data['uid']
            token = serializer.validated_data['token']
            password = serializer.validated_data['password']
            
            try:
                # Decode the user ID
                user_id = force_str(urlsafe_base64_decode(uid))
                user = AppUser.objects.get(pk=user_id)
                
                # Check if the token is valid
                if default_token_generator.check_token(user, token):
                    user.set_password(password)
                    user.last_password_change = timezone.now()
                    user.save()
                    
                    # Send confirmation email
                    email_service = SimpleEmailService()
                    email_service.send_password_change_email(
                        recipient_email=user.email,
                        recipient_name=user.get_full_name()
                    )
                    
                    return Response(
                        {"detail": _("Password has been reset successfully.")},
                        status=status.HTTP_200_OK
                    )
                else:
                    return Response(
                        {"detail": _("Invalid or expired token.")},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            except (TypeError, ValueError, OverflowError, AppUser.DoesNotExist):
                return Response(
                    {"detail": _("Invalid reset link.")},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordChangeAPIView(APIView):
    """
    API view to change password for authenticated users.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.last_password_change = timezone.now()
            user.save()
            
            # Send confirmation email
            email_service = SimpleEmailService()
            email_service.send_password_change_email(
                recipient_email=user.email,
                recipient_name=user.get_full_name()
            )
            
            return Response(
                {"detail": _("Password changed successfully.")},
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmailConfirmationAPIView(APIView):
    """
    API view to confirm a user's email address.
    
    This endpoint is used when a user clicks the verification link in their welcome email.
    It verifies the user's email address by setting the email_verified flag to True.
    
    Users who register through an invitation already have their email verified and don't need
    to use this endpoint.
    """
    permission_classes = [AllowAny]
    
    def get(self, request, uid, token):
        try:
            # Decode the user ID
            user_id = force_str(urlsafe_base64_decode(uid))
            user = AppUser.objects.get(pk=user_id)
            
            # Log the verification attempt
            logger.info(f"Email verification attempt for user {user.email} with token {token}")
            
            # Check if the token is valid
            if default_token_generator.check_token(user, token):
                if not user.email_verified:
                    user.email_verified = True
                    user.save()
                    
                    # Log successful verification
                    logger.info(f"Email verified successfully for user {user.email}")
                    
                    # Send welcome email now that the email is verified
                    email_service = SimpleEmailService()
                    email_service.send_welcome_email(user=user)
                    
                    # Log welcome email sent
                    logger.info(f"Welcome email sent to {user.email} after verification")
                    
                    return Response(
                        {"detail": _("Email verified successfully.")},
                        status=status.HTTP_200_OK
                    )
                else:
                    logger.info(f"Email already verified for user {user.email}")
                    return Response(
                        {"detail": _("Email already verified.")},
                        status=status.HTTP_200_OK
                    )
            else:
                logger.warning(f"Invalid or expired verification token for user {user.email}")
                return Response(
                    {"detail": _("Invalid or expired verification link.")},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except (TypeError, ValueError, OverflowError, AppUser.DoesNotExist) as e:
            logger.error(f"Error during email verification: {str(e)}")
            return Response(
                {"detail": _("Invalid verification link.")},
                status=status.HTTP_400_BAD_REQUEST
            )
            
    def post(self, request):
        """
        Handle email verification via POST request with uid and token in the request body.
        This is used by the frontend when redirecting from the verification email.
        """
        uid = request.data.get('uid')
        token = request.data.get('token')
        
        if not uid or not token:
            return Response(
                {"detail": _("Missing uid or token.")},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        try:
            # Decode the user ID
            user_id = force_str(urlsafe_base64_decode(uid))
            user = AppUser.objects.get(pk=user_id)
            
            # Log the verification attempt
            logger.info(f"Email verification attempt (POST) for user {user.email} with token {token}")
            
            # Check if the token is valid
            if default_token_generator.check_token(user, token):
                if not user.email_verified:
                    user.email_verified = True
                    user.save()
                    
                    # Log successful verification
                    logger.info(f"Email verified successfully for user {user.email}")
                    
                    # Send welcome email now that the email is verified
                    email_service = SimpleEmailService()
                    email_service.send_welcome_email(user=user)
                    
                    # Log welcome email sent
                    logger.info(f"Welcome email sent to {user.email} after verification")
                    
                    return Response(
                        {"detail": _("Email verified successfully.")},
                        status=status.HTTP_200_OK
                    )
                else:
                    logger.info(f"Email already verified for user {user.email}")
                    return Response(
                        {"detail": _("Email already verified.")},
                        status=status.HTTP_200_OK
                    )
            else:
                logger.warning(f"Invalid or expired verification token for user {user.email}")
                return Response(
                    {"detail": _("Invalid or expired verification link.")},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except (TypeError, ValueError, OverflowError, AppUser.DoesNotExist) as e:
            logger.error(f"Error during email verification: {str(e)}")
            return Response(
                {"detail": _("Invalid verification link.")},
                status=status.HTTP_400_BAD_REQUEST
            ) 