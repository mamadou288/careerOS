from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils.translation import gettext_lazy as _
import logging

from app_users.models.mobile_device import MobileDevice
from app_users.serializers.mobile_device import (
    MobileDeviceSerializer,
    MobileDeviceRegisterSerializer,
    MobileDeviceUnregisterSerializer
)

logger = logging.getLogger(__name__)


class MobileDeviceRegisterAPIView(APIView):
    """
    API view to register a mobile device for push notifications.

    POST /api/mobile/register-device/

    Requires authentication. Registers the device token for the
    authenticated user to receive push notifications.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = MobileDeviceRegisterSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            device = serializer.save()
            logger.info(
                f"Device registered for user {request.user.email}: "
                f"{device.platform} - {device.device_name or 'unnamed'}"
            )
            return Response(
                {
                    "detail": _("Device registered successfully."),
                    "device": MobileDeviceSerializer(device).data
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MobileDeviceUnregisterAPIView(APIView):
    """
    API view to unregister a mobile device from push notifications.

    POST /api/mobile/unregister-device/

    Requires authentication. Deactivates the device token so it
    no longer receives push notifications.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = MobileDeviceUnregisterSerializer(data=request.data)
        if serializer.is_valid():
            success = serializer.save()
            if success:
                logger.info(
                    f"Device unregistered for user {request.user.email}: "
                    f"token {serializer.validated_data['device_token'][:20]}..."
                )
                return Response(
                    {"detail": _("Device unregistered successfully.")},
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {"detail": _("Device not found.")},
                    status=status.HTTP_404_NOT_FOUND
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MobileDeviceListAPIView(APIView):
    """
    API view to list all registered mobile devices for the authenticated user.

    GET /api/mobile/devices/

    Requires authentication. Returns a list of all active devices
    registered for the authenticated user.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        devices = MobileDevice.get_active_devices_for_user(request.user)
        serializer = MobileDeviceSerializer(devices, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
