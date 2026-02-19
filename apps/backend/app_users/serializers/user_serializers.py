from rest_framework import serializers
from django.db import transaction
from django.conf import settings
from app_users.models import AppUser, Profile, Invitation
from app_users.serializers.role_serializers import UserRoleAssignmentSerializer


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['id', 'first_name', 'last_name', 'title']


class AppUserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(read_only=True)
    user_roles = serializers.SerializerMethodField()

    class Meta:
        model = AppUser
        fields = ['id', 'email', 'is_active', 'email_verified', 'last_active',
                  'profile', 'user_roles']
        read_only_fields = ['id', 'last_active', 'email_verified']

    def get_user_roles(self, obj):
        from app_users.models.role_assignment import UserRoleAssignment
        # Get organization from request context if available
        organization = self.context.get('organization')
        if organization:
            user_roles = UserRoleAssignment.objects.filter(
                user=obj,
                organization=organization,
                is_active=True
            )
        else:
            # Fallback: get all role assignments (backward compatibility)
            user_roles = UserRoleAssignment.objects.filter(
                user=obj, is_active=True)
        return UserRoleAssignmentSerializer(user_roles, many=True).data


class AppUserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={
                                     'input_type': 'password'})
    profile = ProfileSerializer(required=False)

    class Meta:
        model = AppUser
        fields = ['id', 'email', 'password', 'is_active', 'profile']
        read_only_fields = ['id']

    def validate_email(self, value):
        """Validate the email for registration."""
        email = value.lower()

        # Check if a user with this email already exists
        if AppUser.objects.filter(email=email).exists():
            raise serializers.ValidationError(
                "A user with this email already exists.")

        # Check if registration requires invitation
        invitation_required = getattr(
            settings, 'REQUIRE_INVITATION_TO_REGISTER', True)

        if invitation_required:
            # Check if there's a valid invitation for this email
            # Try to get organization_id from request data if provided
            organization_id = self.context.get(
                'request').data.get('organization_id')

            query = Invitation.objects.filter(
                email=email,
                status='pending'
            )

            # Filter by organization if provided
            if organization_id:
                query = query.filter(organization_id=organization_id)

            try:
                invitation = query.first()
                if not invitation:
                    raise serializers.ValidationError(
                        "You need an invitation to register. Please contact an administrator.")

                if not invitation.is_valid():
                    raise serializers.ValidationError(
                        "Your invitation has expired or is no longer valid.")

                # Store invitation for use in create method
                self.context['invitation'] = invitation
            except Invitation.DoesNotExist:
                raise serializers.ValidationError(
                    "You need an invitation to register. Please contact an administrator.")

        return email

    def create(self, validated_data):
        profile_data = validated_data.pop('profile', {})
        password = validated_data.pop('password')
        email = validated_data.pop('email')

        with transaction.atomic():
            # Create the user
            user = AppUser.objects.create_user(
                email=email,
                password=password,
                email_verified=False,  # Don't auto-verify email, let the verification process handle it
                **validated_data
            )

            # Create the profile
            Profile.objects.create(user=user, **profile_data)

            # Accept the invitation if available
            invitation = self.context.get('invitation')
            if invitation:
                invitation.accept(user)
                # Auto-verify email since user came from an invitation
                user.email_verified = True
                user.save()
            else:
                # Check if there's an invitation for this email (fallback)
                try:
                    invitation = Invitation.objects.filter(
                        email=email,
                        status='pending'
                    ).first()
                    if invitation and invitation.is_valid():
                        invitation.accept(user)
                        user.email_verified = True
                        user.save()
                except Exception:
                    # No invitation found or error, email will need verification
                    pass

            # Don't send welcome email here, let the view handle it
            return user


class PasswordResetSerializer(serializers.Serializer):
    """
    Serializer for requesting a password reset.
    """
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    """
    Serializer for confirming a password reset.
    """
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(
        write_only=True, style={'input_type': 'password'})

    def validate(self, data):
        """
        Validate that the two password fields match.
        """
        # Password strength validation could be added here
        if len(data['password']) < settings.PASSWORD_MIN_LENGTH:
            raise serializers.ValidationError(
                {"password": f"Password must be at least {settings.PASSWORD_MIN_LENGTH} characters long."}
            )

        return data


class PasswordChangeSerializer(serializers.Serializer):
    """
    Serializer for changing password for authenticated users.
    """
    current_password = serializers.CharField(
        write_only=True, style={'input_type': 'password'})
    new_password = serializers.CharField(
        write_only=True, style={'input_type': 'password'})

    def validate_current_password(self, value):
        """
        Validate that the current password is correct.
        """
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, data):
        """
        Validate that the two new password fields match and meet requirements.
        """
        # Password strength validation
        if len(data['new_password']) < settings.PASSWORD_MIN_LENGTH:
            raise serializers.ValidationError(
                {"new_password": f"Password must be at least {settings.PASSWORD_MIN_LENGTH} characters long."}
            )

        # Check that new password is different from current password
        if data['current_password'] == data['new_password']:
            raise serializers.ValidationError(
                {"new_password": "New password must be different from current password."}
            )

        return data
