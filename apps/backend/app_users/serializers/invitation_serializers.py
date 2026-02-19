from rest_framework import serializers
from app_users.models import Invitation, Role, AppUser
from app_users.serializers.role_serializers import RoleSerializer
from app_users.serializers.user_serializers import AppUserSerializer


class InvitationSerializer(serializers.ModelSerializer):
    """Serializer for the Invitation model."""
    role = RoleSerializer(read_only=True)
    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.filter(is_active=True),
        write_only=True,
        source='role'
    )
    created_by = AppUserSerializer(read_only=True)
    updated_by = AppUserSerializer(read_only=True)
    organization_name = serializers.CharField(
        source='organization.name', read_only=True)
    organization_code = serializers.CharField(
        source='organization.code', read_only=True)
    status_display = serializers.CharField(
        source='get_status_display', read_only=True)
    is_valid = serializers.BooleanField(read_only=True)

    class Meta:
        model = Invitation
        fields = [
            'id', 'email', 'status', 'status_display', 'created_at',
            'updated_at', 'expires_at', 'created_by', 'updated_by', 'accepted_at',
            'token', 'role', 'role_id', 'organization', 'organization_name',
            'organization_code', 'is_valid', 'metadata'
        ]
        read_only_fields = [
            'id', 'status', 'created_at', 'updated_at',
            'accepted_at', 'token', 'organization', 'is_valid'
        ]

    def validate_email(self, value):
        """Validate that the email is not already registered."""
        if AppUser.objects.filter(email=value.lower()).exists():
            raise serializers.ValidationError(
                "A user with this email already exists.")
        return value.lower()

    def create(self, validated_data):
        """Create a new invitation."""
        # Get the user who is creating the invitation
        user = self.context['request'].user
        validated_data['created_by'] = user

        return super().create(validated_data)


class InvitationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating invitations."""
    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.filter(is_active=True),
        source='role'
    )

    class Meta:
        model = Invitation
        fields = [
            'email', 'role_id', 'expires_at'
        ]

    def validate_email(self, value):
        """Validate that the email is not already registered."""
        if AppUser.objects.filter(email=value.lower()).exists():
            raise serializers.ValidationError(
                "A user with this email already exists.")
        return value.lower()

    def validate(self, attrs):
        """Validate that organization is available from request context."""
        request = self.context.get('request')
        if not request or not hasattr(request, 'organization'):
            raise serializers.ValidationError({
                'organization': 'Organization context is required to create invitations.'
            })
        return attrs

    def create(self, validated_data):
        """Create a new invitation."""
        # Get the user and organization from request context
        request = self.context['request']
        validated_data['created_by'] = request.user
        validated_data['organization'] = request.organization

        return super().create(validated_data)


class InvitationVerifySerializer(serializers.Serializer):
    """Serializer for verifying if an email has a valid invitation."""
    email = serializers.EmailField(required=True)
    token = serializers.UUIDField(required=False, allow_null=True)
    organization_id = serializers.UUIDField(required=False, allow_null=True)

    def validate_email(self, value):
        """Normalize email to lowercase."""
        return value.lower()

    def validate(self, attrs):
        """Validate that the email has a valid invitation."""
        email = attrs['email']
        token = attrs.get('token')
        organization_id = attrs.get('organization_id')

        # Build query
        query = Invitation.objects.filter(
            email=email,
            status='pending'
        )

        # Filter by organization if provided
        if organization_id:
            query = query.filter(organization_id=organization_id)

        # Filter by token if provided
        if token:
            query = query.filter(token=token)

        try:
            invitation = query.first()
            if not invitation:
                raise serializers.ValidationError({
                    'email': "You need an invitation to register. Please contact an administrator."
                })

            if not invitation.is_valid():
                raise serializers.ValidationError({
                    'email': "Your invitation has expired or is no longer valid."
                })

            # Store invitation in validated_data for use in view
            attrs['invitation'] = invitation
            return attrs
        except Invitation.DoesNotExist:
            raise serializers.ValidationError({
                'email': "You need an invitation to register. Please contact an administrator."
            })
