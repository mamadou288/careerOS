from rest_framework import serializers
from app_users.models.mobile_device import MobileDevice


class MobileDeviceSerializer(serializers.ModelSerializer):
    """Serializer for reading mobile device data."""

    class Meta:
        model = MobileDevice
        fields = [
            'id', 'device_token', 'platform', 'is_active',
            'device_name', 'app_version', 'last_used',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'last_used'
        ]


class MobileDeviceRegisterSerializer(serializers.Serializer):
    """
    Serializer for registering a mobile device for push notifications.
    Used with POST /api/mobile/register-device/
    """
    device_token = serializers.CharField(
        max_length=255,
        required=True,
        help_text='FCM (Android) or APNs (iOS) device token'
    )
    platform = serializers.ChoiceField(
        choices=MobileDevice.Platform.choices,
        required=True,
        help_text='Device platform: ios or android'
    )
    device_name = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
        allow_null=True,
        help_text='Optional device name for identification'
    )
    app_version = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True,
        allow_null=True,
        help_text='Optional app version'
    )

    def validate_device_token(self, value):
        """Validate device token is not empty or whitespace only."""
        if not value or not value.strip():
            raise serializers.ValidationError('Device token cannot be empty')
        return value.strip()

    def validate_platform(self, value):
        """Validate platform is lowercase."""
        return value.lower()

    def create(self, validated_data):
        """
        Register the device for the authenticated user.
        Uses the MobileDevice.register_device class method which handles
        both creation and update of existing tokens.
        """
        user = self.context['request'].user
        return MobileDevice.register_device(
            user=user,
            device_token=validated_data['device_token'],
            platform=validated_data['platform'],
            device_name=validated_data.get('device_name'),
            app_version=validated_data.get('app_version')
        )


class MobileDeviceUnregisterSerializer(serializers.Serializer):
    """
    Serializer for unregistering a mobile device.
    Used with POST /api/mobile/unregister-device/
    """
    device_token = serializers.CharField(
        max_length=255,
        required=True,
        help_text='Device token to unregister'
    )

    def validate_device_token(self, value):
        """Validate device token is not empty or whitespace only."""
        if not value or not value.strip():
            raise serializers.ValidationError('Device token cannot be empty')
        return value.strip()

    def save(self):
        """
        Unregister the device by marking it inactive.
        Returns True if device was found and deactivated.
        """
        device_token = self.validated_data['device_token']
        return MobileDevice.unregister_device(device_token)
