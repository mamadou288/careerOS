from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.generics import (
    ListAPIView,
    RetrieveUpdateDestroyAPIView,
    GenericAPIView,
)
from rest_framework.views import APIView
from django.db.models import Q
from django.utils import timezone

from notifications.models import Notification
from notifications.serializers import (
    NotificationSerializer,
    NotificationCreateSerializer,
    NotificationUpdateSerializer,
)
from app_users.permissions import DynamicResourcePermission
from notifications.services import NotificationService


class NotificationListAPIView(ListAPIView, GenericAPIView):
    """
    List and create notifications.
    Users can only see their own notifications.
    """
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Notification
    serializer_class = NotificationSerializer

    def get_queryset(self):
        """Filter notifications by organization and recipient."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return Notification.objects.none()

        # Users can only see their own notifications
        queryset = Notification.objects.filter(
            organization=organization,
            recipient=self.request.user
        ).select_related('recipient', 'organization', 'created_by', 'updated_by')

        # Filter by read status if provided
        is_read = self.request.query_params.get('is_read', None)
        if is_read is not None:
            is_read_bool = is_read.lower() == 'true'
            queryset = queryset.filter(is_read=is_read_bool)

        # Filter by notification type if provided
        notification_type = self.request.query_params.get(
            'notification_type', None)
        if notification_type:
            queryset = queryset.filter(notification_type=notification_type)

        return queryset.order_by('-created_at')

    def get_serializer_context(self):
        """Add organization and request to serializer context."""
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        context['request'] = self.request
        return context

    def post(self, request, *args, **kwargs):
        """Create a new notification."""
        serializer = NotificationCreateSerializer(
            data=request.data,
            context=self.get_serializer_context()
        )
        if serializer.is_valid():
            notification = serializer.save()

            # Send notification via WebSocket
            notification_service = NotificationService()
            notification_service.send_notification(notification)

            return Response(
                NotificationSerializer(notification).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class NotificationRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a notification.
    Users can only access their own notifications.
    """
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Notification
    serializer_class = NotificationSerializer
    lookup_field = 'pk'

    def get_queryset(self):
        """Filter notifications by organization and recipient."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return Notification.objects.none()

        return Notification.objects.filter(
            organization=organization,
            recipient=self.request.user
        ).select_related('recipient', 'organization', 'created_by', 'updated_by')

    def get_serializer_class(self):
        """Return appropriate serializer based on HTTP method."""
        if self.request.method in ['PATCH', 'PUT']:
            return NotificationUpdateSerializer
        return NotificationSerializer

    def get_serializer_context(self):
        """Add organization and request to serializer context."""
        context = super().get_serializer_context()
        context['organization'] = getattr(self.request, 'organization', None)
        context['request'] = self.request
        return context

    def update(self, request, *args, **kwargs):
        """Update notification (mainly for marking as read/unread)."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        # Send update via WebSocket if read status changed
        if 'is_read' in request.data:
            notification_service = NotificationService()
            notification_service.send_notification_update(instance)

        return Response(serializer.data)


class NotificationMarkReadAPIView(GenericAPIView):
    """Mark a notification as read."""
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Notification
    queryset = Notification.objects.all()

    def get_queryset(self):
        """Filter notifications by organization and recipient."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return Notification.objects.none()

        return Notification.objects.filter(
            organization=organization,
            recipient=self.request.user
        )

    def post(self, request, pk):
        """Mark notification as read."""
        try:
            notification = self.get_object()
            notification.mark_as_read()

            # Send update via WebSocket
            notification_service = NotificationService()
            notification_service.send_notification_update(notification)

            return Response(
                NotificationSerializer(notification).data,
                status=status.HTTP_200_OK
            )
        except Notification.DoesNotExist:
            return Response(
                {'detail': 'Notification not found.'},
                status=status.HTTP_404_NOT_FOUND
            )


class NotificationMarkUnreadAPIView(GenericAPIView):
    """Mark a notification as unread."""
    permission_classes = [
        permissions.IsAuthenticated, DynamicResourcePermission]
    resource_type = Notification
    queryset = Notification.objects.all()

    def get_queryset(self):
        """Filter notifications by organization and recipient."""
        organization = getattr(self.request, 'organization', None)
        if not organization:
            return Notification.objects.none()

        return Notification.objects.filter(
            organization=organization,
            recipient=self.request.user
        )

    def post(self, request, pk):
        """Mark notification as unread."""
        try:
            notification = self.get_object()
            notification.mark_as_unread()

            # Send update via WebSocket
            notification_service = NotificationService()
            notification_service.send_notification_update(notification)

            return Response(
                NotificationSerializer(notification).data,
                status=status.HTTP_200_OK
            )
        except Notification.DoesNotExist:
            return Response(
                {'detail': 'Notification not found.'},
                status=status.HTTP_404_NOT_FOUND
            )


class NotificationUnreadCountAPIView(APIView):
    """Get count of unread notifications for the current user."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Return unread notification count."""
        organization = getattr(request, 'organization', None)
        if not organization:
            return Response({'count': 0})

        count = Notification.objects.filter(
            organization=organization,
            recipient=request.user,
            is_read=False
        ).count()

        return Response({'count': count})
